import os
import json
import random
import traceback
import multiprocessing
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from tqdm import tqdm
from envs import get_env
from agents import agent_factory
from arg_parser import parse_args
from bench_types import EnvRunResult, RewardResult


def add_jsonl_data(data: dict, file_path: str):
    with open(file_path, 'a', encoding='utf-8') as f:
        json_line = json.dumps(data, ensure_ascii=False)
        f.write(json_line + '\n')

def run(config):
    random.seed(config.seed)
    time_str = datetime.now().strftime("%m%d%H%M")
    ckpt_path = f"{config.log_dir}/{config.task_domain}_{config.agent_strategy}_{config.model.split('/')[-1]}_{time_str}.json"

    if not os.path.exists(config.log_dir):
        os.makedirs(config.log_dir)

    print(f"Loading agent with MODEL: {config.model} -- STRATEGY: {config.agent_strategy}")
    env = get_env(
        config.task_path,
        config.task_domain
    )
    
    end_index = (
        len(env.tasks) if config.end_index == -1 else min(config.end_index, len(env.tasks))
    )
    results = []
    lock = multiprocessing.Lock()
    
    if config.task_ids and len(config.task_ids) > 0:
        print(f"Running tasks {config.task_ids} (checkpoint path: {ckpt_path})")
    else:
        print(
            f"Running tasks {config.start_index} to {end_index} (checkpoint path: {ckpt_path})"
    )
        
    for i in range(config.num_trials):
        if config.task_ids and len(config.task_ids) > 0:
            idxs = config.task_ids
        else:
            idxs = list(range(config.start_index, end_index))
        if config.shuffle:
            random.shuffle(idxs)

        def _run(idx: int) -> EnvRunResult:
            isolated_env = get_env(
                config.task_path,
                config.task_domain,
                task_index=idx,
            )

            isolated_agent = agent_factory(
                tools_info=isolated_env.tools_info,
                wiki=isolated_env.wiki,
                config=config
            )

            try:
                res = isolated_agent.solve(
                    env=isolated_env,
                    task_index=idx,
                    max_num_steps=config.max_num_steps,
                )
                result = EnvRunResult(
                    task_id=idx,
                    reward=res.reward,
                    info=res.info,
                    traj=res.messages,
                    trial=i,
                    completion_tokens=res.completion_tokens
                )
            except Exception as e:
                result = EnvRunResult(
                    task_id=idx,
                    reward=RewardResult(accuracy=0., recall=0., precison=0., f1=0.),
                    info={"error": str(e), "traceback": traceback.format_exc()},
                    traj=[],
                    trial=i,
                    completion_tokens=0
                )

            ### write in jsonl format
            with lock:
                add_jsonl_data(result.model_dump(), ckpt_path.replace('json', 'jsonl'))

            return result

        # ### parallel
        with ThreadPoolExecutor(max_workers=config.max_concurrency) as executor:
            res = list(tqdm(
                executor.map(_run, idxs), 
                total=len(idxs),
                desc=f"Trial {i+1}/{config.num_trials}"
            ))
            results.extend(res)

        # ### series
        # for idx in tqdm(idxs, desc="run:"):
        #     result = _run(idx)
        #     results.append(result)
            
    display_metrics(results)

    # write in json format finally
    with open(ckpt_path, "w") as f:
        json.dump([result.model_dump() for result in results], f, indent=2)
        print(f"\n📄 Results saved to {ckpt_path}\n")

    # delete jsonl file in _run
    jsonl_path = ckpt_path.replace('json', 'jsonl')
    if os.path.exists(jsonl_path):
        os.remove(jsonl_path)
        print(f"🗑️ Temporary JSONL file {jsonl_path} removed")

    return results


def display_metrics(results) -> None:
    acc_rewards, recall_rewards = [r.reward.accuracy for r in results], [r.reward.recall for r in results]
    precison_rewards, f1_rewards = [r.reward.precison for r in results], [r.reward.f1 for r in results]

    avg_acc_reward = sum(acc_rewards) / len(acc_rewards)
    avg_recall_reward = sum(recall_rewards) / len(recall_rewards)
    avg_precison_reward = sum(precison_rewards) / len(precison_rewards)
    avg_f1_reward = sum(f1_rewards) / len(f1_rewards)

    print(f"Avg Accuracy: {avg_acc_reward} || Avg Recall: {avg_recall_reward} || Avg Precison: {avg_precison_reward} || Avg F1: {avg_f1_reward}")



if __name__ == "__main__":
    args = parse_args()
    run(args)