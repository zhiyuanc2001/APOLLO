from pathlib import Path
import json
from typing import List, Optional, Dict, Any
from bench_types import Action, SolveResult, EnvResetResponse, RewardResult, RESPOND_ACTION_NAME, RESPOND_FINISH_NAME
from envs import Env
from .base import Agent
from .llm import completion_func

def load_json_data(file_path):
    with open(file_path, 'r', encoding='utf-8') as rf:
        data = json.load(rf)
    return data


def find_and_load_previous_json(data_dir='data', prefix=None):
    data_path = Path(data_dir)
    
    for file_path in data_path.iterdir():
        if (file_path.is_file() and 
            file_path.name.startswith(prefix) and 
            file_path.suffix == '.json'):
            
            return load_json_data(file_path)
    
    raise FileNotFoundError("No data trajectory")


class ReflexionAgent(Agent):
    def __init__(
        self,
        tools_info: List[Dict[str, Any]],
        wiki: str,
        model: str,
        temperature: float = 0.0,
        trajectory_dir: str = None,
        domain: str = None
    ):
        self.tools_info = tools_info
        self.wiki = wiki
        self.model = model
        self.temperature = temperature

        self.trajectory_data = find_and_load_previous_json(data_dir=trajectory_dir, prefix=domain)
    
    
    def solve(
        self, env: Env, task_index: Optional[int] = None, max_num_steps: int = 30
    ):
        completion_tokens = 0
        env_reset_res: EnvResetResponse = env.reset(task_index=task_index)
        history, query_date, query, user_info = env_reset_res.history, env_reset_res.query_date, env_reset_res.query, env_reset_res.user_info
        info = env_reset_res.info.model_dump()

        previous_trajectory_item = self.trajectory_data[task_index]
        assert previous_trajectory_item['info']['task']['task_id'] == info['task']['task_id']

        ## if success in previous step. Skip reflexion adn save original information 
        previous_accuracy = previous_trajectory_item["reward"]["accuracy"]
        if previous_accuracy == 1.0:
            return SolveResult(
                reward=previous_trajectory_item["reward"],
                messages=previous_trajectory_item["traj"],
                info=previous_trajectory_item["info"],
                completion_tokens=previous_trajectory_item["completion_tokens"]
            )
        
        previous_trajectory: list = previous_trajectory_item['traj']
        previous_response: list = previous_trajectory[2:]  # only include assistant response

        reward = RewardResult(accuracy=0., recall=0., precison=0., f1=0.)
        messages = self._message_template(history, query_date, query, user_info, previous_response)
        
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
            # print(f"Env response:\n{env_response}");raise
            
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

    
    def _message_template(self, history: str, query_date: str, query: str, user_info: str, previous_response):        
        
        system_content = (
            "You are a helpful agent. Respond to the user request according to the following policies:\n"
            "- You should only make **one** tool call at a time. Furthermore, in each turn, you may either make a tool call or output response content, but not both.\n"
            "- You only need to respond to the user's request, without asking the user any additional questions.\n"
            f"- If you believe the user's request has been fully addressed, generate '{RESPOND_FINISH_NAME}' as a standalone message without anything else to end the response.\n"
            f"{self.wiki}\n"
            "**In addition, I will provide you with a previously failed solution. Based on this failed solution, please reflect on the reasons for its failure and respond to the user's request again.**"
        )
        
        user_content = f"[User Information]\n{user_info}\n\n[Conversation History]\n{history}\n\n[Request]\n{query_date}\n{query}\n\nHere is the previously failed solution\n[Failed Solution]\n{previous_response}\nNow, respond to the user's request again."


        messages = [{"role": "system", "content": system_content},
                    {"role": "user", "content": user_content}]
        
        return messages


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
