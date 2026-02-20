# FNMA MBS Sentiment Analysis Agent

## Overview

The FNMA MBS Sentiment Analysis Agent is a specialized AI agent designed to analyze Agency Mortgage-Backed Securities (MBS) market sentiment from PDF documents. It provides structured, actionable assessments across six key market dimensions.

## Features

### Comprehensive MBS Analysis Framework

The agent evaluates MBS market conditions across six critical dimensions:

1. **SPREAD DYNAMICS** — OAS, nominal spreads vs. Treasuries/swaps, convexity
2. **PREPAYMENT RISK** — CPR trends, refinancing activity, burnout, curtailment
3. **SUPPLY & DEMAND** — Fed MBS holdings/QT, bank demand, overseas flows, origination volume
4. **RATE ENVIRONMENT** — Yield curve shape, rate volatility (MOVE index), Fed policy trajectory
5. **CREDIT FUNDAMENTALS** — HPA, LTV distribution, delinquency trends, GSE credit risk transfer
6. **TECHNICALS** — Duration, convexity hedging pressure, TBA vs. specified pool dynamics

### Multi-Horizon Outlook

Provides sentiment assessments across three time horizons:
- **Near-term (0-3 months)**
- **Medium-term (3-12 months)**
- **Structural view**

### Structured Output

Each analysis includes:
- Executive summary with overall sentiment (BULLISH/NEUTRAL/BEARISH)
- Dimensional analysis with specific metrics and trends
- Data gaps and limitations
- Actionable recommendations for portfolio managers

## Architecture

### Agent Components

```
fnma_mbs_sentiment_analysis/
├── Core/
│   ├── fnma_mbs_agent/
│   │   ├── __init__.py
│   │   └── FNMAMBSAgent.py          # Main agent logic
│   ├── chat_agent/
│   │   └── tools/
│   │       └── fnma_mbs_sentiment_tool.py  # PDF analysis tool
│   └── base_agent.py                # Agent registration
```

### Tool: `fnma_mbs_sentiment_analysis`

The core tool that processes PDF documents:

**Parameters:**
- `pdf_path` (required): Absolute path to the PDF file
- `additional_context` (optional): Specific focus areas or questions

**Returns:**
- Structured sentiment analysis with BULLISH/NEUTRAL/BEARISH assessments

## Usage

### Basic Usage

```python
import asyncio
from uuid import uuid4
from dotenv import load_dotenv
from langchain_core.runnables import RunnableConfig

load_dotenv()

from src.fnma_sentiment_analysis.Core import get_agent

# Get the agent
agent = get_agent("fnma_mbs_sentiment_analysis")

async def analyze_mbs_report():
    inputs = {
        "messages": [
            ("user", "Please analyze this MBS report: /path/to/report.pdf")
        ]
    }

    result = await agent.ainvoke(
        inputs,
        config=RunnableConfig(configurable={"thread_id": uuid4()}),
    )

    result["messages"][-1].pretty_print()

asyncio.run(analyze_mbs_report())
```

### Analysis with Specific Focus

```python
async def focused_analysis():
    inputs = {
        "messages": [
            ("user", "Analyze /docs/fed_report.pdf focusing on prepayment risk and supply/demand")
        ]
    }

    result = await agent.ainvoke(
        inputs,
        config=RunnableConfig(configurable={"thread_id": uuid4()}),
    )

    result["messages"][-1].pretty_print()

asyncio.run(focused_analysis())
```

### Multi-Turn Conversation

```python
async def conversation():
    thread_id = uuid4()

    # Ask general question
    result1 = await agent.ainvoke(
        {"messages": [("user", "What should I know about MBS markets?")]},
        config=RunnableConfig(configurable={"thread_id": thread_id}),
    )

    # Provide PDF for analysis
    result2 = await agent.ainvoke(
        {"messages": [("user", "Analyze this report: /path/to/report.pdf")]},
        config=RunnableConfig(configurable={"thread_id": thread_id}),
    )

    # Ask follow-up question
    result3 = await agent.ainvoke(
        {"messages": [("user", "What's the near-term outlook?")]},
        config=RunnableConfig(configurable={"thread_id": thread_id}),
    )

asyncio.run(conversation())
```

## API Integration

### Via REST API

The agent is accessible through the FastAPI endpoint:

```bash
POST /invoke
Content-Type: application/json

{
  "agent_id": "fnma_mbs_sentiment_analysis",
  "message": "Analyze this report: /path/to/report.pdf",
  "thread_id": "optional-thread-id"
}
```

### Via Streamlit UI

The agent can be accessed through the web interface by selecting "fnma_mbs_sentiment_analysis" from the agent dropdown.

## Configuration

### Environment Variables

Required environment variables (in `.env` file):

```env
OPENAI_API_KEY=your_openai_api_key_here
```

### Dependencies

The agent requires the following Python packages:
- `pypdf>=6.7.0` - PDF text extraction
- `langchain-openai` - LLM integration
- `langchain-core` - Core LangChain functionality
- `langgraph` - Agent workflow orchestration

Install dependencies:
```bash
pip install -r requirements.txt
```

## Testing

### Run Tests

```bash
# From project root
python test/fnma_mbs_agent_test.py
```

### Test with Sample PDF

1. Obtain a sample MBS research report (PDF format)
2. Update the PDF path in the test file
3. Run the test:

```python
python test/fnma_mbs_agent_test.py
```

## Output Format

### Example Analysis Structure

```markdown
## EXECUTIVE SUMMARY
The FNMA MBS market shows NEUTRAL sentiment with defensive positioning...

## DIMENSIONAL ANALYSIS

### 1. SPREAD DYNAMICS
- Current levels: OAS at 125 bps (as of 2024-Q4)
- Trend: Widening 15 bps over past month
- Sentiment: NEUTRAL
- Key factors:
  - Fed QT continuing to pressure spreads
  - Bank demand remains subdued

### 2. PREPAYMENT RISK
- Current metrics: CPR at 5.8% (January 2024)
- Trend: Declining from 6.2% prior month
- Sentiment: BULLISH (lower prepay risk)
- Key factors:
  - Mortgage rates above 7% limiting refinancing
  - Burnout effect evident in seasoned pools

[... continues for all 6 dimensions ...]

## OVERALL MARKET OUTLOOK

### Near-term (0-3M): NEUTRAL
Current spread levels offer fair value, but volatility expected...

### Medium-term (3-12M): NEUTRAL-TO-BULLISH
If Fed cuts materialize as expected, demand should improve...

### Structural View: NEUTRAL
MBS fundamentals remain solid but technicals uncertain...

## DATA GAPS & LIMITATIONS
- Bank demand data not available in source document
- No specific guidance on Fed MBS runoff pace for Q2

## ACTIONABLE RECOMMENDATIONS
1. Focus on specified pools with low prepayment risk
2. Consider defensive duration positioning given rate uncertainty
3. Monitor Fed communications on QT pace adjustments
```

## Best Practices

### 1. PDF Quality
- Ensure PDFs are text-based (not scanned images)
- Use recent market reports (within 1-2 quarters)
- Include comprehensive MBS market data

### 2. Context Specification
- Provide specific focus areas when needed
- Reference particular time horizons of interest
- Ask about specific dimensions for targeted analysis

### 3. Follow-up Questions
- Use the same thread_id to maintain conversation context
- Ask clarifying questions about specific metrics
- Request deeper analysis on particular dimensions

### 4. Error Handling
- Verify PDF paths are absolute and exist
- Check that OPENAI_API_KEY is configured
- Ensure PDF files are not encrypted or password-protected

## Troubleshooting

### Common Issues

**Issue: "Error: PDF file not found"**
- Solution: Verify the absolute path to the PDF file
- Example: Use `/Users/username/docs/report.pdf` not `~/docs/report.pdf`

**Issue: "Error: OPENAI_API_KEY not found"**
- Solution: Add OPENAI_API_KEY to `.env` file in project root

**Issue: "No text could be extracted from PDF"**
- Solution: PDF may be image-based. Use OCR or find text-based version

**Issue: Analysis seems generic**
- Solution: Provide more specific context or focus areas
- Example: "Focus on supply/demand and near-term outlook"

## Integration Examples

### With Flask/FastAPI Backend

```python
from fastapi import FastAPI, UploadFile
from src.fnma_sentiment_analysis.Core import get_agent
import tempfile

app = FastAPI()
agent = get_agent("fnma_mbs_sentiment_analysis")

@app.post("/analyze-mbs")
async def analyze_mbs_pdf(file: UploadFile):
    # Save uploaded PDF temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    # Analyze
    result = await agent.ainvoke(
        {"messages": [("user", f"Analyze: {tmp_path}")]},
        config=RunnableConfig(configurable={"thread_id": uuid4()}),
    )

    return {"analysis": result["messages"][-1].content}
```

### With Batch Processing

```python
import asyncio
from pathlib import Path

async def batch_analyze_pdfs(pdf_directory: str):
    """Analyze multiple PDF reports in a directory."""
    agent = get_agent("fnma_mbs_sentiment_analysis")
    pdf_files = Path(pdf_directory).glob("*.pdf")

    results = []
    for pdf_path in pdf_files:
        result = await agent.ainvoke(
            {"messages": [("user", f"Analyze: {str(pdf_path)}")]},
            config=RunnableConfig(configurable={"thread_id": uuid4()}),
        )
        results.append({
            "file": pdf_path.name,
            "analysis": result["messages"][-1].content
        })

    return results
```

## Technical Details

### Model Configuration

- **LLM**: GPT-4o (OpenAI)
- **Temperature**: 0.3 (for consistent, focused analysis)
- **Streaming**: Supported
- **Tool Binding**: Automatic tool selection

### Memory & State

- Uses LangGraph's `MemorySaver` for conversation history
- Thread-based conversation management
- Stateful multi-turn interactions

### Performance

- Average analysis time: 30-90 seconds (depends on PDF length)
- Supports PDFs up to ~50 pages efficiently
- Concurrent request handling via async/await

## Future Enhancements

Potential improvements for future versions:

1. **Multi-document comparison** - Compare sentiment across multiple reports
2. **Historical tracking** - Track sentiment changes over time
3. **Alert system** - Flag significant sentiment shifts
4. **Custom frameworks** - Allow users to define custom analysis dimensions
5. **Excel/CSV export** - Export structured analysis data
6. **Chart generation** - Visual representation of sentiment trends

## Support & Contributing

For issues or questions:
- Review test examples in `test/fnma_mbs_agent_test.py`
- Check troubleshooting section above
- Examine tool implementation in `Core/chat_agent/tools/fnma_mbs_sentiment_tool.py`

## License

This agent is part of the FNMA Sentiment Analysis API project.
