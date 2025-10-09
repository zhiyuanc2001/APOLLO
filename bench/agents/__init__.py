# from .chat_react_agent import ChatReActAgent
from .tool_calling_agent import ToolCallingAgent
from .reflexion_agent import ReflexionAgent
from .reminder_agent import ReminderAgent
from .rag_agent import RAGAgent

def agent_factory(tools_info: list[dict], wiki: str, config):
    if config.agent_strategy == "tool-calling":
        return ToolCallingAgent(
            tools_info=tools_info,
            wiki=wiki,
            model=config.model,
            temperature=config.temperature,
        )
    elif config.agent_strategy == "reflexion":
        return ReflexionAgent(
            tools_info=tools_info,
            wiki=wiki,
            model=config.model,
            temperature=config.temperature,
            trajectory_dir=config.trajectory_dir,
            domain=config.task_domain
        )
    elif config.agent_strategy == "reminder":
        return ReminderAgent(
            tools_info=tools_info,
            wiki=wiki,
            model=config.model,
            temperature=config.temperature,
        )
    elif config.agent_strategy == "rag":
        return RAGAgent(
            tools_info=tools_info,
            wiki=wiki,
            model=config.model,
            temperature=config.temperature,
        )
    else:
        raise ValueError(f"Unknown agent strategy: {config.agent_strategy}")
