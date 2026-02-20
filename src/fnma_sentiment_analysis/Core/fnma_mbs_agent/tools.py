"""
FNMA MBS Sentiment Analysis Tools

This module contains the tools used by the FNMA MBS Agent to analyze
PDF documents for market sentiment.
"""

import os
import tempfile
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse
import urllib.request

from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

from src.fnma_sentiment_analysis.Core.fnma_mbs_agent.config import (
    TOOL_NAME,
    TOOL_DESCRIPTION,
    MBS_ANALYSIS_SYSTEM_PROMPT,
    MODEL_NAME,
    MODEL_TEMPERATURE,
    MAX_PDF_PAGES,
    MAX_TEXT_LENGTH,
    get_error_message
)


def is_url(path: str) -> bool:
    """
    Check if a path is a URL.

    Args:
        path: Path or URL string to check

    Returns:
        True if path is a URL, False otherwise
    """
    try:
        result = urlparse(path)
        return all([result.scheme, result.netloc]) and result.scheme in ['http', 'https']
    except:
        return False


def download_pdf_from_url(url: str) -> str:
    """
    Download a PDF from a URL to a temporary file.

    Args:
        url: URL of the PDF to download

    Returns:
        Path to the temporary file containing the downloaded PDF

    Raises:
        ValueError: If download fails or URL is invalid
    """
    try:
        # Validate URL format
        if not url.lower().endswith('.pdf') and '.pdf' not in url.lower():
            # Try to fetch anyway, but warn if it doesn't look like a PDF
            pass

        # Download the PDF to a temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
        temp_path = temp_file.name
        temp_file.close()

        # Set a user agent to avoid 403 errors from some servers
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})

        with urllib.request.urlopen(req, timeout=30) as response:
            with open(temp_path, 'wb') as out_file:
                out_file.write(response.read())

        return temp_path

    except urllib.error.HTTPError as e:
        raise ValueError(f"Failed to download PDF from URL: HTTP {e.code} - {e.reason}")
    except urllib.error.URLError as e:
        raise ValueError(f"Failed to download PDF from URL: {e.reason}")
    except Exception as e:
        raise ValueError(f"Failed to download PDF from URL: {str(e)}")


def extract_text_from_pdf(pdf_path: str, max_pages: int = MAX_PDF_PAGES) -> tuple[str, Optional[str]]:
    """
    Extract text from a PDF file or URL.

    Args:
        pdf_path: Path to the PDF file or URL
        max_pages: Maximum number of pages to process

    Returns:
        Tuple of (extracted text, temp_file_path if downloaded from URL else None)

    Raises:
        FileNotFoundError: If PDF file doesn't exist
        ValueError: If file is not a PDF or extraction fails
    """
    import pypdf

    temp_file_path = None
    actual_path = pdf_path

    # Check if input is a URL
    if is_url(pdf_path):
        try:
            temp_file_path = download_pdf_from_url(pdf_path)
            actual_path = temp_file_path
        except ValueError as e:
            raise ValueError(f"Error downloading PDF from URL: {str(e)}")

    # Validate file exists
    if not os.path.exists(actual_path):
        raise FileNotFoundError(get_error_message("file_not_found", path=actual_path))

    # Validate file extension
    if not actual_path.lower().endswith('.pdf'):
        extension = Path(actual_path).suffix
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
        raise ValueError(get_error_message("invalid_format", extension=extension))

    try:
        # Extract text from PDF
        with open(actual_path, 'rb') as file:
            pdf_reader = pypdf.PdfReader(file)
            num_pages = min(len(pdf_reader.pages), max_pages)

            text_parts = []
            for page_num in range(num_pages):
                page = pdf_reader.pages[page_num]
                text = page.extract_text()
                if text:
                    text_parts.append(text)

            full_text = "\n\n".join(text_parts)

            if not full_text.strip():
                if temp_file_path and os.path.exists(temp_file_path):
                    os.unlink(temp_file_path)
                raise ValueError(get_error_message("no_text"))

            # Truncate if too long
            if len(full_text) > MAX_TEXT_LENGTH:
                full_text = full_text[:MAX_TEXT_LENGTH]
                full_text += f"\n\n[Text truncated at {MAX_TEXT_LENGTH} characters]"

            return full_text, temp_file_path

    except Exception as e:
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)
        if isinstance(e, (FileNotFoundError, ValueError)):
            raise
        raise ValueError(get_error_message("extraction_failed", error=str(e)))


@tool
def fnma_mbs_sentiment_analysis(
    pdf_path: str,
    additional_context: Optional[str] = None
) -> str:
    """Analyze a PDF document for FNMA MBS market sentiment.

    This tool takes a PDF (from a local file path or URL) containing market research,
    reports, or economic data and produces a structured sentiment assessment across
    six key dimensions: Spread Dynamics, Prepayment Risk, Supply & Demand,
    Rate Environment, Credit Fundamentals, and Technicals.

    The analysis provides BULLISH/NEUTRAL/BEARISH assessments with specific metrics,
    trends, and actionable recommendations for MBS portfolio managers.

    Args:
        pdf_path: Local file path or URL to the PDF file to analyze (required).
            Can be either:
            - Absolute local path: "/path/to/mbs_report.pdf"
            - HTTP/HTTPS URL: "https://example.com/report.pdf"
        additional_context: Optional additional context or specific focus areas
            (e.g., "Focus on prepayment risk" or "Q1 2024 outlook")

    Returns:
        Structured MBS market sentiment analysis with dimensional assessments,
        multi-horizon outlook, and actionable recommendations.

    Examples:
        # Local file
        fnma_mbs_sentiment_analysis(
            pdf_path="/path/to/mbs_report.pdf",
            additional_context="Focus on near-term spread dynamics"
        )

        # URL
        fnma_mbs_sentiment_analysis(
            pdf_path="https://example.com/mbs_report.pdf",
            additional_context="Focus on prepayment risk"
        )
    """
    # Validate API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return get_error_message("api_key_missing")

    temp_file_path = None
    try:
        # Extract text from PDF (handles both local files and URLs)
        pdf_text, temp_file_path = extract_text_from_pdf(pdf_path)

        # Construct analysis prompt
        source_info = "URL" if is_url(pdf_path) else "local file"
        analysis_prompt = f"""Analyze the following MBS market document (from {source_info}) and provide a structured sentiment assessment.

DOCUMENT TEXT:
{pdf_text}

"""

        if additional_context:
            analysis_prompt += f"""
ADDITIONAL CONTEXT/FOCUS AREAS:
{additional_context}

"""

        analysis_prompt += """
Provide your analysis following the structured format specified in your system instructions.
Include specific metrics, dates, and data points from the document.
"""

        # Initialize model
        model = ChatOpenAI(
            model=MODEL_NAME,
            temperature=MODEL_TEMPERATURE,
            api_key=api_key
        )

        # Run analysis
        messages = [
            {"role": "system", "content": MBS_ANALYSIS_SYSTEM_PROMPT},
            {"role": "user", "content": analysis_prompt}
        ]

        response = model.invoke(messages)

        return response.content

    except FileNotFoundError as e:
        return str(e)
    except ValueError as e:
        return str(e)
    except Exception as e:
        return get_error_message("analysis_failed", error=str(e))
    finally:
        # Clean up temporary file if it was created
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.unlink(temp_file_path)
            except:
                pass  # Ignore cleanup errors


# Export tools
__all__ = ["fnma_mbs_sentiment_analysis"]
