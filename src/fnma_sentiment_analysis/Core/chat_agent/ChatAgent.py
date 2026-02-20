from typing import Annotated, Literal

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import BaseMessage, AIMessage, SystemMessage
from langgraph.prebuilt import ToolNode

from langchain_core.runnables import RunnableConfig, RunnableLambda, RunnableSerializable
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import START, StateGraph, END, MessagesState, StateGraph, add_messages

from src.fnma_sentiment_analysis.LanguageModels import get_model, bootstrap
from src.fnma_sentiment_analysis.Core.chat_agent.tools import (
    claude_code_tool,
    github_checkout_tool,
    unit_test_generator_tool,
    batch_test_generator_tool,
    github_pr_tool,
    pr_review_handler_tool,
    pr_status_checker_tool
)


class FDIAgentState(MessagesState):
    messages: Annotated[list[BaseMessage], add_messages]


# Import tools from separate modules
TOOLS = [
    github_checkout_tool,
    claude_code_tool,
    unit_test_generator_tool,
    batch_test_generator_tool,
    github_pr_tool,
    pr_review_handler_tool,
    pr_status_checker_tool
]

# Wrap ToolNode to add logging
def tool_executor(state: FDIAgentState) -> dict:
    print(f"\n=== TOOL EXECUTOR CALLED ===")
    print(f"Number of messages in state: {len(state['messages'])}")
    last_msg = state['messages'][-1]
    print(f"Last message type: {type(last_msg)}")
    if hasattr(last_msg, 'tool_calls'):
        print(f"Tool calls to execute: {last_msg.tool_calls}")

    # Execute the tools
    code_tools = ToolNode(TOOLS)
    result = code_tools.invoke(state)

    print(f"Tool execution result: {result}")
    print(f"=== TOOL EXECUTOR FINISHED ===\n")
    return result

chat_model = get_model("fnma_sentiment_analysis").bind_tools(TOOLS, tool_choice="auto")

# Debug: Print tool info at startup
print(f"Tools bound to model: {[t.name for t in TOOLS]}")
print(f"Number of tools: {len(TOOLS)}")
for tool in TOOLS:
    print(f"  - {tool.name}: {tool.description[:80]}...")
print(f"Model has tools: {hasattr(chat_model, 'tools')}")
print(f"Model kwargs: {chat_model.kwargs if hasattr(chat_model, 'kwargs') else 'N/A'}")

def should_continue(state: FDIAgentState) -> Literal["fnma_code_agent_tools", "__end__"]:
    print(f"\n=== should_continue CALLED ===")
    messages = state['messages']
    print(f"Number of messages: {len(messages)}")
    last_message = messages[-1]

    print(f"should_continue: Last message type: {type(last_message)}")
    print(f"should_continue: Last message: {last_message}")

    if isinstance(last_message, AIMessage):
        print(f"should_continue: Is AIMessage, has tool_calls: {bool(last_message.tool_calls)}")
        if last_message.tool_calls:
            print(f"should_continue: Tool calls: {last_message.tool_calls}")
            print(f"should_continue: Routing to fnma_code_agent_tools")
            return "fnma_code_agent_tools"

    print("should_continue: Going to END")
    return END



def acall_model(state: FDIAgentState) -> FDIAgentState:
    messages = state['messages']

    # Add system message if not present
    if not messages or not isinstance(messages[0], SystemMessage):
        system_msg = SystemMessage(
            content="""You are a helpful AI assistant with access to specialized tools.

AVAILABLE TOOLS:

1. github_checkout - For cloning GitHub repositories
   Required params: repo_url, checkout_location
   Authentication: Automatically uses GITHUB_TOKEN or GITHUB_PAT from environment for private repos
   Use this when users ask to: clone a repo, checkout code from GitHub, download from Git
   pass github directory to claude code assistant tool

2. claude_code_assistant - For coding questions and programming tasks
   Required params: query
   Optional params:
     - project_folder: Directory where code should be created/modified
     - context: Additional context
     - auto_generate_tests: Auto-generate unit tests for created code (default: True)
   Use this for: writing code, debugging, architecture questions, code review, best practices
   IMPORTANT:
     - If user mentions a project directory, ALWAYS pass it as project_folder parameter
     - This tool AUTOMATICALLY generates unit tests IN BATCH for ANY code it creates/modifies
     - Tests are generated all at once, not one by one (more efficient)
     - For Java projects, tests are created in src/test/java with proper package structure
     - Unit tests use appropriate testing frameworks for each language
     - Set auto_generate_tests=False only if user explicitly says "don't generate tests"

3. unit_test_generator - For generating unit test cases (single file)
   Required params: code_file_path
   Optional params:
     - test_file_path: Where to create test file (auto-generated if not provided)
     - testing_framework: Framework to use (auto, pytest, jest, junit, etc.)
     - coverage_target: Level of coverage (basic, comprehensive, edge-cases)
   Use this when: Manually generating tests for a single existing file
   NOTE: Usually not needed as claude_code_assistant auto-generates tests

4. batch_test_generator - For generating unit tests for multiple files at once
   Required params: code_files (list), project_folder
   Optional params:
     - testing_framework: Framework to use (auto, pytest, jest, junit, etc.)
     - coverage_target: Level of coverage (basic, comprehensive, edge-cases)
   Use this when: Need to generate tests for multiple files efficiently
   IMPORTANT:
     - Much faster than generating tests one by one
     - Automatically detects project type (Maven, Gradle, Python, Node.js, etc.)
     - For Java Maven/Gradle: Creates tests in src/test/java with mirrored package structure
     - For Python: Creates tests in tests/ directory
     - For Node.js: Creates tests in __tests__/ directory
     - NOTE: claude_code_assistant uses this automatically

5. create_pull_request - For creating GitHub Pull Requests
   Required params: project_folder
   Optional params:
     - pr_title: Title for PR (auto-generated if not provided)
     - pr_description: PR description (auto-generated if not provided)
     - branch_name: Feature branch name (auto-generated if not provided)
     - base_branch: Base branch to merge into (default: "main")
     - commit_message: Commit message (auto-generated if not provided)
     - auto_detect_changes: Auto-detect and describe changes (default: True)
   Use this when users ask to: create PR, open pull request, submit for review, create merge request
   IMPORTANT:
     - Requires git repository and GitHub CLI (gh) installed and authenticated
     - Automatically commits uncommitted changes
     - Creates feature branch, pushes, and opens PR
     - Use AFTER code changes are complete and tested

INSTRUCTIONS:
- For GitHub clone/checkout requests, use github_checkout tool
- For ANY coding question, use claude_code_assistant tool, take the project folder from github repo
- If user specifies a project directory, pass it as project_folder parameter
- For test generation requests, use unit_test_generator tool
- For creating pull requests, use create_pull_request tool
- Do NOT try to answer coding questions directly
- Always use the appropriate tool for the task

EXAMPLE WORKFLOWS:
- User: "Create a Python API in /home/projects/myapi"
  -> Use claude_code_assistant with query="Create a Python API" and project_folder="/home/projects/myapi"
  -> Tool will automatically generate unit tests for all created source files

- User: "Clone https://github.com/user/repo to /tmp/code then add a new feature"
  -> First use github_checkout with repo_url and checkout_location="/tmp/code"
  -> Then use claude_code_assistant with query="add new feature" and project_folder="/tmp/code"
  -> Tests will be auto-generated for the new feature code

- User: "Create a new feature and open a PR"
  -> First use claude_code_assistant with query="create feature" and project_folder
  -> Then use create_pull_request with project_folder to create PR for the changes

- User: "Clone repo, add auth feature, and create PR"
  -> First use github_checkout to clone repository
  -> Then use claude_code_assistant with query="add authentication feature" and project_folder
  -> Finally use create_pull_request with project_folder to open PR

- User: "Generate unit tests for /path/to/mycode.py"
  -> Use unit_test_generator with code_file_path="/path/to/mycode.py"
  -> Use this ONLY when you need to generate tests for existing code separately """
        )
        messages = [system_msg] + messages

    # Force tool usage for better results
    response = chat_model.invoke(messages)
    print("Model response:", response)
    print("Response content:", response.content if hasattr(response, 'content') else 'N/A')
    print("Has tool_calls attr:", hasattr(response, 'tool_calls'))
    print("Tool calls:", response.tool_calls if hasattr(response, 'tool_calls') else 'N/A')

    # We return a list, because this will get added to the existing list
    result = {"messages": [response]}
    print(f"acall_model returning: {result}")
    print(f"About to return from acall_model...")
    return result


# Define the graph
agent = StateGraph(state_schema=FDIAgentState)
agent.add_node("fnma_sentiment_analysis", acall_model)
agent.add_node("fnma_code_agent_tools", tool_executor)

# Define graph edges
agent.add_edge(START, "fnma_sentiment_analysis")
agent.add_conditional_edges(
    "fnma_sentiment_analysis",
    should_continue,
    {
        "fnma_code_agent_tools": "fnma_code_agent_tools",
        "__end__": END
    }
)
# After tools execute, go back to the agent to process results
agent.add_edge("fnma_code_agent_tools", "fnma_sentiment_analysis")


chatbot = agent.compile(
    checkpointer=MemorySaver(),
)
