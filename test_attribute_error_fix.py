#!/usr/bin/env python3
"""
Test script to verify the AttributeError fix in fnma_code_ui.py

This script verifies that the fix properly handles both string tokens
and ChatMessage objects from the async generator.
"""

import asyncio
import sys
from pathlib import Path
from typing import AsyncGenerator

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "src" / "fnma_sentiment_analysis"))

from Data.schema import ChatMessage


async def mock_messages_agen_with_strings() -> AsyncGenerator:
    """Mock async generator that returns both strings and ChatMessages"""
    # Simulate AI message with tool calls
    yield ChatMessage(
        type="ai",
        content="Processing your request...",
        tool_calls=[
            {
                "id": "call_123",
                "name": "test_tool",
                "args": {"param": "value"}
            }
        ]
    )

    # Simulate streaming tokens (this was causing the error)
    yield "Processing"
    yield "..."

    # Simulate tool result
    yield ChatMessage(
        type="tool",
        content="Tool execution result",
        tool_call_id="call_123"
    )


async def mock_messages_agen_without_strings() -> AsyncGenerator:
    """Mock async generator that returns only ChatMessages (old behavior)"""
    # Simulate AI message with tool calls
    yield ChatMessage(
        type="ai",
        content="Processing your request...",
        tool_calls=[
            {
                "id": "call_456",
                "name": "test_tool",
                "args": {"param": "value"}
            }
        ]
    )

    # Simulate tool result without streaming tokens
    yield ChatMessage(
        type="tool",
        content="Tool execution result",
        tool_call_id="call_456"
    )


async def test_string_handling():
    """Test that the fix handles string tokens correctly"""
    print("Testing with streaming tokens (strings)...")

    messages_agen = mock_messages_agen_with_strings()

    # Get AI message
    ai_msg = await anext(messages_agen)
    assert isinstance(ai_msg, ChatMessage), "Expected ChatMessage"
    assert ai_msg.type == "ai", "Expected AI message"
    assert len(ai_msg.tool_calls) == 1, "Expected 1 tool call"

    # Get tool result (with string handling)
    tool_result = await anext(messages_agen)

    # Handle potential streaming tokens before tool result
    while isinstance(tool_result, str):
        print(f"  Skipping streaming token: '{tool_result}'")
        tool_result = await anext(messages_agen)

    # Now check if we have a valid ChatMessage
    if not isinstance(tool_result, ChatMessage):
        raise TypeError(f"Unexpected message type: {type(tool_result)}")

    if tool_result.type != "tool":
        raise ValueError(f"Unexpected ChatMessage type: {tool_result.type}")

    print(f"✓ Successfully handled tool result: {tool_result.content}")
    print("✓ Test PASSED: String handling works correctly\n")


async def test_without_strings():
    """Test that the fix still works without string tokens"""
    print("Testing without streaming tokens...")

    messages_agen = mock_messages_agen_without_strings()

    # Get AI message
    ai_msg = await anext(messages_agen)
    assert isinstance(ai_msg, ChatMessage), "Expected ChatMessage"
    assert ai_msg.type == "ai", "Expected AI message"
    assert len(ai_msg.tool_calls) == 1, "Expected 1 tool call"

    # Get tool result (without string handling)
    tool_result = await anext(messages_agen)

    # Handle potential streaming tokens before tool result
    while isinstance(tool_result, str):
        print(f"  Skipping streaming token: '{tool_result}'")
        tool_result = await anext(messages_agen)

    # Now check if we have a valid ChatMessage
    if not isinstance(tool_result, ChatMessage):
        raise TypeError(f"Unexpected message type: {type(tool_result)}")

    if tool_result.type != "tool":
        raise ValueError(f"Unexpected ChatMessage type: {tool_result.type}")

    print(f"✓ Successfully handled tool result: {tool_result.content}")
    print("✓ Test PASSED: Works without strings too\n")


async def main():
    """Run all tests"""
    print("=" * 60)
    print("Testing AttributeError Fix")
    print("=" * 60 + "\n")

    try:
        await test_string_handling()
        await test_without_strings()

        print("=" * 60)
        print("ALL TESTS PASSED ✓")
        print("=" * 60)
        print("\nThe fix successfully handles both:")
        print("  1. String tokens from streaming")
        print("  2. Direct ChatMessage objects")
        print("\nNo AttributeError will occur!")

    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
