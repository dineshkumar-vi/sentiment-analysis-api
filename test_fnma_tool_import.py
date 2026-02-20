"""
Test script to verify fnma_mbs_sentiment_analysis tool is correctly imported
and available for use in the project.
"""

import sys
from pathlib import Path

def test_tool_import():
    """Test that the tool can be imported from various paths."""
    print("=" * 80)
    print("TESTING: fnma_mbs_sentiment_analysis Tool Import Verification")
    print("=" * 80)

    # Test 1: Import from tools module
    print("\n[Test 1] Importing tool from tools module...")
    try:
        from src.fnma_sentiment_analysis.Core.fnma_mbs_agent.tools import fnma_mbs_sentiment_analysis
        print("✓ Successfully imported from tools module")
        print(f"  Tool name: {fnma_mbs_sentiment_analysis.name}")
        print(f"  Tool description: {fnma_mbs_sentiment_analysis.description[:80]}...")
    except ImportError as e:
        print(f"✗ Failed to import from tools module: {e}")
        return False

    # Test 2: Import from __init__.py
    print("\n[Test 2] Importing tool from __init__.py...")
    try:
        from src.fnma_sentiment_analysis.Core.fnma_mbs_agent import fnma_mbs_sentiment_analysis
        print("✓ Successfully imported from __init__.py")
    except ImportError as e:
        print(f"✗ Failed to import from __init__.py: {e}")
        return False

    # Test 3: Import agent
    print("\n[Test 3] Importing agent...")
    try:
        from src.fnma_sentiment_analysis.Core.fnma_mbs_agent import fnma_mbs_chatbot
        print("✓ Successfully imported agent (fnma_mbs_chatbot)")
        print(f"  Agent type: {type(fnma_mbs_chatbot).__name__}")
    except ImportError as e:
        print(f"✗ Failed to import agent: {e}")
        return False

    # Test 4: Load agent via get_agent
    print("\n[Test 4] Loading agent via get_agent...")
    try:
        from src.fnma_sentiment_analysis.Core import get_agent
        agent = get_agent('fnma_sentiment_analysis')
        print("✓ Successfully loaded agent via get_agent")
        print(f"  Agent type: {type(agent).__name__}")
    except Exception as e:
        print(f"✗ Failed to load agent via get_agent: {e}")
        return False

    # Test 5: Verify tool is properly configured
    print("\n[Test 5] Verifying tool is properly configured...")
    try:
        from src.fnma_sentiment_analysis.Core.fnma_mbs_agent.tools import fnma_mbs_sentiment_analysis

        # Check if it's a LangChain tool
        if hasattr(fnma_mbs_sentiment_analysis, 'name') and \
           hasattr(fnma_mbs_sentiment_analysis, 'description') and \
           hasattr(fnma_mbs_sentiment_analysis, 'invoke'):
            print("✓ Tool is properly configured as a LangChain tool")
            print(f"  Tool has 'name' attribute: {fnma_mbs_sentiment_analysis.name}")
            print(f"  Tool has 'description' attribute: True")
            print(f"  Tool has 'invoke' method: True")
            print(f"  Tool type: {type(fnma_mbs_sentiment_analysis).__name__}")
        else:
            print("✗ Tool is not properly configured")
            return False
    except Exception as e:
        print(f"✗ Failed to verify tool: {e}")
        return False

    # Test 6: Check FNMAMBSAgent imports the tool correctly
    print("\n[Test 6] Verifying FNMAMBSAgent uses the tool...")
    try:
        from src.fnma_sentiment_analysis.Core.fnma_mbs_agent.FNMAMBSAgent import TOOLS

        if len(TOOLS) > 0:
            print(f"✓ FNMAMBSAgent has {len(TOOLS)} tool(s) registered")
            for tool in TOOLS:
                print(f"  - {tool.name}")
        else:
            print("✗ FNMAMBSAgent has no tools registered")
            return False
    except Exception as e:
        print(f"✗ Failed to check FNMAMBSAgent tools: {e}")
        return False

    # Test 7: Verify file structure
    print("\n[Test 7] Verifying file structure...")
    base_path = Path(__file__).parent / "src" / "fnma_sentiment_analysis" / "Core" / "fnma_mbs_agent"

    required_files = {
        "__init__.py": base_path / "__init__.py",
        "FNMAMBSAgent.py": base_path / "FNMAMBSAgent.py",
        "tools.py": base_path / "tools.py",
        "config.py": base_path / "config.py"
    }

    all_exist = True
    for name, path in required_files.items():
        if path.exists():
            print(f"  ✓ {name} exists")
        else:
            print(f"  ✗ {name} missing")
            all_exist = False

    if not all_exist:
        return False

    print("\n" + "=" * 80)
    print("ALL TESTS PASSED!")
    print("=" * 80)
    print("\n✓ The fnma_mbs_sentiment_analysis tool is correctly imported")
    print("✓ The tool is available for use in the project")
    print("✓ All import paths are working correctly")
    print("\nYou can now use the tool in your code:")
    print("  from src.fnma_sentiment_analysis.Core.fnma_mbs_agent import fnma_mbs_sentiment_analysis")
    print("  or")
    print("  from src.fnma_sentiment_analysis.Core import get_agent")
    print("  agent = get_agent('fnma_sentiment_analysis')")

    return True


if __name__ == "__main__":
    success = test_tool_import()
    sys.exit(0 if success else 1)
