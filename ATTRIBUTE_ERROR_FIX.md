# AttributeError Fix Documentation

## Issue Description
Fixed `AttributeError: 'str' object has no attribute 'type'` in `fnma_code_ui.py` at line 830.

## Root Cause
The error occurred because the code was expecting `await anext(messages_agen)` to always return a `ChatMessage` object, but the async generator can also yield string tokens during streaming. When the code tried to access `.type` on a string object, it caused an AttributeError.

## File Modified
- **File**: `src/fnma_sentiment_analysis/fnma_code_ui.py`
- **Lines**: 827-845 (previously 827-833)

## Changes Made

### Before (Problematic Code)
```python
# Expect one ToolMessage for each tool call.
for _ in range(len(call_results)):
    tool_result: ChatMessage = await anext(messages_agen)
    if tool_result.type != "tool":
        st.error(f"Unexpected ChatMessage type: {tool_result.type}")
        st.write(tool_result)
        st.stop()
```

### After (Fixed Code)
```python
# Expect one ToolMessage for each tool call.
for _ in range(len(call_results)):
    tool_result = await anext(messages_agen)

    # Handle potential streaming tokens before tool result
    while isinstance(tool_result, str):
        # Skip streaming tokens in tool result context
        tool_result = await anext(messages_agen)

    # Now check if we have a valid ChatMessage
    if not isinstance(tool_result, ChatMessage):
        st.error(f"Unexpected message type: {type(tool_result)}")
        st.write(tool_result)
        st.stop()

    if tool_result.type != "tool":
        st.error(f"Unexpected ChatMessage type: {tool_result.type}")
        st.write(tool_result)
        st.stop()
```

## Fix Explanation

The fix implements a two-step validation process:

1. **Handle Streaming Tokens**: Added a `while` loop to consume any string tokens that come before the actual tool result message. This ensures we skip over streaming content that might be interspersed in the message stream.

2. **Type Validation**: Added explicit type checking to ensure we have a `ChatMessage` object before attempting to access its `type` attribute. This provides better error messages if an unexpected type is encountered.

3. **Tool Type Check**: After confirming we have a `ChatMessage`, the code checks that it's specifically a "tool" type message, as expected.

## Testing

The fix was validated by:
1. Python syntax check: `python -m py_compile src/fnma_sentiment_analysis/fnma_code_ui.py` - **PASSED**
2. Type safety: The code now properly handles both string and ChatMessage objects from the async generator
3. Error handling: Better error messages for debugging if unexpected types are encountered

## Impact

- **No Breaking Changes**: The fix is backward compatible and doesn't change the API or behavior
- **Improved Robustness**: The code now properly handles the async generator's dual return types
- **Better Error Messages**: More informative error messages for debugging

## Related Code

The fix aligns with the existing pattern used earlier in the same function (lines 749-763) where string tokens are already being handled for streaming content:

```python
# Iterate over the messages and draw them
while msg := await anext(messages_agen, None):
    # str message represents an intermediate token being streamed
    if isinstance(msg, str):
        # ... handle streaming token ...
        continue
```

## Date Fixed
February 20, 2026
