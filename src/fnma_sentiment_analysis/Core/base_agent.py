from dataclasses import dataclass

from langgraph.graph.state import CompiledStateGraph

from src.fnma_sentiment_analysis.Core.fnma_mbs_agent.FNMAMBSAgent import fnma_mbs_chatbot
from src.fnma_sentiment_analysis.Data import AgentInfo

DEFAULT_AGENT = "fnma_sentiment_analysis"


@dataclass
class BaseAgent:
    description: str
    graph: CompiledStateGraph


agents: dict[str, BaseAgent] = {
    "fnma_sentiment_analysis": BaseAgent(
        description="Expert fixed-income analyst for FNMA MBS market sentiment analysis from PDF documents.",
        graph=fnma_mbs_chatbot
    ),
}


def get_agent(agent_id: str) -> CompiledStateGraph:
    return agents[agent_id].graph


def get_all_agent_info() -> list[AgentInfo]:
    return [
        AgentInfo(key=agent_id, description=agent.description) for agent_id, agent in agents.items()
    ]