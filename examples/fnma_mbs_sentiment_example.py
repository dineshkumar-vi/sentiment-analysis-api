"""
FNMA MBS Sentiment Analysis - Usage Examples

This file demonstrates various ways to use the FNMA MBS Sentiment Analysis Agent.
"""

import asyncio
from uuid import uuid4
from pathlib import Path
from dotenv import load_dotenv
from langchain_core.runnables import RunnableConfig

# Load environment variables
load_dotenv()

from src.fnma_sentiment_analysis.Core import get_agent


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 80)
    print(f" {title}")
    print("=" * 80 + "\n")


async def example_1_basic_analysis():
    """
    Example 1: Basic PDF Analysis

    The simplest way to analyze a PDF document.
    """
    print_section("Example 1: Basic PDF Analysis")

    agent = get_agent("fnma_mbs_sentiment_analysis")

    # Replace with actual PDF path
    pdf_path = "/path/to/your/mbs_report.pdf"

    print(f"Analyzing: {pdf_path}\n")

    inputs = {
        "messages": [
            ("user", f"Please analyze this MBS market report: {pdf_path}")
        ]
    }

    result = await agent.ainvoke(
        inputs,
        config=RunnableConfig(configurable={"thread_id": uuid4()}),
    )

    print("Analysis Result:")
    print("-" * 80)
    result["messages"][-1].pretty_print()


async def example_2_focused_analysis():
    """
    Example 2: Analysis with Specific Focus

    Request analysis focused on specific dimensions or aspects.
    """
    print_section("Example 2: Focused Analysis on Specific Dimensions")

    agent = get_agent("fnma_mbs_sentiment_analysis")

    pdf_path = "/path/to/your/mbs_report.pdf"

    print(f"Analyzing: {pdf_path}")
    print("Focus: Prepayment Risk and Supply/Demand\n")

    inputs = {
        "messages": [
            ("user", f"Analyze {pdf_path} with emphasis on prepayment risk trends and supply/demand dynamics")
        ]
    }

    result = await agent.ainvoke(
        inputs,
        config=RunnableConfig(configurable={"thread_id": uuid4()}),
    )

    print("Focused Analysis Result:")
    print("-" * 80)
    result["messages"][-1].pretty_print()


async def example_3_conversational_analysis():
    """
    Example 3: Multi-Turn Conversation

    Demonstrate interactive conversation with follow-up questions.
    """
    print_section("Example 3: Multi-Turn Conversational Analysis")

    agent = get_agent("fnma_mbs_sentiment_analysis")

    # Use same thread_id to maintain conversation context
    thread_id = uuid4()
    config = RunnableConfig(configurable={"thread_id": thread_id})

    # Turn 1: Initial question
    print("User: What factors should I consider when analyzing MBS markets?\n")
    result1 = await agent.ainvoke(
        {"messages": [("user", "What factors should I consider when analyzing MBS markets?")]},
        config=config,
    )
    print("Agent:")
    result1["messages"][-1].pretty_print()

    # Turn 2: Provide PDF for analysis
    pdf_path = "/path/to/your/mbs_report.pdf"
    print(f"\n\nUser: Can you analyze this report for me: {pdf_path}\n")
    result2 = await agent.ainvoke(
        {"messages": [("user", f"Can you analyze this report for me: {pdf_path}")]},
        config=config,
    )
    print("Agent:")
    result2["messages"][-1].pretty_print()

    # Turn 3: Follow-up question
    print("\n\nUser: What's your view on the near-term outlook?\n")
    result3 = await agent.ainvoke(
        {"messages": [("user", "What's your view on the near-term outlook?")]},
        config=config,
    )
    print("Agent:")
    result3["messages"][-1].pretty_print()


async def example_4_time_horizon_focus():
    """
    Example 4: Focus on Specific Time Horizons

    Request analysis for particular time periods.
    """
    print_section("Example 4: Time Horizon-Specific Analysis")

    agent = get_agent("fnma_mbs_sentiment_analysis")

    pdf_path = "/path/to/your/mbs_report.pdf"

    print(f"Analyzing: {pdf_path}")
    print("Focus: Q1 2024 near-term outlook\n")

    inputs = {
        "messages": [
            ("user", f"Analyze {pdf_path} and provide detailed near-term (0-3 month) outlook for Q1 2024")
        ]
    }

    result = await agent.ainvoke(
        inputs,
        config=RunnableConfig(configurable={"thread_id": uuid4()}),
    )

    print("Time Horizon Analysis:")
    print("-" * 80)
    result["messages"][-1].pretty_print()


async def example_5_comparative_question():
    """
    Example 5: Ask for Comparisons or Specific Insights

    Request specific comparisons or insights from the analysis.
    """
    print_section("Example 5: Asking for Specific Insights")

    agent = get_agent("fnma_mbs_sentiment_analysis")

    thread_id = uuid4()
    config = RunnableConfig(configurable={"thread_id": thread_id})

    # First, analyze the document
    pdf_path = "/path/to/your/mbs_report.pdf"
    print(f"Step 1: Analyzing {pdf_path}\n")

    result1 = await agent.ainvoke(
        {"messages": [("user", f"Analyze this MBS report: {pdf_path}")]},
        config=config,
    )
    result1["messages"][-1].pretty_print()

    # Then ask specific question
    print("\n\nStep 2: Asking specific question about spread dynamics vs prepayment risk\n")

    result2 = await agent.ainvoke(
        {"messages": [("user", "How do spread dynamics compare to prepayment risk in the current environment?")]},
        config=config,
    )

    print("Comparative Analysis:")
    print("-" * 80)
    result2["messages"][-1].pretty_print()


async def example_6_batch_processing():
    """
    Example 6: Batch Process Multiple PDFs

    Analyze multiple PDF files sequentially.
    """
    print_section("Example 6: Batch Processing Multiple Reports")

    agent = get_agent("fnma_mbs_sentiment_analysis")

    # List of PDF files to analyze
    pdf_files = [
        "/path/to/report1.pdf",
        "/path/to/report2.pdf",
        "/path/to/report3.pdf",
    ]

    analyses = []

    for i, pdf_path in enumerate(pdf_files, 1):
        print(f"\nAnalyzing Report {i}/{len(pdf_files)}: {Path(pdf_path).name}")
        print("-" * 80)

        result = await agent.ainvoke(
            {"messages": [("user", f"Analyze: {pdf_path}")]},
            config=RunnableConfig(configurable={"thread_id": uuid4()}),
        )

        analysis = result["messages"][-1].content
        analyses.append({
            "file": Path(pdf_path).name,
            "analysis": analysis
        })

        # Print summary
        print(f"\nCompleted: {Path(pdf_path).name}")

    print("\n\n" + "=" * 80)
    print(f"Batch processing complete. Analyzed {len(analyses)} reports.")
    print("=" * 80)

    return analyses


async def example_7_error_handling():
    """
    Example 7: Error Handling and Validation

    Demonstrate proper error handling.
    """
    print_section("Example 7: Error Handling")

    agent = get_agent("fnma_mbs_sentiment_analysis")

    # Test 1: Invalid PDF path
    print("Test 1: Invalid PDF path")
    print("-" * 80)

    try:
        result = await agent.ainvoke(
            {"messages": [("user", "Analyze: /nonexistent/path/report.pdf")]},
            config=RunnableConfig(configurable={"thread_id": uuid4()}),
        )
        print("Response:")
        result["messages"][-1].pretty_print()
    except Exception as e:
        print(f"Error caught: {e}")

    # Test 2: No PDF provided
    print("\n\nTest 2: General MBS question without PDF")
    print("-" * 80)

    try:
        result = await agent.ainvoke(
            {"messages": [("user", "What's your outlook on FNMA MBS?")]},
            config=RunnableConfig(configurable={"thread_id": uuid4()}),
        )
        print("Response:")
        result["messages"][-1].pretty_print()
    except Exception as e:
        print(f"Error caught: {e}")


def print_usage_instructions():
    """Print instructions for using these examples."""
    print("\n" + "=" * 80)
    print(" FNMA MBS Sentiment Analysis - Usage Examples")
    print("=" * 80)
    print("\nBefore running these examples:")
    print("\n1. Set up your environment:")
    print("   - Ensure OPENAI_API_KEY is set in .env file")
    print("   - Install dependencies: pip install -r requirements.txt")
    print("\n2. Prepare PDF files:")
    print("   - Obtain MBS research reports in PDF format")
    print("   - Update PDF paths in the examples")
    print("   - Ensure PDFs are text-based (not scanned images)")
    print("\n3. Run examples:")
    print("   - python examples/fnma_mbs_sentiment_example.py")
    print("\nAvailable examples:")
    print("   1. Basic PDF Analysis")
    print("   2. Focused Analysis on Specific Dimensions")
    print("   3. Multi-Turn Conversational Analysis")
    print("   4. Time Horizon-Specific Analysis")
    print("   5. Asking for Specific Insights")
    print("   6. Batch Processing Multiple Reports")
    print("   7. Error Handling and Validation")
    print("\n" + "=" * 80 + "\n")


async def run_all_examples():
    """Run all examples sequentially."""
    print_usage_instructions()

    try:
        # Run examples one by one
        # Uncomment the examples you want to run

        # await example_1_basic_analysis()
        # await example_2_focused_analysis()
        # await example_3_conversational_analysis()
        # await example_4_time_horizon_focus()
        # await example_5_comparative_question()
        # await example_6_batch_processing()
        # await example_7_error_handling()

        print("\nTo run examples, uncomment them in the run_all_examples() function")
        print("and update PDF paths with actual file locations.\n")

    except Exception as e:
        print(f"\nError running examples: {e}")
        print("\nTroubleshooting:")
        print("1. Check that OPENAI_API_KEY is set in .env")
        print("2. Verify PDF paths exist and are accessible")
        print("3. Ensure pypdf is installed: pip install pypdf")


if __name__ == "__main__":
    asyncio.run(run_all_examples())
