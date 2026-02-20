# FNMA MBS Agent - Quick Reference Card

## Agent Information

**Agent ID:** `fnma_mbs_sentiment_analysis`
**Purpose:** Analyze PDF documents for FNMA MBS market sentiment
**Model:** GPT-4o (OpenAI)
**Status:** ✅ Ready to Use

---

## Quick Start (3 Steps)

### 1. Setup

```bash
# Add to .env file
echo "OPENAI_API_KEY=your-key-here" >> .env

# Verify installation
python scripts/verify_fnma_mbs_agent.py
```

### 2. Basic Usage

```python
import asyncio
from uuid import uuid4
from dotenv import load_dotenv
from langchain_core.runnables import RunnableConfig

load_dotenv()
from src.fnma_sentiment_analysis.Core import get_agent

agent = get_agent("fnma_mbs_sentiment_analysis")

result = await agent.ainvoke(
    {"messages": [("user", "Analyze /path/to/report.pdf")]},
    config=RunnableConfig(configurable={"thread_id": uuid4()}),
)
print(result["messages"][-1].content)
```

### 3. Test

```bash
python test/fnma_mbs_agent_test.py
```

---

## Common Commands

```bash
# Verify installation
python scripts/verify_fnma_mbs_agent.py

# Run tests
python test/fnma_mbs_agent_test.py

# Run examples
python examples/fnma_mbs_sentiment_example.py

# Start API server
cd src/fnma_sentiment_analysis
python fnma_code_app.py

# Start Streamlit UI
cd src/fnma_sentiment_analysis
streamlit run fnma_code_ui.py
```

---

## API Endpoints

### REST API

```bash
# Invoke agent
curl -X POST "http://localhost:8000/invoke" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "fnma_mbs_sentiment_analysis",
    "message": "Analyze /path/to/report.pdf"
  }'

# Get agent info
curl "http://localhost:8000/agents"
```

---

## Python API

```python
# Get agent
from src.fnma_sentiment_analysis.Core import get_agent
agent = get_agent("fnma_mbs_sentiment_analysis")

# Get all agents
from src.fnma_sentiment_analysis.Core import get_all_agent_info
agents = get_all_agent_info()

# Analyze PDF
result = await agent.ainvoke(
    {"messages": [("user", "Analyze /docs/report.pdf")]},
    config=RunnableConfig(configurable={"thread_id": uuid4()}),
)

# With context
result = await agent.ainvoke(
    {"messages": [(
        "user",
        "Analyze /docs/report.pdf focusing on prepayment risk"
    )]},
    config=RunnableConfig(configurable={"thread_id": uuid4()}),
)
```

---

## Analysis Dimensions

1. **SPREAD DYNAMICS** - OAS, spreads, convexity
2. **PREPAYMENT RISK** - CPR, refinancing, burnout
3. **SUPPLY & DEMAND** - Fed holdings, bank demand
4. **RATE ENVIRONMENT** - Yield curve, volatility
5. **CREDIT FUNDAMENTALS** - HPA, LTV, delinquencies
6. **TECHNICALS** - Duration, hedging, TBA dynamics

---

## Output Format

```
## EXECUTIVE SUMMARY
[BULLISH/NEUTRAL/BEARISH overview]

## DIMENSIONAL ANALYSIS
[6 dimensions with metrics, trends, sentiment]

## OVERALL MARKET OUTLOOK
- Near-term (0-3M): [BULLISH/NEUTRAL/BEARISH]
- Medium-term (3-12M): [BULLISH/NEUTRAL/BEARISH]
- Structural View: [BULLISH/NEUTRAL/BEARISH]

## DATA GAPS & LIMITATIONS
[Missing data, conflicting signals]

## ACTIONABLE RECOMMENDATIONS
[2-4 specific recommendations]
```

---

## Common Use Cases

### Single PDF Analysis
```python
"Analyze this MBS report: /path/to/report.pdf"
```

### Focused Analysis
```python
"Analyze /path/to/report.pdf focusing on prepayment risk and supply/demand"
```

### Time Horizon Focus
```python
"Analyze /path/to/report.pdf and provide near-term (0-3M) outlook"
```

### Conversational
```python
# Same thread_id for context
"Analyze /path/to/report.pdf"
# Then: "What's the prepayment outlook?"
# Then: "How does this compare to last quarter?"
```

---

## Troubleshooting

| Error | Fix |
|-------|-----|
| "PDF file not found" | Use absolute path: `/full/path/to/file.pdf` |
| "OPENAI_API_KEY not found" | Add to `.env`: `OPENAI_API_KEY=sk-...` |
| "No text extracted" | Use text-based PDF (not scanned image) |
| Generic analysis | Add specific context or focus areas |

---

## File Locations

```
Core Files:
  src/fnma_sentiment_analysis/Core/fnma_mbs_agent/FNMAMBSAgent.py
  src/fnma_sentiment_analysis/Core/fnma_mbs_agent/config.py
  src/fnma_sentiment_analysis/Core/chat_agent/tools/fnma_mbs_sentiment_tool.py

Tests:
  test/fnma_mbs_agent_test.py

Examples:
  examples/fnma_mbs_sentiment_example.py

Docs:
  docs/FNMA_MBS_QUICK_START.md
  docs/FNMA_MBS_SENTIMENT_ANALYSIS.md
  README_FNMA_MBS.md

Verification:
  scripts/verify_fnma_mbs_agent.py
```

---

## Configuration

Edit: `src/fnma_sentiment_analysis/Core/fnma_mbs_agent/config.py`

```python
# Model settings
MODEL_NAME = "gpt-4o"
MODEL_TEMPERATURE = 0.3

# Processing limits
MAX_PDF_PAGES = 100
MAX_TEXT_LENGTH = 500000

# Analysis dimensions (customizable)
ANALYSIS_DIMENSIONS = [...]
TIME_HORIZONS = [...]
```

---

## Environment Variables

```env
# Required
OPENAI_API_KEY=your-openai-api-key

# Optional (for API server)
HOST=localhost
PORT=8000
```

---

## Dependencies

```bash
pip install pypdf>=6.7.0 langchain-openai langchain-core langgraph python-dotenv
```

Or:

```bash
pip install -r requirements.txt
```

---

## Performance

- **Analysis time:** 30-90 seconds
- **Max PDF size:** ~50 pages
- **Memory:** ~200MB per analysis
- **Concurrent:** Async/await supported

---

## Quick Test

```bash
# 1. Set API key
echo "OPENAI_API_KEY=your-key" >> .env

# 2. Verify
python scripts/verify_fnma_mbs_agent.py

# 3. Test (update PDF path in file)
python test/fnma_mbs_agent_test.py
```

---

## Documentation Links

- **Quick Start:** `docs/FNMA_MBS_QUICK_START.md`
- **Full Docs:** `docs/FNMA_MBS_SENTIMENT_ANALYSIS.md`
- **Summary:** `FNMA_MBS_AGENT_SUMMARY.md`
- **Main README:** `README_FNMA_MBS.md`

---

## Support Checklist

- [ ] Read Quick Start guide
- [ ] Run verification script
- [ ] Check environment variables
- [ ] Verify PDF path is absolute
- [ ] Test with sample PDF
- [ ] Review examples
- [ ] Check API key is valid

---

## One-Liner Examples

```python
# Basic
agent.ainvoke({"messages": [("user", "Analyze /docs/report.pdf")]})

# Focused
agent.ainvoke({"messages": [("user", "Analyze /docs/report.pdf focusing on spreads")]})

# Time horizon
agent.ainvoke({"messages": [("user", "Analyze /docs/report.pdf for Q1 outlook")]})
```

---

**Created:** February 20, 2026
**Status:** ✅ Production Ready
**Version:** 1.0
