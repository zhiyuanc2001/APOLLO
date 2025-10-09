import sys
sys.path.append('your base dir')
from utils import load_json_data, load_jsonl_data
import os
import json
import argparse
from bench.bench_types import Action, RewardResult

RESPOND_ACTION_NAME = "respond"



def message_to_action(
    message,
):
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


def extract_action(traj: list):
    actions = []
    for message in traj:
        # step: dict
        if message["role"] == "assistant":
            step_action = message_to_action(message)
            actions.append(step_action)
    
    return actions



def calculate_reward(data):
    accuracy, recall, precison, f1 = 0.0, 0.0, 0.0, 0.0
    
    if "traceback" in data["info"]:
        return RewardResult(accuracy=0., recall=0., precison=0., f1=0.)

    gold_labels: list = data["info"]["task"]["label"]

    model_traj = data["traj"]
    model_actions: list = extract_action(model_traj)

    model_tools: list = [act.model_dump() for act in model_actions if act.name != RESPOND_ACTION_NAME]
    
    def normalize_tool_call(tool):
        # transform tool format
        return (tool["name"], tuple(sorted(tool["arguments"].items())))

    def normalize_tool_call(tool):
        def make_hashable(obj):
            if isinstance(obj, list):
                return tuple(make_hashable(item) for item in obj)
            elif isinstance(obj, dict):
                return tuple(sorted((k, make_hashable(v)) for k, v in obj.items()))
            elif isinstance(obj, set):
                return tuple(sorted(make_hashable(item) for item in obj))
            else:
                return obj
        
        # transform tool format
        hashable_arguments = tuple(sorted((k, make_hashable(v)) for k, v in tool["arguments"].items()))
        return (tool["name"], hashable_arguments)

    # normalize
    gold_normalized = [normalize_tool_call(tool) for tool in gold_labels]
    model_normalized = [normalize_tool_call(tool) for tool in model_tools]

    
    try:
        gold_set = set(gold_normalized)
    except TypeError as e:
        print(f"gold_normalized error: {e}")
        print(f"gold_normalized content: {gold_normalized}")
    
    try:
        model_set = set(model_normalized)
    except TypeError as e:
        print(f"model_normalized error: {e}")
        print(f"model_normalized content: {model_normalized}")
 

    # calculate accuracy
    # accuracy = 1 if model tools exactly match gold labels (ignoring order, but considering duplicates)
    if len(gold_normalized) == len(model_normalized) and set(gold_normalized) == set(model_normalized):
        accuracy = 1.0
    else:
        accuracy = 0.0

    # calculate recall
    # recall = (num of gold tools in model) / (num of gold tools)
    if len(gold_labels) == 0:
        recall = 1.0 if len(model_tools) == 0 else 0.0
    else:
        model_set_for_recall = set(model_normalized)  # fast search
        found_gold_count = 0
        for gold_tool in gold_normalized:
            if gold_tool in model_set_for_recall:
                found_gold_count += 1
        recall = found_gold_count / len(gold_labels)

    # calculate precision
    # precision = (num of correct model tools) / (num of model tools)
    if len(model_tools) == 0:
        precison = 1.0 if len(gold_labels) == 0 else 0.0
    else:
        correct_count = 0
        gold_set_for_precision = set(gold_normalized)  # fast search
        for model_tool in model_normalized:
            if model_tool in gold_set_for_precision:
                correct_count += 1
        precison = correct_count / len(model_tools)

    # calculate f1
    if precison + recall == 0:
        f1 = 0.0
    else:
        f1 = 2 * (precison * recall) / (precison + recall)

    return RewardResult(accuracy=accuracy, recall=recall, precison=precison, f1=f1)


def cal_file_reward(data):
    rewards = []
    for item in data:
        rewards.append(calculate_reward(item))
    return rewards


def display_metrics(results: list) -> None:
    acc_rewards, recall_rewards = [r.accuracy for r in results], [r.recall for r in results]
    precison_rewards, f1_rewards = [r.precison for r in results], [r.f1 for r in results]

    avg_acc_reward = sum(acc_rewards) / len(acc_rewards)
    avg_recall_reward = sum(recall_rewards) / len(recall_rewards)
    avg_precison_reward = sum(precison_rewards) / len(precison_rewards)
    avg_f1_reward = sum(f1_rewards) / len(f1_rewards)

    print(f"Avg Accuracy: {avg_acc_reward} || Avg Recall: {avg_recall_reward} || Avg Precison: {avg_precison_reward} || Avg F1: {avg_f1_reward}")

    return sum(acc_rewards), sum(f1_rewards)



def print_performance(model, agent_type):
    print(f"Model: {model} -- Agent Type: {agent_type}")
    if agent_type == "verl_train":
        folder_path = f"verl_train/results/{model}"
    else:
        folder_path = f"verl_train/results/{agent_type}/{model}"

    for root, dirs, files in os.walk(folder_path):
        micro_score_dict = {"commute": [], "travel": [], "food": [], "entertainment": []}
        for file in files:
            data_path = os.path.join(root, file)

            if 'json' not in data_path:
                continue

            if 'jsonl' in data_path:
                continue
            
            file_data = load_json_data(data_path)
            print(f"{data_path.split('/')[-2:]} || length :{len(file_data)}")

            file_turn, file_name = data_path.split('/')[-2:]
            file_domain = file_name.split('_')[0]

            ## extract reward
            file_reward = cal_file_reward(file_data)
            file_acc, file_f1 = display_metrics(file_reward)

            micro_score_dict[file_domain] = [file_acc, file_f1, len(file_reward)]

        if micro_score_dict["commute"] != [] and micro_score_dict["travel"] != [] and micro_score_dict["food"] != [] and micro_score_dict["entertainment"] != []:
            micro_score_acc = sum(v[0] for v in list(micro_score_dict.values())) / sum(v[2] for v in list(micro_score_dict.values()))
            micro_score_f1 = sum(v[1] for v in list(micro_score_dict.values())) / sum(v[2] for v in list(micro_score_dict.values()))

            print(f"Turn: {file_turn} | Micro acc: {micro_score_acc} | Micro f1: {micro_score_f1}\n")
    
    print("=" * 50)



def main():
    parser = argparse.ArgumentParser(description='Calculate reward for model performance')
    parser.add_argument('--model', type=str, required=True, help='Model name')
    parser.add_argument('--agent_type', type=str, required=True, help='Agent type')
    
    args = parser.parse_args()
    
    print_performance(args.model, args.agent_type)

if __name__ == "__main__":
    main()

