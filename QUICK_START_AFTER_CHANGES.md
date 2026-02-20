# Quick Start Guide - FNMA MBS Sentiment Analysis

## After Implementation Changes

This guide helps you get started with the updated FNMA MBS Sentiment Analysis application.

---

## What Changed?

The application has been updated to focus exclusively on FNMA MBS sentiment analysis:

- **Default Agent:** FNMA MBS Sentiment Analysis (was: generic chat agent)
- **UI Branding:** "FNMA MBS Sentiment Analysis" (was: "Fanniemae CodeCraft Studio")
- **Terminology:** "Chat Sessions" (was: "Projects")
- **Focus:** Market sentiment analysis for FNMA MBS documents

---

## Starting the Application

### 1. Start the Backend Server

```bash
cd /Users/dineshkumar/Documents/auto-code-agent/sentiment-analysis-api
python -m src.fnma_sentiment_analysis.fnma_code_app
```

The server will start on the configured HOST and PORT (default: http://0.0.0.0:8080)

### 2. Start the Frontend UI

```bash
cd /Users/dineshkumar/Documents/auto-code-agent/sentiment-analysis-api
streamlit run src/fnma_sentiment_analysis/fnma_code_ui.py
```

The UI will open in your browser (default: http://localhost:8501)

---

## Using the Application

### Creating a New Chat Session

1. Click **"➕ Create New Chat"** in the sidebar
2. Fill in the chat details:
   - **Chat Name:** e.g., "Q1 2024 MBS Analysis"
   - **Chat Description:** Brief description of your analysis session
   - **Reference URL:** (Optional) Any reference links
3. Upload documentation files (Markdown format):
   - **Market Context Document:** Market analysis and business context
   - **Analysis Notes:** Technical analysis notes and observations
   - **Research Document:** Research documents and background materials
4. Click **"Create Chat"**

### Loading an Existing Chat Session

1. In the sidebar under **"💬 Chat Sessions"**, click on any chat name
2. The chat will load with all previous conversation history
3. Continue your analysis from where you left off

### Editing a Chat Session

1. Click the **"✏️"** button next to any chat session name
2. Update the details or upload new documents
3. Click **"💾 Save Changes"**

### Analyzing Documents

Once in a chat session, you can:

1. **Upload PDF Documents:** Ask to analyze FNMA MBS PDF documents
2. **Get Sentiment Scores:** Request sentiment analysis with confidence scores
3. **Extract Insights:** Ask for key market insights and trends
4. **Compare Documents:** Analyze sentiment across multiple documents
5. **Assess Risk:** Request risk and opportunity identification

### Example Queries

- "Analyze the sentiment in this FNMA MBS document"
- "What are the key market trends indicated in the document?"
- "Provide a sentiment score for this analysis"
- "Compare sentiment across these three documents"
- "Identify potential risks in the MBS market based on this document"

---

## New UI Features

### Welcome Message

You'll see a new welcome message highlighting:
- 📄 Document Analysis
- 📊 Sentiment Scoring
- 💡 Market Insights
- 📈 Historical Analysis
- 🎯 Risk Assessment

### Chat-Focused Interface

- All "Project" terminology has been changed to "Chat"
- Form fields are tailored for sentiment analysis use cases
- Documentation fields are relevant to financial analysis

### Updated Branding

- Title: "FNMA MBS Sentiment Analysis"
- Icon: 📊 (was: 🚀)
- Loading messages reflect sentiment analysis operations

---

## API Endpoints

The backend exposes these key endpoints:

- `GET /health` - Health check
- `GET /info` - Service metadata and available agents
- `POST /invoke` - Invoke the agent (non-streaming)
- `POST /stream` - Invoke the agent (streaming)
- `POST /history` - Get conversation history
- `POST /feedback` - Submit feedback
- `GET /projects/` - List all chat sessions
- `POST /projects/` - Create new chat session
- `GET /projects/{id}` - Get chat session details
- `PUT /projects/{id}` - Update chat session
- `DELETE /projects/{id}` - Delete chat session
- `PATCH /projects/{id}/session` - Update session ID

---

## Configuration

### Environment Variables

Check your `.env` file for configuration:

```bash
HOST=0.0.0.0
PORT=8080
AGENT_URL=http://0.0.0.0:8080
# Add other required environment variables
```

### Default Agent

The default agent is now set to `"fnma_sentiment_analysis"` which uses the FNMA MBS sentiment analysis agent.

---

## Troubleshooting

### Server Won't Start

- Check that all dependencies are installed: `pip install -r requirements.txt`
- Verify environment variables in `.env` file
- Check that the port is not already in use

### UI Shows Connection Error

- Verify the backend server is running
- Check the `AGENT_URL` in your environment
- Ensure firewall settings allow connections

### Chat Agent Not Found Error

- The old chat agent has been removed - this is expected
- All requests now route to the FNMA MBS sentiment agent

### Can't Create Chat Sessions

- Verify database initialization completed successfully
- Check backend logs for errors
- Ensure write permissions for database files

---

## Documentation Files

- **CHANGES_SUMMARY.md** - Detailed list of all changes made
- **IMPLEMENTATION_COMPLETE.txt** - Quick summary of implementation status
- **This file (QUICK_START_AFTER_CHANGES.md)** - Guide to using the updated application

---

## Support

For issues or questions:
1. Check the documentation files listed above
2. Review backend logs for error messages
3. Verify all environment variables are set correctly
4. Ensure database initialization completed successfully

---

## What's Next?

Now that the application is configured for sentiment analysis:

1. Create your first chat session
2. Upload FNMA MBS documents for analysis
3. Explore sentiment scoring and market insights
4. Use the chat history to track your analysis work
5. Compare sentiment across multiple documents and time periods

---

**Happy Analyzing! 📊**
