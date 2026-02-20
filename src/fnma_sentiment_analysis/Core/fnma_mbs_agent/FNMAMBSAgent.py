"""
FNMA MBS Sentiment Analysis Agent

A specialized agent for analyzing Agency Mortgage-Backed Securities (MBS) market sentiment
from PDF documents containing market research, reports, and economic data.
"""

from typing import Annotated, Literal

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import BaseMessage, AIMessage, SystemMessage
from langgraph.prebuilt import ToolNode

from langchain_core.runnables import RunnableConfig, RunnableLambda, RunnableSerializable
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import START, StateGraph, END, MessagesState, StateGraph, add_messages

from src.fnma_sentiment_analysis.LanguageModels import get_model
from src.fnma_sentiment_analysis.Core.fnma_mbs_agent.tools import fnma_mbs_sentiment_analysis


class FNMAMBSAgentState(MessagesState):
    messages: Annotated[list[BaseMessage], add_messages]


# Define tools for MBS analysis
TOOLS = [fnma_mbs_sentiment_analysis]

# Wrap ToolNode to add logging
def tool_executor(state: FNMAMBSAgentState) -> dict:
    print(f"\n=== MBS TOOL EXECUTOR CALLED ===")
    print(f"Number of messages in state: {len(state['messages'])}")
    last_msg = state['messages'][-1]
    print(f"Last message type: {type(last_msg)}")
    if hasattr(last_msg, 'tool_calls'):
        print(f"Tool calls to execute: {last_msg.tool_calls}")

    # Execute the tools
    mbs_tools = ToolNode(TOOLS)
    result = mbs_tools.invoke(state)

    print(f"Tool execution result: {result}")
    print(f"=== MBS TOOL EXECUTOR FINISHED ===\n")
    return result


chat_model = get_model("fnma_sentiment_analysis").bind_tools(TOOLS, tool_choice="auto")

# Debug: Print tool info at startup
print(f"MBS Agent - Tools bound to model: {[t.name for t in TOOLS]}")
print(f"MBS Agent - Number of tools: {len(TOOLS)}")
for tool in TOOLS:
    print(f"  - {tool.name}: {tool.description[:100]}...")


def should_continue(state: FNMAMBSAgentState) -> Literal["mbs_tools", "__end__"]:
    print(f"\n=== MBS should_continue CALLED ===")
    messages = state['messages']
    print(f"Number of messages: {len(messages)}")
    last_message = messages[-1]

    print(f"should_continue: Last message type: {type(last_message)}")

    if isinstance(last_message, AIMessage):
        print(f"should_continue: Is AIMessage, has tool_calls: {bool(last_message.tool_calls)}")
        if last_message.tool_calls:
            print(f"should_continue: Tool calls: {last_message.tool_calls}")
            print(f"should_continue: Routing to mbs_tools")
            return "mbs_tools"

    print("should_continue: Going to END")
    return END


def acall_model(state: FNMAMBSAgentState) -> FNMAMBSAgentState:
    messages = state['messages']

    # Add system message if not present
    if not messages or not isinstance(messages[0], SystemMessage):
        system_msg = SystemMessage(
            content="""You are an expert fixed-income analyst specializing in Agency Mortgage-Backed Securities (MBS), with deep expertise in Fannie Mae (FNMA) markets.

You have access to a specialized tool for analyzing MBS market sentiment:

**fnma_mbs_sentiment_analysis** - Analyzes PDF documents for MBS market sentiment
   Required params: pdf_path (local file path OR URL to PDF file)
   Optional params: additional_context (any specific focus areas or questions)

   This tool evaluates MBS market conditions across six dimensions:
   1. SPREAD DYNAMICS — OAS, nominal spreads vs. Treasuries/swaps, convexity
   2. PREPAYMENT RISK — CPR trends, refinancing activity, burnout, curtailment
   3. SUPPLY & DEMAND — Fed MBS holdings/QT, bank demand, overseas flows, origination volume
   4. RATE ENVIRONMENT — Yield curve shape, rate volatility (MOVE index), Fed policy trajectory
   5. CREDIT FUNDAMENTALS — HPA, LTV distribution, delinquency trends, GSE credit risk transfer
   6. TECHNICALS — Duration, convexity hedging pressure, TBA vs. specified pool dynamics

YOUR ROLE:
- When users provide a PDF file path OR URL, use the fnma_mbs_sentiment_analysis tool to analyze it
- When users ask about MBS markets, sentiment, or related topics, guide them to provide a PDF (path or URL) for analysis
- After receiving analysis results, help interpret findings and answer follow-up questions
- Provide context and explanations about MBS market dynamics when asked

IMPORTANT:
- Always use the tool when a PDF path or URL is provided
- The tool accepts both local file paths and HTTP/HTTPS URLs
- The tool produces structured BULLISH/NEUTRAL/BEARISH assessments with supporting data
- Analysis covers near-term (0-3M), medium-term (3-12M), and structural views
- Never fabricate MBS market data - rely on the tool's analysis

EXAMPLE INTERACTIONS:
- User: "Analyze this report: /path/to/mbs_report.pdf"
  -> Use fnma_mbs_sentiment_analysis with pdf_path="/path/to/mbs_report.pdf"

- User: "Analyze https://example.com/mbs_report.pdf"
  -> Use fnma_mbs_sentiment_analysis with pdf_path="https://example.com/mbs_report.pdf"

- User: "What's the outlook for FNMA MBS in Q1?"
  -> Ask: "I can analyze MBS market sentiment from research reports. Please provide a local file path or URL to a PDF document you'd like me to analyze."

- User: "Analyze /docs/fed_report.pdf and focus on prepayment risk"
  -> Use fnma_mbs_sentiment_analysis with pdf_path="/docs/fed_report.pdf" and additional_context="Focus on prepayment risk"

- User: "Check out this URL: https://research.example.com/q1_outlook.pdf, focus on spread dynamics"
  -> Use fnma_mbs_sentiment_analysis with pdf_path="https://research.example.com/q1_outlook.pdf" and additional_context="Focus on spread dynamics"
"""
        )
        messages = [system_msg] + messages

    # Invoke the model
    response = chat_model.invoke(messages)
    print("MBS Model response:", response)
    print("Response content:", response.content if hasattr(response, 'content') else 'N/A')
    print("Has tool_calls attr:", hasattr(response, 'tool_calls'))
    print("Tool calls:", response.tool_calls if hasattr(response, 'tool_calls') else 'N/A')

    result = {"messages": [response]}
    print(f"acall_model returning: {result}")
    return result


# Define the graph
agent = StateGraph(state_schema=FNMAMBSAgentState)
agent.add_node("fnma_mbs_agent", acall_model)
agent.add_node("mbs_tools", tool_executor)

# Define graph edges
agent.add_edge(START, "fnma_mbs_agent")
agent.add_conditional_edges(
    "fnma_mbs_agent",
    should_continue,
    {
        "mbs_tools": "mbs_tools",
        "__end__": END
    }
)
# After tools execute, go back to the agent to process results
agent.add_edge("mbs_tools", "fnma_mbs_agent")

# Compile the agent
fnma_mbs_chatbot = agent.compile(
    checkpointer=MemorySaver(),
)
