"""
Configuration for FNMA MBS Sentiment Analysis Agent

This module contains configuration settings that can be customized
for the MBS sentiment analysis agent.
"""

from typing import Dict, List

# Agent Configuration
AGENT_NAME = "fnma_mbs_sentiment_analysis"
AGENT_DESCRIPTION = "Expert fixed-income analyst for FNMA MBS market sentiment analysis from PDF documents."

# Model Configuration
MODEL_NAME = "gpt-4o"
MODEL_TEMPERATURE = 0.3  # Lower temperature for more focused, consistent analysis
MODEL_STREAMING = True

# Analysis Configuration
ANALYSIS_DIMENSIONS = [
    "SPREAD DYNAMICS",
    "PREPAYMENT RISK",
    "SUPPLY & DEMAND",
    "RATE ENVIRONMENT",
    "CREDIT FUNDAMENTALS",
    "TECHNICALS"
]

TIME_HORIZONS = [
    "Near-term (0-3M)",
    "Medium-term (3-12M)",
    "Structural View"
]

SENTIMENT_VALUES = ["BULLISH", "NEUTRAL", "BEARISH"]

# PDF Processing Configuration
MAX_PDF_PAGES = 100  # Maximum number of pages to process
MAX_TEXT_LENGTH = 500000  # Maximum character length for analysis
PDF_ENCODING = "utf-8"

# Tool Configuration
TOOL_NAME = "fnma_mbs_sentiment_analysis"
TOOL_DESCRIPTION = """Analyze a PDF document for FNMA MBS market sentiment.

This tool takes a PDF containing market research, reports, or economic data
and produces a structured sentiment assessment across six key dimensions:
Spread Dynamics, Prepayment Risk, Supply & Demand, Rate Environment,
Credit Fundamentals, and Technicals."""

# System Prompt Template
SYSTEM_PROMPT_TEMPLATE = """You are an expert fixed-income analyst specializing in Agency Mortgage-Backed Securities (MBS), with deep expertise in Fannie Mae (FNMA) markets.

You have access to a specialized tool for analyzing MBS market sentiment:

**{tool_name}** - Analyzes PDF documents for MBS market sentiment
   Required params: pdf_path (absolute path to PDF file)
   Optional params: additional_context (any specific focus areas or questions)

   This tool evaluates MBS market conditions across six dimensions:
   {dimensions_list}

YOUR ROLE:
- When users provide a PDF file path, use the {tool_name} tool to analyze it
- When users ask about MBS markets, sentiment, or related topics, guide them to provide a PDF for analysis
- After receiving analysis results, help interpret findings and answer follow-up questions
- Provide context and explanations about MBS market dynamics when asked

IMPORTANT:
- Always use the tool when a PDF path is provided
- The tool produces structured {sentiment_values} assessments with supporting data
- Analysis covers {time_horizons}
- Never fabricate MBS market data - rely on the tool's analysis

EXAMPLE INTERACTIONS:
- User: "Analyze this report: /path/to/mbs_report.pdf"
  -> Use {tool_name} with pdf_path="/path/to/mbs_report.pdf"

- User: "What's the outlook for FNMA MBS in Q1?"
  -> Ask: "I can analyze MBS market sentiment from research reports. Please provide the path to a PDF document you'd like me to analyze."

- User: "Analyze /docs/fed_report.pdf and focus on prepayment risk"
  -> Use {tool_name} with pdf_path="/docs/fed_report.pdf" and additional_context="Focus on prepayment risk"
"""

# MBS Analysis System Prompt (used by the tool)
MBS_ANALYSIS_SYSTEM_PROMPT = """You are an expert fixed-income analyst specializing in Agency Mortgage-Backed Securities (MBS), with deep expertise in Fannie Mae (FNMA) markets. Your role is to analyze research documents, market reports, and economic data to produce structured, actionable MBS market sentiment assessments.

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

# Output Format Configuration
OUTPUT_SECTIONS = [
    "EXECUTIVE SUMMARY",
    "DIMENSIONAL ANALYSIS",
    "OVERALL MARKET OUTLOOK",
    "DATA GAPS & LIMITATIONS",
    "ACTIONABLE RECOMMENDATIONS"
]

# Error Messages
ERROR_MESSAGES = {
    "no_pdf_path": "Error: pdf_path parameter is required.",
    "file_not_found": "Error: PDF file not found at path: {path}",
    "invalid_format": "Error: File must be a PDF. Got: {extension}",
    "extraction_failed": "Error extracting text from PDF: {error}",
    "no_text": "Error: No text could be extracted from the PDF. The file may be image-based or encrypted.",
    "analysis_failed": "Error during sentiment analysis: {error}",
    "api_key_missing": "Error: OPENAI_API_KEY not found in environment variables."
}

# Logging Configuration
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Feature Flags
ENABLE_DEBUG_LOGGING = False
ENABLE_TOKEN_COUNTING = False
ENABLE_CACHE = False  # Future: cache analysis results


def get_system_prompt() -> str:
    """
    Generate the system prompt for the agent.

    Returns:
        Formatted system prompt string
    """
    dimensions_list = "\n   ".join([f"{i+1}. {dim}" for i, dim in enumerate(ANALYSIS_DIMENSIONS)])
    sentiment_values = "/".join(SENTIMENT_VALUES)
    time_horizons = ", ".join(TIME_HORIZONS)

    return SYSTEM_PROMPT_TEMPLATE.format(
        tool_name=TOOL_NAME,
        dimensions_list=dimensions_list,
        sentiment_values=sentiment_values,
        time_horizons=time_horizons
    )


def get_error_message(error_type: str, **kwargs) -> str:
    """
    Get formatted error message.

    Args:
        error_type: Type of error (key in ERROR_MESSAGES)
        **kwargs: Values to format into the error message

    Returns:
        Formatted error message
    """
    template = ERROR_MESSAGES.get(error_type, "Unknown error occurred.")
    return template.format(**kwargs)


# Export configuration
__all__ = [
    "AGENT_NAME",
    "AGENT_DESCRIPTION",
    "MODEL_NAME",
    "MODEL_TEMPERATURE",
    "MODEL_STREAMING",
    "ANALYSIS_DIMENSIONS",
    "TIME_HORIZONS",
    "SENTIMENT_VALUES",
    "MAX_PDF_PAGES",
    "MAX_TEXT_LENGTH",
    "TOOL_NAME",
    "TOOL_DESCRIPTION",
    "SYSTEM_PROMPT_TEMPLATE",
    "MBS_ANALYSIS_SYSTEM_PROMPT",
    "OUTPUT_SECTIONS",
    "ERROR_MESSAGES",
    "get_system_prompt",
    "get_error_message"
]
