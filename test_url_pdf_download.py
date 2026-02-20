#!/usr/bin/env python3
"""
Test script for URL-based PDF download and processing functionality.

This script demonstrates the new capability of the fnma_mbs_sentiment_analysis tool
to accept PDF URLs in addition to local file paths.
"""

import os
import sys
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from fnma_sentiment_analysis.Core.fnma_mbs_agent.tools import (
    is_url,
    download_pdf_from_url,
    extract_text_from_pdf
)


def test_is_url():
    """Test URL detection function."""
    print("\n=== Testing URL Detection ===")

    test_cases = [
        ("https://example.com/report.pdf", True),
        ("http://example.com/report.pdf", True),
        ("/path/to/local/file.pdf", False),
        ("C:\\Users\\file.pdf", False),
        ("ftp://example.com/file.pdf", False),
        ("example.com/file.pdf", False),
    ]

    for path, expected in test_cases:
        result = is_url(path)
        status = "✓" if result == expected else "✗"
        print(f"{status} is_url('{path}') = {result} (expected {expected})")


def test_download_from_sample_url():
    """Test downloading a PDF from a sample URL."""
    print("\n=== Testing PDF Download from URL ===")

    # Using a sample PDF URL (this is a publicly available test PDF)
    test_url = "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf"

    try:
        print(f"Attempting to download PDF from: {test_url}")
        temp_path = download_pdf_from_url(test_url)
        print(f"✓ Successfully downloaded to: {temp_path}")

        # Verify file exists
        if os.path.exists(temp_path):
            file_size = os.path.getsize(temp_path)
            print(f"✓ File exists, size: {file_size} bytes")

            # Clean up
            os.unlink(temp_path)
            print(f"✓ Temporary file cleaned up")
            return True
        else:
            print(f"✗ File was not created")
            return False

    except Exception as e:
        print(f"✗ Error downloading PDF: {e}")
        return False


def test_extract_text_from_url():
    """Test extracting text from a PDF URL."""
    print("\n=== Testing Text Extraction from URL ===")

    test_url = "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf"

    try:
        print(f"Attempting to extract text from: {test_url}")
        text, temp_path = extract_text_from_pdf(test_url, max_pages=5)

        print(f"✓ Successfully extracted text")
        print(f"  Text length: {len(text)} characters")
        print(f"  First 200 characters: {text[:200]}...")

        if temp_path:
            print(f"  Temporary file was used: {temp_path}")
            if os.path.exists(temp_path):
                print(f"  Note: Temporary file still exists (should be cleaned up by caller)")
                os.unlink(temp_path)
                print(f"  ✓ Cleaned up temporary file")

        return True

    except Exception as e:
        print(f"✗ Error extracting text: {e}")
        return False


def test_extract_text_from_local_file():
    """Test that local file functionality still works."""
    print("\n=== Testing Text Extraction from Local File ===")

    # Create a temporary test file
    import tempfile

    # Create a simple PDF for testing
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter

        with tempfile.NamedTemporaryFile(mode='w+b', suffix='.pdf', delete=False) as tmp:
            temp_path = tmp.name
            c = canvas.Canvas(temp_path, pagesize=letter)
            c.drawString(100, 750, "Test PDF for FNMA MBS Analysis")
            c.drawString(100, 730, "This is a test document.")
            c.save()

        print(f"Created test PDF: {temp_path}")

        # Test extraction
        text, temp_file = extract_text_from_pdf(temp_path, max_pages=1)

        print(f"✓ Successfully extracted text from local file")
        print(f"  Text length: {len(text)} characters")
        print(f"  Content: {text[:200]}")

        # Clean up
        os.unlink(temp_path)
        print(f"✓ Cleaned up test file")

        return True

    except ImportError:
        print("⚠ Skipping local file test (reportlab not installed)")
        print("  You can install it with: pip install reportlab")
        return None
    except Exception as e:
        print(f"✗ Error with local file: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("FNMA MBS Agent - URL PDF Support Test Suite")
    print("=" * 60)

    results = []

    # Test 1: URL detection
    test_is_url()

    # Test 2: Download from URL
    results.append(("URL Download", test_download_from_sample_url()))

    # Test 3: Extract text from URL
    results.append(("Text Extraction from URL", test_extract_text_from_url()))

    # Test 4: Local file still works
    local_result = test_extract_text_from_local_file()
    if local_result is not None:
        results.append(("Text Extraction from Local File", local_result))

    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")

    passed = sum(1 for _, r in results if r)
    total = len(results)
    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 All tests passed! The URL functionality is working correctly.")
    else:
        print("\n⚠ Some tests failed. Please review the errors above.")

    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
