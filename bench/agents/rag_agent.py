import json
from typing import List, Optional, Dict, Any
from bench_types import Action, SolveResult, EnvResetResponse, RewardResult, RESPOND_ACTION_NAME, RESPOND_FINISH_NAME
from envs import Env
from .base import Agent
from .llm import completion_func

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import torch
import threading
import time
import random

# load embedding model
model_path = "/Qwen3-Embedding-0.6B"

_model_lock = threading.Lock()
_shared_embedding_model = None

def get_shared_embedding_model():
    global _shared_embedding_model
    
    if _shared_embedding_model is None:
        with _model_lock:
            if _shared_embedding_model is None:
                max_retries = 3
                for attempt in range(max_retries):
                    try:
                        print(f"Loading embedding model to cuda:3 (attempt {attempt + 1}/{max_retries})")
                        
                        if not torch.cuda.is_available():
                            raise RuntimeError("CUDA is not available")
                        
                        if torch.cuda.device_count() <= 3:
                            raise RuntimeError("cuda:3 device not available")
                        
                        torch.cuda.set_device(3)
                        
                        _shared_embedding_model = SentenceTransformer(
                            model_path, 
                            device="cuda:3",
                            trust_remote_code=True
                        )
                        
                        print("Embedding model loaded successfully to cuda:3")
                        break
                        
                    except Exception as e:
                        print(f"Attempt {attempt + 1} failed: {e}")
                        if attempt < max_retries - 1:
                            wait_time = random.uniform(1, 3)
                            print(f"Waiting {wait_time:.2f}s before retry...")
                            time.sleep(wait_time)
                        else:
                            print("All attempts failed, falling back to CPU")
                            try:
                                _shared_embedding_model = SentenceTransformer(
                                    model_path, 
                                    device="cpu",
                                    trust_remote_code=True
                                )
                                print("Fallback: Embedding model loaded to CPU")
                            except Exception as cpu_e:
                                print(f"CPU fallback also failed: {cpu_e}")
                                _shared_embedding_model = None
                                raise RuntimeError("Failed to load embedding model on both GPU and CPU")
    
    return _shared_embedding_model

class RAGAgent(Agent):
    def __init__(
        self,
        tools_info: List[Dict[str, Any]],
        wiki: str,
        model: str,
        temperature: float = 0.0,
    ):
        self.tools_info = tools_info
        self.wiki = wiki
        self.model = model
        self.temperature = temperature
    
    def _get_embedding_model(self):
        return get_shared_embedding_model()

    def solve(
        self, env: Env, task_index: Optional[int] = None, max_num_steps: int = 30
    ):
        completion_tokens = 0
        env_reset_res: EnvResetResponse = env.reset(task_index=task_index)
        history, query_date, query, user_info = env_reset_res.history, env_reset_res.query_date, env_reset_res.query, env_reset_res.user_info
        info = env_reset_res.info.model_dump()

        reward = RewardResult(accuracy=0., recall=0., precison=0., f1=0.)
        messages = self._message_template(history, query_date, query, user_info)
        
        for _ in range(max_num_steps):
            res = completion_func(
                messages=messages,
                model=self.model,
                tools=self.tools_info,
                temperature=self.temperature,
            )
            next_message = res.choices[0].message.model_dump()
            
            # print(f"Res:\n{res}\n\nNext message:\n{next_message}\n\n")
            
            completion_tokens += res.usage.completion_tokens
            action = message_to_action(next_message)
            
            # print(f"Action\n{action}\n\n")
            env_response = env.step(action)
            # print(f"Env response:\n{env_response}")
            
            reward = env_response.reward
            info = {**info, **env_response.info.model_dump()}
            
            if action.name != RESPOND_ACTION_NAME:
                next_message["tool_calls"] = next_message["tool_calls"][:1]  # one tool for each turn
                messages.extend(
                    [
                        next_message,
                        {
                            "role": "tool",
                            "tool_call_id": next_message["tool_calls"][0]["id"],
                            "name": next_message["tool_calls"][0]["function"]["name"],
                            "content": env_response.observation,
                        },
                    ]
                )
            else:
                # ** for llama debug only **
                if self.model == "Llama-3.1-8B-Instruct":
                    del next_message['tool_calls']
                messages.extend(
                    [
                        next_message,
                        # {"role": next_message["role"], "content": next_message['content']},  # similar to assistant <think>
                    ]
                )
            if env_response.done:
                break
            
            # print(f"\n\nMessage\n{messages}\n")
            # print("="*30)
            

        return SolveResult(
            reward=reward,
            info=info,
            messages=messages,
            completion_tokens=completion_tokens,
        )

    
    def _message_template(self, history: str, query_date: str, query: str, user_info: str):     
        ## retrieve top-3 relevent history and sort in time

        history_list = history.split('@2025')
        history_list = ['@2025' + item.strip() for item in history_list if item != ""]

        # retrieve top 3 item in history list
        history_list_retrieve = self._retrieve_relevant_history(history_list, query)

        # remember add \n\n between history
        retrieved_history = '\n\n'.join(history_list_retrieve)

        system_content = (
            "You are a helpful agent. Respond to the user request according to the following policies:\n"
            "- You should only make **one** tool call at a time. Furthermore, in each turn, you may either make a tool call or output response content, but not both.\n"
            "- You only need to respond to the user's request, without asking the user any additional questions.\n"
            f"- If you believe the user's request has been fully addressed, generate '{RESPOND_FINISH_NAME}' as a standalone message without anything else to end the response.\n"
            f"{self.wiki}"
        )
        
        user_content = f"[User Information]\n{user_info}\n\n[Conversation History]\n{retrieved_history}\n\n[Request]\n{query_date}\n{query}"
        
        messages = [{"role": "system", "content": system_content},
                    {"role": "user", "content": user_content}]
        
        return messages


    def _retrieve_relevant_history(self, history_list: List[str], query: str) -> List[str]:
        if len(history_list) <= 3:
            return history_list
        
        try:
            embedding_model = self._get_embedding_model()
            
            if embedding_model is None:
                print("Warning: Embedding model is None, using last 3 history items")
                return history_list[-3:]
            
            with _model_lock:
                history_embeddings = embedding_model.encode(history_list)
                query_embedding = embedding_model.encode([query])
            
            similarities = cosine_similarity(query_embedding, history_embeddings)[0]
            
            top_3_indices = np.argsort(similarities)[-3:][::-1]
            top_3_indices_sorted = sorted(top_3_indices)  # keep order
            history_list_retrieve = [history_list[i] for i in top_3_indices_sorted]
            return history_list_retrieve
            
        except Exception as e:
            print(f"Error in embedding calculation: {e}")
            return history_list[-3:]



def message_to_action(
    message: Dict[str, Any],
) -> Action:
    if "tool_calls" in message and message["tool_calls"] is not None and len(message["tool_calls"]) > 0 and message["tool_calls"][0]["function"] is not None:
        tool_call = message["tool_calls"][0]
        cur_arguments = json.loads(tool_call["function"]["arguments"])
        
        # continue parse json if needed (Qwen)
        if isinstance(cur_arguments, str):
            cur_arguments = json.loads(cur_arguments)

        return Action(
            name=tool_call["function"]["name"],
            arguments=cur_arguments,
        )
    else:
        return Action(name=RESPOND_ACTION_NAME, arguments={"content": message["content"]})