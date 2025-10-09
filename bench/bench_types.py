from pydantic import BaseModel
from typing import List, Dict, Any, Optional, Union

RESPOND_ACTION_NAME = "respond"
RESPOND_ACTION_FIELD_NAME = "content"

RESPOND_FINISH_NAME = '[Finish]'


class Action(BaseModel):
    name: str
    arguments: Dict[str, Any]


class Task(BaseModel):
    task_id: int
    user: str
    preference: str
    label: List[Dict]
    query_date: str
    query: str



# class RewardOutputInfo(BaseModel):
#     r_outputs: float
#     outputs: Dict[str, bool]


class RewardResult(BaseModel):
    accuracy: float
    recall: float
    precison: float
    f1: float
    

class SolveResult(BaseModel):
    reward: RewardResult
    messages: List[Dict[str, Any]]
    info: Dict[str, Any]
    completion_tokens: Optional[int] = None


class EnvInfo(BaseModel):
    task: Task
    reward_info: Optional[RewardResult] = None


class EnvResetResponse(BaseModel):
    user_info: str
    history: str
    query_date: str
    query: str
    info: EnvInfo
    

class EnvResponse(BaseModel):
    observation: str
    reward: RewardResult
    done: bool
    info: EnvInfo


class EnvRunResult(BaseModel):
    task_id: int
    reward: RewardResult
    info: Dict[str, Any]
    traj: List[Dict[str, Any]]
    trial: int
    completion_tokens: int


