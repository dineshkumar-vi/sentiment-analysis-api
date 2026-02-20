"""
Test file for FNMA MBS Sentiment Analysis Agent

This script demonstrates how to use the FNMA MBS sentiment analysis agent
to analyze PDF documents for mortgage-backed securities market sentiment.
"""

import asyncio
from uuid import uuid4
from dotenv import load_dotenv
from langchain_core.runnables import RunnableConfig

# Load environment variables
load_dotenv()

from src.fnma_sentiment_analysis.Core import get_agent

# Get the FNMA MBS sentiment analysis agent
agent = get_agent("fnma_mbs_sentiment_analysis")


async def test_mbs_analysis():
    """
    Test the FNMA MBS sentiment analysis agent.

    This test demonstrates how to:
    1. Provide a PDF path for analysis
    2. Receive structured sentiment analysis
    3. Ask follow-up questions
    """

    print("=" * 80)
    print("FNMA MBS Sentiment Analysis Agent Test")
    print("=" * 80)

    # Test 1: Request analysis with a sample PDF path
    # Note: Replace this with an actual PDF path for real testing
    sample_pdf_path = "/path/to/your/mbs_research_report.pdf"

    print(f"\nTest 1: Analyzing PDF document")
    print(f"PDF Path: {sample_pdf_path}")
    print("-" * 80)

    inputs = {
        "messages": [
            ("user", f"Please analyze this MBS market research report: {sample_pdf_path}")
        ]
    }

    result = await agent.ainvoke(
        inputs,
        config=RunnableConfig(configurable={"thread_id": uuid4()}),
    )

    # Print the analysis result
    print("\nAgent Response:")
    result["messages"][-1].pretty_print()

    print("\n" + "=" * 80)
    print("\nTest completed successfully!")
    print("\nTo use this agent with a real PDF:")
    print("1. Place your MBS research PDF in an accessible location")
    print("2. Update the 'sample_pdf_path' variable with the actual path")
    print("3. Run this test again")
    print("\nExample PDF paths:")
    print("  - /Users/username/Documents/fed_mbs_report.pdf")
    print("  - /tmp/market_research.pdf")
    print("  - C:\\Users\\username\\Documents\\mbs_analysis.pdf (Windows)")


async def test_mbs_with_context():
    """
    Test the agent with additional context for focused analysis.
    """

    print("\n" + "=" * 80)
    print("Test 2: Analysis with Additional Context")
    print("=" * 80)

    sample_pdf_path = "/path/to/your/mbs_research_report.pdf"

    inputs = {
        "messages": [
            ("user", f"Analyze {sample_pdf_path} with focus on prepayment risk and supply/demand dynamics")
        ]
    }

    result = await agent.ainvoke(
        inputs,
        config=RunnableConfig(configurable={"thread_id": uuid4()}),
    )

    print("\nAgent Response:")
    result["messages"][-1].pretty_print()


async def test_conversation_flow():
    """
    Test a multi-turn conversation with the agent.
    """

    print("\n" + "=" * 80)
    print("Test 3: Multi-Turn Conversation")
    print("=" * 80)

    thread_id = uuid4()

    # First message: Ask about MBS sentiment
    print("\nUser: What's your view on FNMA MBS markets?")
    inputs1 = {
        "messages": [
            ("user", "What's your view on FNMA MBS markets?")
        ]
    }

    result1 = await agent.ainvoke(
        inputs1,
        config=RunnableConfig(configurable={"thread_id": thread_id}),
    )

    print("\nAgent Response:")
    result1["messages"][-1].pretty_print()

    # Second message: Provide a PDF
    print("\n" + "-" * 80)
    sample_pdf_path = "/path/to/your/mbs_research_report.pdf"
    print(f"\nUser: Can you analyze this report: {sample_pdf_path}")

    inputs2 = {
        "messages": [
            ("user", f"Can you analyze this report: {sample_pdf_path}")
        ]
    }

    result2 = await agent.ainvoke(
        inputs2,
        config=RunnableConfig(configurable={"thread_id": thread_id}),
    )

    print("\nAgent Response:")
    result2["messages"][-1].pretty_print()


async def main():
    """
    Main test function that runs all tests.
    """
    try:
        # Run basic test
        await test_mbs_analysis()

        # Uncomment to run additional tests:
        # await test_mbs_with_context()
        # await test_conversation_flow()

    except Exception as e:
        print(f"\nError during testing: {e}")
        print("\nNote: This test requires:")
        print("1. OPENAI_API_KEY set in .env file")
        print("2. A valid PDF file path")
        print("3. pypdf library installed (pip install pypdf)")


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("FNMA MBS Sentiment Analysis Agent - Test Suite")
    print("=" * 80)
    print("\nThis test suite demonstrates the FNMA MBS sentiment analysis capabilities.")
    print("The agent analyzes PDF documents and provides structured sentiment assessments.")
    print("\n" + "=" * 80 + "\n")

    asyncio.run(main())
