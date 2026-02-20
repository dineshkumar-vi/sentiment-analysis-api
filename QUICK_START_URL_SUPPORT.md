# Quick Start: Using PDF URLs with FNMA MBS Agent

## What's New?

The FNMA MBS Sentiment Analysis tool now accepts **PDF URLs** in addition to local file paths! 🎉

## Quick Examples

### 1. Analyze PDF from URL

```python
from fnma_sentiment_analysis.Core.fnma_mbs_agent.tools import fnma_mbs_sentiment_analysis

# Just pass the URL instead of a file path!
result = fnma_mbs_sentiment_analysis(
    pdf_path="https://example.com/mbs_report.pdf",
    additional_context="Focus on prepayment risk"
)

print(result)
```

### 2. Use with the Agent

```python
from fnma_sentiment_analysis.Core.fnma_mbs_agent import fnma_mbs_chatbot

config = {"configurable": {"thread_id": "my_thread"}}

response = fnma_mbs_chatbot.invoke(
    {"messages": [{"role": "user", "content": "Analyze https://example.com/report.pdf"}]},
    config
)
```

### 3. Local Files Still Work!

```python
# No changes needed for existing code
result = fnma_mbs_sentiment_analysis(
    pdf_path="/path/to/local/report.pdf"
)
```

## How It Works

1. **Automatic Detection**: The tool detects if you provided a URL or local path
2. **Downloads Temporarily**: If it's a URL, downloads to a temp file
3. **Analyzes**: Extracts text and performs sentiment analysis
4. **Cleans Up**: Automatically deletes the temp file when done

## Supported Formats

✅ **Supported:**
- `https://example.com/report.pdf`
- `http://example.com/report.pdf`
- `/path/to/local/file.pdf`
- `C:\Users\Documents\report.pdf` (Windows)

❌ **Not Supported:**
- FTP URLs
- URLs requiring authentication
- Password-protected PDFs

## Testing

Run the test suite to verify everything works:

```bash
python test_url_pdf_download.py
```

Run the example:

```bash
python examples/fnma_mbs_url_example.py
```

## Common Issues

### HTTP 403 Error
**Problem:** Server blocks the request
**Solution:** The tool already sets a User-Agent header. If you still get 403, the URL may require authentication.

### Timeout Error
**Problem:** Download takes too long (>30 seconds)
**Solution:** Check if the URL is correct and the server is responsive.

### Not a PDF Error
**Problem:** The URL doesn't point to a valid PDF
**Solution:** Verify the URL ends with `.pdf` or returns a PDF content-type.

## Files Modified

- `src/fnma_sentiment_analysis/Core/fnma_mbs_agent/tools.py` - Added URL support
- `src/fnma_sentiment_analysis/Core/fnma_mbs_agent/FNMAMBSAgent.py` - Updated prompts

## Files Created

- `test_url_pdf_download.py` - Test suite
- `examples/fnma_mbs_url_example.py` - Usage examples
- `URL_SUPPORT_DOCUMENTATION.md` - Detailed documentation
- `QUICK_START_URL_SUPPORT.md` - This file

## Full Documentation

See `URL_SUPPORT_DOCUMENTATION.md` for complete technical details.

## Need Help?

1. Check `URL_SUPPORT_DOCUMENTATION.md` for detailed info
2. Run the test suite: `python test_url_pdf_download.py`
3. Try the example: `python examples/fnma_mbs_url_example.py`

---

**That's it!** Your FNMA MBS Agent now works with PDF URLs. No configuration needed! 🚀
