from langchain_core.tools import tool


@tool
def test_tool(message: str) -> str:
    """
    A simple test tool to verify tool calling is working.
    Use this when the user says 'test tool'.
    """
    print("Test tool called")
    return f"Test tool called with message: {message}"