from dataclasses import dataclass

from langgraph.graph.state import CompiledStateGraph

from src.fnma_sentiment_analysis.Core.chat_agent.ChatAgent import chatbot
from src.fnma_sentiment_analysis.Data import AgentInfo

DEFAULT_AGENT = "fnma_sentiment_analysis"


@dataclass
class BaseAgent:
    description: str
    graph: CompiledStateGraph


agents: dict[str, BaseAgent] = {
    "fnma_sentiment_analysis": BaseAgent(description="A simple chatbot.", graph=chatbot),
}


def get_agent(agent_id: str) -> CompiledStateGraph:
    return agents[agent_id].graph


def get_all_agent_info() -> list[AgentInfo]:
    return [
        AgentInfo(key=agent_id, description=agent.description) for agent_id, agent in agents.items()
    ]