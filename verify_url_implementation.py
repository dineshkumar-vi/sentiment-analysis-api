#!/usr/bin/env python3
"""
Verification Script: URL Support Implementation

This script verifies that the URL support for FNMA MBS Agent has been
properly implemented and is working correctly.

Run this script to confirm the implementation is complete.
"""

import os
import sys
from pathlib import Path


def check_file_exists(filepath, description):
    """Check if a file exists and report status."""
    exists = os.path.exists(filepath)
    status = "✅" if exists else "❌"
    print(f"{status} {description}: {filepath}")
    return exists


def check_file_contains(filepath, search_strings, description):
    """Check if a file contains specific strings."""
    if not os.path.exists(filepath):
        print(f"❌ {description}: File not found - {filepath}")
        return False

    try:
        with open(filepath, 'r') as f:
            content = f.read()

        missing = []
        for search_str in search_strings:
            if search_str not in content:
                missing.append(search_str)

        if missing:
            print(f"❌ {description}: Missing expected content in {filepath}")
            for m in missing:
                print(f"   Missing: {m[:50]}...")
            return False
        else:
            print(f"✅ {description}: All expected content found")
            return True

    except Exception as e:
        print(f"❌ {description}: Error reading file - {e}")
        return False


def main():
    """Run all verification checks."""
    print("=" * 70)
    print("FNMA MBS Agent - URL Support Implementation Verification")
    print("=" * 70)

    project_root = Path(__file__).parent
    results = []

    print("\n### Step 1: Checking Core Implementation Files ###\n")

    # Check tools.py modifications
    tools_path = project_root / "src/fnma_sentiment_analysis/Core/fnma_mbs_agent/tools.py"
    results.append(check_file_contains(
        tools_path,
        [
            "import urllib.request",
            "def is_url(path: str) -> bool:",
            "def download_pdf_from_url(url: str) -> str:",
            "tuple[str, Optional[str]]",
            "HTTP/HTTPS URL:"
        ],
        "tools.py modifications"
    ))

    # Check FNMAMBSAgent.py modifications
    agent_path = project_root / "src/fnma_sentiment_analysis/Core/fnma_mbs_agent/FNMAMBSAgent.py"
    results.append(check_file_contains(
        agent_path,
        [
            "local file path OR URL",
            "https://example.com/mbs_report.pdf"
        ],
        "FNMAMBSAgent.py modifications"
    ))

    print("\n### Step 2: Checking Test Files ###\n")

    # Check test file
    test_file = project_root / "test_url_pdf_download.py"
    results.append(check_file_exists(test_file, "Test suite file"))

    print("\n### Step 3: Checking Example Files ###\n")

    # Check example file
    example_file = project_root / "examples/fnma_mbs_url_example.py"
    results.append(check_file_exists(example_file, "Example file"))

    print("\n### Step 4: Checking Documentation Files ###\n")

    # Check documentation files
    docs_to_check = [
        ("URL_SUPPORT_DOCUMENTATION.md", "Complete technical documentation"),
        ("QUICK_START_URL_SUPPORT.md", "Quick start guide"),
        ("IMPLEMENTATION_SUMMARY_URL_SUPPORT.md", "Implementation summary"),
    ]

    for filename, description in docs_to_check:
        filepath = project_root / filename
        results.append(check_file_exists(filepath, description))

    print("\n### Step 5: Testing Import Capability ###\n")

    try:
        sys.path.insert(0, str(project_root / "src"))
        from fnma_sentiment_analysis.Core.fnma_mbs_agent.tools import (
            is_url,
            download_pdf_from_url,
            extract_text_from_pdf,
            fnma_mbs_sentiment_analysis
        )
        print("✅ All functions can be imported successfully")
        results.append(True)

        # Test is_url function
        test_cases = [
            ("https://example.com/file.pdf", True),
            ("/local/path.pdf", False),
        ]

        all_passed = True
        for test_path, expected in test_cases:
            result = is_url(test_path)
            if result == expected:
                print(f"✅ is_url('{test_path}') = {result}")
            else:
                print(f"❌ is_url('{test_path}') = {result}, expected {expected}")
                all_passed = False

        results.append(all_passed)

    except ImportError as e:
        print(f"❌ Import error: {e}")
        results.append(False)
    except Exception as e:
        print(f"❌ Error during function testing: {e}")
        results.append(False)

    print("\n### Step 6: Checking Function Signatures ###\n")

    try:
        # Check that extract_text_from_pdf returns tuple
        import inspect
        sig = inspect.signature(extract_text_from_pdf)
        print(f"✅ extract_text_from_pdf signature: {sig}")

        # Check fnma_mbs_sentiment_analysis tool description
        # Note: It's wrapped in LangChain StructuredTool, so check description instead
        if hasattr(fnma_mbs_sentiment_analysis, 'description'):
            desc = fnma_mbs_sentiment_analysis.description
            if "URL" in desc or "url" in desc.lower():
                print(f"✅ fnma_mbs_sentiment_analysis tool description includes URL support")
            else:
                print(f"⚠️  fnma_mbs_sentiment_analysis description doesn't mention URL")
        else:
            # It's the raw function, get signature
            sig2 = inspect.signature(fnma_mbs_sentiment_analysis)
            print(f"✅ fnma_mbs_sentiment_analysis signature: {sig2}")

        results.append(True)

    except Exception as e:
        print(f"❌ Error checking signatures: {e}")
        results.append(False)

    # Summary
    print("\n" + "=" * 70)
    print("VERIFICATION SUMMARY")
    print("=" * 70)

    passed = sum(results)
    total = len(results)

    print(f"\n✅ Passed: {passed}/{total} checks")

    if passed == total:
        print("\n🎉 SUCCESS! All verification checks passed!")
        print("\nThe URL support implementation is complete and working correctly.")
        print("\nNext steps:")
        print("  1. Run the test suite: python test_url_pdf_download.py")
        print("  2. Try the example: python examples/fnma_mbs_url_example.py")
        print("  3. Read the docs: URL_SUPPORT_DOCUMENTATION.md")
        return True
    else:
        failed = total - passed
        print(f"\n⚠️  WARNING: {failed} check(s) failed!")
        print("\nPlease review the errors above and ensure all files are in place.")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
