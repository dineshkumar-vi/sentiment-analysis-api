# FNMA MBS Sentiment Analysis - Quick Start Guide

## What is it?

The FNMA MBS Sentiment Analysis Agent is an AI-powered tool that analyzes Mortgage-Backed Securities (MBS) market documents and provides structured sentiment assessments. It evaluates market conditions across six critical dimensions and provides BULLISH/NEUTRAL/BEARISH outlooks across multiple time horizons.

## Quick Setup

### 1. Prerequisites

```bash
# Python 3.10 or higher
python --version

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure API Key

Create or update `.env` file in project root:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

### 3. Verify Installation

```bash
python test/fnma_mbs_agent_test.py
```

## Basic Usage

### Simplest Example

```python
import asyncio
from uuid import uuid4
from dotenv import load_dotenv
from langchain_core.runnables import RunnableConfig

load_dotenv()

from src.fnma_sentiment_analysis.Core import get_agent

async def analyze_pdf():
    # Get the agent
    agent = get_agent("fnma_mbs_sentiment_analysis")

    # Analyze a PDF
    result = await agent.ainvoke(
        {"messages": [("user", "Analyze this report: /path/to/report.pdf")]},
        config=RunnableConfig(configurable={"thread_id": uuid4()}),
    )

    # Print results
    print(result["messages"][-1].content)

# Run it
asyncio.run(analyze_pdf())
```

## What You Get

### Structured Analysis Output

```
## EXECUTIVE SUMMARY
[Overall sentiment with 2-3 sentence overview]

## DIMENSIONAL ANALYSIS

### 1. SPREAD DYNAMICS
- Current levels: [specific metrics]
- Trend: [direction and magnitude]
- Sentiment: BULLISH/NEUTRAL/BEARISH
- Key factors: [bullet points]

### 2. PREPAYMENT RISK
[Similar structure...]

### 3. SUPPLY & DEMAND
[Similar structure...]

### 4. RATE ENVIRONMENT
[Similar structure...]

### 5. CREDIT FUNDAMENTALS
[Similar structure...]

### 6. TECHNICALS
[Similar structure...]

## OVERALL MARKET OUTLOOK

### Near-term (0-3M): BULLISH/NEUTRAL/BEARISH
[Specific reasoning]

### Medium-term (3-12M): BULLISH/NEUTRAL/BEARISH
[Specific reasoning]

### Structural View: BULLISH/NEUTRAL/BEARISH
[Specific reasoning]

## DATA GAPS & LIMITATIONS
[Missing data points or conflicting signals]

## ACTIONABLE RECOMMENDATIONS
[2-4 specific recommendations]
```

## Common Use Cases

### Use Case 1: Analyze Market Report

```python
# Analyze a Fed MBS report
result = await agent.ainvoke(
    {"messages": [("user", "Analyze /docs/fed_mbs_report.pdf")]},
    config=RunnableConfig(configurable={"thread_id": uuid4()}),
)
```

### Use Case 2: Focus on Specific Dimensions

```python
# Focus on prepayment risk and supply/demand
result = await agent.ainvoke(
    {"messages": [(
        "user",
        "Analyze /docs/report.pdf focusing on prepayment risk and supply/demand"
    )]},
    config=RunnableConfig(configurable={"thread_id": uuid4()}),
)
```

### Use Case 3: Multi-Turn Conversation

```python
# Maintain conversation context
thread_id = uuid4()
config = RunnableConfig(configurable={"thread_id": thread_id})

# First: Analyze report
result1 = await agent.ainvoke(
    {"messages": [("user", "Analyze /docs/report.pdf")]},
    config=config,
)

# Then: Ask follow-up
result2 = await agent.ainvoke(
    {"messages": [("user", "What's the near-term outlook?")]},
    config=config,
)
```

## API Access

### Via REST API

```bash
curl -X POST "http://localhost:8000/invoke" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "fnma_mbs_sentiment_analysis",
    "message": "Analyze this report: /path/to/report.pdf",
    "thread_id": "optional-thread-id"
  }'
```

### Via Streamlit UI

1. Start the application:
   ```bash
   cd src/fnma_sentiment_analysis
   streamlit run fnma_code_ui.py
   ```

2. Select "fnma_mbs_sentiment_analysis" from the agent dropdown

3. Enter your message with PDF path

## Troubleshooting

### Error: "PDF file not found"

**Problem:** The PDF path is incorrect or relative

**Solution:** Use absolute paths
- ✅ Good: `/Users/john/docs/report.pdf`
- ❌ Bad: `~/docs/report.pdf`
- ❌ Bad: `docs/report.pdf`

### Error: "OPENAI_API_KEY not found"

**Problem:** API key not configured

**Solution:** Add to `.env` file:
```env
OPENAI_API_KEY=sk-...your-key...
```

### Error: "No text could be extracted"

**Problem:** PDF is image-based or encrypted

**Solution:**
- Convert scanned PDFs using OCR
- Remove password protection
- Use text-based PDFs

### Analysis seems generic

**Problem:** Not enough context provided

**Solution:** Add specific focus areas:
```python
"Analyze /path/to/report.pdf with focus on Q1 2024 prepayment trends"
```

## Tips for Best Results

### 1. Use Recent Reports
- Use reports from the last 1-2 quarters
- Ensure data is current and relevant

### 2. Provide Context
- Specify what you're interested in
- Mention time horizons of concern
- Reference specific dimensions

### 3. Ask Follow-ups
- Use same thread_id for related questions
- Build on previous analysis
- Drill into specific areas

### 4. Quality PDFs
- Text-based PDFs work best
- Avoid scanned documents
- Comprehensive reports yield better analysis

## Next Steps

1. **Read Full Documentation**: See `docs/FNMA_MBS_SENTIMENT_ANALYSIS.md`

2. **Try Examples**: Run examples in `examples/fnma_mbs_sentiment_example.py`

3. **Run Tests**: Execute `test/fnma_mbs_agent_test.py`

4. **Integrate**: Add to your workflow via API or Python

## Support

For detailed documentation, see:
- Full Documentation: `docs/FNMA_MBS_SENTIMENT_ANALYSIS.md`
- Code Examples: `examples/fnma_mbs_sentiment_example.py`
- Test Suite: `test/fnma_mbs_agent_test.py`

## Key Files

```
sentiment-analysis-api/
├── src/fnma_sentiment_analysis/
│   ├── Core/
│   │   ├── fnma_mbs_agent/
│   │   │   ├── __init__.py
│   │   │   └── FNMAMBSAgent.py
│   │   └── chat_agent/tools/
│   │       └── fnma_mbs_sentiment_tool.py
├── test/
│   └── fnma_mbs_agent_test.py
├── examples/
│   └── fnma_mbs_sentiment_example.py
└── docs/
    ├── FNMA_MBS_SENTIMENT_ANALYSIS.md
    └── FNMA_MBS_QUICK_START.md (this file)
```

## One-Minute Test

```bash
# 1. Set API key
echo "OPENAI_API_KEY=your-key-here" >> .env

# 2. Install dependencies
pip install pypdf langchain-openai

# 3. Test
python test/fnma_mbs_agent_test.py

# 4. Update PDF path in test file and run again
```

That's it! You're ready to analyze MBS market sentiment from PDF documents.
