#!/usr/bin/env python3
"""
Example: Using FNMA MBS Agent with PDF URLs

This example demonstrates how to use the FNMA MBS Sentiment Analysis Agent
to analyze PDF documents from URLs instead of local file paths.

The tool now supports:
- Local file paths: "/path/to/report.pdf"
- HTTP URLs: "http://example.com/report.pdf"
- HTTPS URLs: "https://example.com/report.pdf"
"""

import os
import sys
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from fnma_sentiment_analysis.Core.fnma_mbs_agent import fnma_mbs_chatbot


def analyze_pdf_from_url(pdf_url: str, additional_context: str = None):
    """
    Analyze a PDF document from a URL using the FNMA MBS Agent.

    Args:
        pdf_url: URL to the PDF document
        additional_context: Optional context or focus areas for the analysis
    """
    print(f"\n{'='*60}")
    print(f"Analyzing PDF from URL: {pdf_url}")
    if additional_context:
        print(f"Additional Context: {additional_context}")
    print(f"{'='*60}\n")

    # Construct the request message
    if additional_context:
        message = f"Analyze this PDF document: {pdf_url}\n\nAdditional context: {additional_context}"
    else:
        message = f"Analyze this PDF document: {pdf_url}"

    # Create thread configuration
    config = {"configurable": {"thread_id": "example_url_thread"}}

    try:
        # Invoke the agent
        response = fnma_mbs_chatbot.invoke(
            {"messages": [{"role": "user", "content": message}]},
            config
        )

        # Extract and display the response
        if response and "messages" in response:
            for msg in response["messages"]:
                if hasattr(msg, "content") and msg.content:
                    print("\n" + "="*60)
                    print("ANALYSIS RESULT:")
                    print("="*60)
                    print(msg.content)

    except Exception as e:
        print(f"\n❌ Error during analysis: {e}")
        import traceback
        traceback.print_exc()


def main():
    """Run example analyses with PDF URLs."""

    # Check for OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ Error: OPENAI_API_KEY not found in environment variables.")
        print("Please set it in your .env file or environment.")
        return

    print("\n" + "="*60)
    print("FNMA MBS Agent - URL Analysis Examples")
    print("="*60)

    # Example 1: Public test PDF
    print("\n\n### Example 1: Analyzing a Sample PDF from URL ###")
    test_pdf_url = "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf"
    analyze_pdf_from_url(
        pdf_url=test_pdf_url,
        additional_context="This is a test document to verify URL functionality"
    )

    # Example 2: Placeholder for actual MBS report (replace with real URL)
    print("\n\n### Example 2: How to Analyze an Actual MBS Report ###")
    print("""
To analyze an actual MBS market report, replace the URL below with a real report URL:

    analyze_pdf_from_url(
        pdf_url="https://your-source.com/mbs_quarterly_report.pdf",
        additional_context="Focus on prepayment risk and spread dynamics"
    )

The tool will:
1. Download the PDF from the URL
2. Extract text from the document
3. Analyze the content for MBS market sentiment
4. Provide structured BULLISH/NEUTRAL/BEARISH assessments
5. Clean up the temporary downloaded file

Supported URL formats:
- https://example.com/report.pdf
- http://example.com/report.pdf
- Any publicly accessible PDF URL

Note: The PDF must be publicly accessible (no authentication required).
    """)

    print("\n" + "="*60)
    print("Examples completed!")
    print("="*60)


if __name__ == "__main__":
    main()
