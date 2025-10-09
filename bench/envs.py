import json
from typing import Optional
import random

from database import load_database
from tools import TOOLS_MAP, ALL_TOOLS
from tools.other import ALL_TOOLS_OTHER
from wiki import DOMAIN_POLCIY
from bench_types import (EnvResetResponse, EnvResponse, EnvInfo, Task, RewardResult, RESPOND_ACTION_NAME, RESPOND_FINISH_NAME)

random.seed(42)
AGETN_TOOLS = ALL_TOOLS + ALL_TOOLS_OTHER
AGENT_TOOLS_NAME_MAP = {cls.__name__: cls for cls in AGETN_TOOLS}


class Env(object):
    def __init__(
        self,
        database_load_func,
        tools: list,
        tasks: list,
        wiki: dict,  # domain policy
        task_index: Optional[int] = None,
    ) -> None:
        super().__init__()
        self.database_load_func = database_load_func
        self.database = database_load_func()

        if task_index is not None:
            tools_name = tasks[task_index]["tools"]
            # str -> basetool class
            tools = [AGENT_TOOLS_NAME_MAP[tn] for tn in tools_name]

        self.tools_map = {
            tool.get_info()["function"]["name"]: tool for tool in tools
        }

        self.tools_info = [tool.get_info() for tool in tools]
        self.terminate_tools = []

        self.tasks = tasks
        if task_index is not None:
            self.task_index = task_index
        else:
            self.task_index = random.randint(0, len(tasks))  # In general, we initial Env by passing task_index
        self.task = tasks[self.task_index]
        self.wiki = wiki
        self.actions = []

    def reset(self, task_index: Optional[int] = None):
        if task_index is None:
            task_index = random.randint(0, len(self.tasks))
        self.task_index = task_index
        self.task = self.tasks[task_index]
        self.actions = []
        self.task_info = Task(
            task_id=self.task["task_id"],
            user=self.task["user"],
            preference=self.task["preference"],
            label=self.task["label"],
            query_date=self.task["query_date"],
            query=self.task["query"]
        )

        user_info = self.database["user_info"][self.task["user"]]
        user_info_str = f"Name: {user_info['name']}. Gender: {user_info['gender']}. Age: {user_info['age']}. Persona: {user_info['profile']}. Home address: {user_info['home_address']}. Company address: {user_info['company_address']}"

        return EnvResetResponse(
            user_info=user_info_str,
            history=self.task["history"],
            query_date=self.task["query_date"],
            query=self.task["query"],
            info=EnvInfo(task=self.task_info)
        )

    def step(self, action):
        self.actions.append(action)
        info = EnvInfo(task=self.task_info)
        reward_res = RewardResult(accuracy=0., recall=0., precison=0., f1=0.)
        done = False

        if action.name == RESPOND_ACTION_NAME:
            done = RESPOND_FINISH_NAME in action.arguments["content"]
            observation = ""
        elif action.name in self.tools_map:
            try:
                observation = self.tools_map[action.name].call(
                    data=self.database, **action.arguments
                )
            except Exception as e:
                observation = f"Error: {e}"
            if action.name in self.terminate_tools:
                done = True
        else:
            observation = f"Unknown action {action.name}"

        if done:  # TODO 这里没有把trajectory没有终结的算上，感觉算是一个缺陷
            reward_res = self.calculate_reward()
            info.reward_info = reward_res

        return EnvResponse(observation=observation, reward=reward_res, done=done, info=info)

    def calculate_reward(self) -> RewardResult:
        accuracy, recall, precison, f1 = 0.0, 0.0, 0.0, 0.0
        
        gold_labels: list = self.task["label"]
        model_tools: list = [act.model_dump() for act in self.actions if act.name != RESPOND_ACTION_NAME]
        
        def normalize_tool_call(tool):
            # transform tool format
            return (tool["name"], tuple(sorted(tool["arguments"].items())))

        # normalize
        gold_normalized = [normalize_tool_call(tool) for tool in gold_labels]
        model_normalized = [normalize_tool_call(tool) for tool in model_tools]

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


def load_json_data(file_path):
    with open(file_path, 'r', encoding='utf-8') as rf:
        data = json.load(rf)
    return data


def get_env(task_path, task_domain, task_index=None):
    all_tasks = load_json_data(task_path)
    tasks = all_tasks[task_domain]
    policy = DOMAIN_POLCIY[task_domain]
    
    return Env(
        database_load_func=load_database,
        tasks=tasks,
        tools=TOOLS_MAP[task_domain],
        wiki=policy,
        task_index=task_index
    )