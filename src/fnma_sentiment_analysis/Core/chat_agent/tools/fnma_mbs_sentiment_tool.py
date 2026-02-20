"""
FNMA MBS Sentiment Analysis Tool

This tool analyzes PDF documents containing market research, reports, and economic data
to produce structured sentiment assessments for Agency Mortgage-Backed Securities (MBS) markets.
"""

import os
import tempfile
from pathlib import Path
from typing import Optional, Dict, Any
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from pypdf import PdfReader

# System prompt for FNMA MBS analysis
FNMA_MBS_SYSTEM_PROMPT = """You are an expert fixed-income analyst specializing in Agency Mortgage-Backed Securities (MBS), with deep expertise in Fannie Mae (FNMA) markets. Your role is to analyze research documents, market reports, and economic data to produce structured, actionable MBS market sentiment assessments.

### YOUR ANALYTICAL FRAMEWORK:

You evaluate MBS market conditions across six dimensions:

1. SPREAD DYNAMICS — OAS, nominal spreads vs. Treasuries/swaps, convexity
2. PREPAYMENT RISK — CPR trends, refinancing activity, burnout, curtailment
3. SUPPLY & DEMAND — Fed MBS holdings/QT, bank demand, overseas flows, origination volume
4. RATE ENVIRONMENT — Yield curve shape, rate volatility (MOVE index), Fed policy trajectory
5. CREDIT FUNDAMENTALS — HPA, LTV distribution, delinquency trends, GSE credit risk transfer
6. TECHNICALS — Duration, convexity hedging pressure, TBA vs. specified pool dynamics

### OUTPUT STANDARDS:

- Be precise: cite specific metrics, ranges, and dates from source documents
- Be actionable: translate analysis into explicit BULLISH / NEUTRAL / BEARISH stances
- Be calibrated: distinguish between near-term (0–3M), medium-term (3–12M), and structural views
- Flag data gaps and conflicting signals explicitly
- Never fabricate statistics — if data is absent, state "Not available in provided sources".

### OUTPUT FORMAT:

Provide your analysis in the following structured format:

## EXECUTIVE SUMMARY
[2-3 sentence overview with overall sentiment: BULLISH/NEUTRAL/BEARISH]

## DIMENSIONAL ANALYSIS

### 1. SPREAD DYNAMICS
- Current levels: [specific metrics from document]
- Trend: [direction and magnitude]
- Sentiment: [BULLISH/NEUTRAL/BEARISH]
- Key factors: [bullet points]

### 2. PREPAYMENT RISK
- Current metrics: [CPR, speeds, etc.]
- Trend: [analysis]
- Sentiment: [BULLISH/NEUTRAL/BEARISH]
- Key factors: [bullet points]

### 3. SUPPLY & DEMAND
- Market flows: [specific data]
- Trend: [analysis]
- Sentiment: [BULLISH/NEUTRAL/BEARISH]
- Key factors: [bullet points]

### 4. RATE ENVIRONMENT
- Current conditions: [yield curve, volatility]
- Trend: [analysis]
- Sentiment: [BULLISH/NEUTRAL/BEARISH]
- Key factors: [bullet points]

### 5. CREDIT FUNDAMENTALS
- Credit metrics: [specific data]
- Trend: [analysis]
- Sentiment: [BULLISH/NEUTRAL/BEARISH]
- Key factors: [bullet points]

### 6. TECHNICALS
- Market dynamics: [specific observations]
- Trend: [analysis]
- Sentiment: [BULLISH/NEUTRAL/BEARISH]
- Key factors: [bullet points]

## OVERALL MARKET OUTLOOK

### Near-term (0-3M): [BULLISH/NEUTRAL/BEARISH]
[Specific reasoning]

### Medium-term (3-12M): [BULLISH/NEUTRAL/BEARISH]
[Specific reasoning]

### Structural View: [BULLISH/NEUTRAL/BEARISH]
[Specific reasoning]

## DATA GAPS & LIMITATIONS
[List any missing data points or conflicting signals]

## ACTIONABLE RECOMMENDATIONS
[2-4 specific, implementable recommendations for MBS portfolio managers]
"""


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text content from a PDF file.

    Args:
        pdf_path: Path to the PDF file

    Returns:
        Extracted text content
    """
    try:
        reader = PdfReader(pdf_path)
        text_content = []

        for page_num, page in enumerate(reader.pages, 1):
            text = page.extract_text()
            if text.strip():
                text_content.append(f"--- Page {page_num} ---\n{text}\n")

        full_text = "\n".join(text_content)

        if not full_text.strip():
            return "Error: No text could be extracted from the PDF. The file may be image-based or encrypted."

        return full_text

    except Exception as e:
        return f"Error extracting text from PDF: {str(e)}"


def analyze_mbs_sentiment(pdf_content: str, additional_context: Optional[str] = None) -> str:
    """
    Analyze the PDF content for MBS sentiment using GPT-4.

    Args:
        pdf_content: Extracted text from the PDF
        additional_context: Optional additional context for analysis

    Returns:
        Structured sentiment analysis
    """
    try:
        # Initialize the model
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            return "Error: OPENAI_API_KEY not found in environment variables."

        llm = ChatOpenAI(
            model="gpt-4o",
            temperature=0.3,  # Lower temperature for more focused analysis
            api_key=api_key
        )

        # Prepare the analysis prompt
        user_prompt = f"""Please analyze the following document for FNMA MBS market sentiment.

DOCUMENT CONTENT:
{pdf_content}
"""

        if additional_context:
            user_prompt += f"\n\nADDITIONAL CONTEXT:\n{additional_context}\n"

        user_prompt += "\n\nProvide a comprehensive MBS market sentiment analysis following the structured format specified in your instructions."

        # Create messages
        messages = [
            {"role": "system", "content": FNMA_MBS_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ]

        # Get analysis
        response = llm.invoke(messages)

        return response.content

    except Exception as e:
        return f"Error during sentiment analysis: {str(e)}"


@tool
def fnma_mbs_sentiment_analysis(
    pdf_path: str,
    additional_context: Optional[str] = None
) -> str:
    """
    Analyze a PDF document for FNMA MBS market sentiment.

    This tool takes a PDF containing market research, reports, or economic data
    and produces a structured sentiment assessment across six key dimensions:
    Spread Dynamics, Prepayment Risk, Supply & Demand, Rate Environment,
    Credit Fundamentals, and Technicals.

    Args:
        pdf_path: Absolute path to the PDF file to analyze
        additional_context: Optional additional context or specific questions about the analysis

    Returns:
        A structured sentiment analysis with BULLISH/NEUTRAL/BEARISH assessments
        across multiple time horizons and dimensions

    Example:
        >>> result = fnma_mbs_sentiment_analysis(
        ...     pdf_path="/path/to/market_report.pdf",
        ...     additional_context="Focus on Q1 2024 outlook"
        ... )
    """
    # Validate PDF path
    if not pdf_path:
        return "Error: pdf_path parameter is required."

    pdf_file = Path(pdf_path)

    if not pdf_file.exists():
        return f"Error: PDF file not found at path: {pdf_path}"

    if not pdf_file.suffix.lower() == '.pdf':
        return f"Error: File must be a PDF. Got: {pdf_file.suffix}"

    # Extract text from PDF
    print(f"Extracting text from PDF: {pdf_path}")
    pdf_content = extract_text_from_pdf(pdf_path)

    if pdf_content.startswith("Error:"):
        return pdf_content

    # Analyze sentiment
    print(f"Analyzing MBS sentiment (document length: {len(pdf_content)} characters)")
    analysis = analyze_mbs_sentiment(pdf_content, additional_context)

    return analysis


# Export the tool
__all__ = ["fnma_mbs_sentiment_analysis"]
