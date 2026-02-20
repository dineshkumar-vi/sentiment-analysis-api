import asyncio
import os
import urllib.parse
from collections.abc import AsyncGenerator
import requests

import streamlit as st
from dotenv import load_dotenv
from streamlit.runtime.scriptrunner import get_script_run_ctx

from Frontend.AgentInvoker import AgentInvoker, AgentInvokerClientError
from Data import ChatHistory, ChatMessage
from Frontend.Feedback import Feedback

APP_TITLE = "FNMA MBS Sentiment Analysis"
APP_ICON = "📊"

load_dotenv()

# Tool name mappings for user-friendly display
TOOL_DISPLAY_NAMES = {
    "claude_code_assistant": "🚀 AI Code Generator",
    "batch_test_generator": "🧪 Batch Test Generator",
    "github_checkout": "📦 Repository Checkout",
    "create_pull_request": "🔀 Pull Request Creator",
    "unit_test_generator": "📝 Test Writer",
    "test_tool": "🔍 Test Tool",
    "pr_review_checker": "🔍 PR Review & Auto-Fix",
    "pr_status_checker": "📊 PR Status Checker",
}

# Loading messages for different tools
TOOL_LOADING_MESSAGES = {
    "claude_code_assistant": "✨ AI is crafting your code...",
    "batch_test_generator": "🔬 Generating comprehensive test suites...",
    "github_checkout": "⬇️ Cloning repository...",
    "create_pull_request": "📤 Creating pull request...",
    "unit_test_generator": "✍️ Writing test cases...",
    "test_tool": "🔍 Running tests...",
    "pr_review_checker": "🔍 Checking PR reviews and fixing issues...",
    "pr_status_checker": "📊 Checking PR status...",
}

def get_tool_display_name(tool_name: str) -> str:
    """Get user-friendly display name for a tool."""
    return TOOL_DISPLAY_NAMES.get(tool_name, f"🔧 {tool_name.replace('_', ' ').title()}")

def get_tool_loading_message(tool_name: str) -> str:
    """Get loading message for a tool."""
    return TOOL_LOADING_MESSAGES.get(tool_name, f"Processing {tool_name}...")

def build_project_context_message(project: dict) -> str:
    """Build a context message with project information to send to the agent."""
    context_parts = [
        f"📋 **Project Context Loaded: {project['name']}**\n",
    ]

    if project.get('description'):
        context_parts.append(f"**Description:** {project['description']}\n")

    if project.get('github_url'):
        context_parts.append(f"**GitHub Repository:** {project['github_url']}\n")

    if project.get('business_context'):
        context_parts.append(f"\n**Business Context:**\n{project['business_context']}\n")

    if project.get('technical_document'):
        context_parts.append(f"\n**Technical Document:**\n{project['technical_document']}\n")

    if project.get('architecture_document'):
        context_parts.append(f"\n**Architecture Document:**\n{project['architecture_document']}\n")

    context_parts.append("\n---\nI'm ready to help you with this project. What would you like to work on?")

    return "\n".join(context_parts)

# Historically identify how they are pricing  X -> 300 attributes Y - interest rate

async def main() -> None:
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon=APP_ICON,
        menu_items={},
    )

    # Hide the streamlit upper-right chrome and add custom styling
    st.html(
        """
        <style>
        [Data-testid="stStatusWidget"] {
                visibility: hidden;
                height: 0%;
                position: fixed;
            }

        /* Custom styling for tool status containers */
        [data-testid="stStatus"] {
            background: linear-gradient(90deg, #f8f9fa 0%, #e9ecef 100%);
            border-left: 4px solid #0066cc;
            border-radius: 8px;
            padding: 12px;
            margin: 8px 0;
        }

        /* Spinner animation enhancement */
        .stSpinner > div {
            border-top-color: #0066cc !important;
        }

        /* Chat message styling */
        [data-testid="stChatMessage"] {
            padding: 16px;
            border-radius: 12px;
            margin-bottom: 12px;
        }

        /* Selected/Active project button styling */
        section[data-testid="stSidebar"] button[kind="primary"] {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
            border: none !important;
            color: white !important;
            font-weight: 600 !important;
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4) !important;
            transition: all 0.3s ease !important;
        }

        section[data-testid="stSidebar"] button[kind="primary"]:hover {
            background: linear-gradient(135deg, #764ba2 0%, #667eea 100%) !important;
            box-shadow: 0 6px 16px rgba(102, 126, 234, 0.6) !important;
            transform: translateY(-2px) !important;
        }

        /* Inactive project button styling */
        section[data-testid="stSidebar"] button[kind="secondary"] {
            background: #f8f9fa !important;
            border: 2px solid #e9ecef !important;
            color: #495057 !important;
            transition: all 0.3s ease !important;
        }

        section[data-testid="stSidebar"] button[kind="secondary"]:hover {
            background: #e9ecef !important;
            border-color: #667eea !important;
            color: #667eea !important;
            transform: translateY(-1px) !important;
        }

        /* Edit button styling */
        section[data-testid="stSidebar"] button:not([kind]) {
            background: transparent !important;
            transition: all 0.2s ease !important;
        }

        section[data-testid="stSidebar"] button:not([kind]):hover {
            background: #f8f9fa !important;
            transform: scale(1.1) !important;
        }
        </style>
        """,
    )
    if st.get_option("client.toolbarMode") != "minimal":
        st.set_option("client.toolbarMode", "minimal")
        await asyncio.sleep(0.1)
        st.rerun()

    if "agent_client" not in st.session_state:
        load_dotenv()
        agent_url = os.getenv("AGENT_URL")
        if not agent_url:
            host = os.getenv("HOST", "0.0.0.0")
            port = os.getenv("PORT", 8080)
            agent_url = f"http://{host}:{port}"
        try:
            with st.spinner("Connecting to fnma_sentiment_analysis agent Controller..."):
                st.session_state.agent_client = AgentInvoker(base_url=agent_url)
        except AgentInvokerClientError as e:
            st.error(f"Error connecting to fnma_sentiment_analysis agent Controller at {agent_url}: {e}")
            st.markdown("The Controller might be booting up. Try again in a few seconds.")
            st.stop()
    agent_client: AgentInvoker = st.session_state.agent_client

    if "thread_id" not in st.session_state:
        thread_id = st.query_params.get("thread_id")
        if not thread_id:
            thread_id = get_script_run_ctx().session_id
            messages = []
        else:
            try:
                messages: ChatHistory = agent_client.get_history(thread_id=thread_id).messages
            except AgentInvokerClientError:
                st.error("No message history found for this Thread ID.")
                messages = []
        st.session_state.messages = messages
        st.session_state.thread_id = thread_id

    # Config options
    with st.sidebar:
        st.header(f"{APP_ICON} {APP_TITLE}")

        agent_client.agent = 'fnma_sentiment_analysis'
        use_streaming = True #st.toggle("Stream results", value=)

        @st.dialog("Resume chat")
        def share_chat_dialog() -> None:
            session = st.runtime.get_instance()._session_mgr.list_active_sessions()[0]
            st_base_url = urllib.parse.urlunparse(
                [session.client.request.protocol, session.client.request.host, "", "", "", ""]
            )
            # if it's not localhost, switch to https by default
            if not st_base_url.startswith("https") and "localhost" not in st_base_url:
                st_base_url = st_base_url.replace("http", "https")
            chat_url = f"{st_base_url}?thread_id={st.session_state.thread_id}"
            st.markdown(f"**Chat URL:**\n```text\n{chat_url}\n```")
            st.info("Copy the above URL to share or revisit this chat")

        @st.dialog("View / Edit Chat", width="large")
        def view_edit_project_dialog(project_id: int) -> None:
            """Dialog for viewing and editing chat details."""
            # Fetch chat details
            try:
                response = requests.get(f"{agent_client.base_url}/projects/{project_id}", timeout=10)
                if response.status_code != 200:
                    st.error("Failed to load chat details")
                    return

                project = response.json()
            except Exception as e:
                st.error(f"Error loading chat: {str(e)}")
                return

            st.markdown("### Chat Details")

            # Editable fields
            project_name = st.text_input(
                "Chat Name *",
                value=project['name'],
                placeholder="e.g., Q1 2024 MBS Analysis",
                help="Enter a unique name for your chat session"
            )

            project_description = st.text_area(
                "Chat Description",
                value=project.get('description', ''),
                placeholder="Brief description of this analysis session...",
                help="Describe what this chat session is about",
                height=100
            )

            github_url = st.text_input(
                "Reference URL (Optional)",
                value=project.get('github_url', ''),
                placeholder="https://...",
                help="Enter a reference URL for this analysis session"
            )

            st.markdown("### Documentation Files (Markdown Format)")
            st.info("📝 View existing documents or upload new ones to update")

            # Show existing documents with option to update
            business_context_current = project.get('business_context', '')
            technical_doc_current = project.get('technical_document', '')
            architecture_doc_current = project.get('architecture_document', '')

            # Market Context Document
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown("**Market Context Document**")
            with col2:
                if business_context_current:
                    st.success(f"✓ {len(business_context_current)} chars")
                else:
                    st.warning("Empty")

            if business_context_current:
                with st.expander("📄 View Current Market Context"):
                    st.markdown(business_context_current)

            business_context_file = st.file_uploader(
                "Upload new Market Context (optional)",
                type=['md'],
                help="Upload to replace existing market context",
                key=f"business_{project_id}"
            )

            # Analysis Notes
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown("**Analysis Notes**")
            with col2:
                if technical_doc_current:
                    st.success(f"✓ {len(technical_doc_current)} chars")
                else:
                    st.warning("Empty")

            if technical_doc_current:
                with st.expander("📄 View Current Analysis Notes"):
                    st.markdown(technical_doc_current)

            technical_doc_file = st.file_uploader(
                "Upload new Analysis Notes (optional)",
                type=['md'],
                help="Upload to replace existing analysis notes",
                key=f"technical_{project_id}"
            )

            # Research Document
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown("**Research Document**")
            with col2:
                if architecture_doc_current:
                    st.success(f"✓ {len(architecture_doc_current)} chars")
                else:
                    st.warning("Empty")

            if architecture_doc_current:
                with st.expander("📄 View Current Research Document"):
                    st.markdown(architecture_doc_current)

            architecture_doc_file = st.file_uploader(
                "Upload new Research Document (optional)",
                type=['md'],
                help="Upload to replace existing research document",
                key=f"architecture_{project_id}"
            )

            # Action buttons
            st.markdown("---")
            col1, col2, col3, col4 = st.columns([1, 1, 1, 2])

            with col1:
                if st.button("💾 Save Changes", type="primary", use_container_width=True):
                    # Validation
                    if not project_name or project_name.strip() == "":
                        st.error("❌ Chat name is required!")
                        return

                    # Read new file contents if uploaded
                    business_context = business_context_current
                    if business_context_file is not None:
                        business_context = business_context_file.read().decode('utf-8')

                    technical_document = technical_doc_current
                    if technical_doc_file is not None:
                        technical_document = technical_doc_file.read().decode('utf-8')

                    architecture_document = architecture_doc_current
                    if architecture_doc_file is not None:
                        architecture_document = architecture_doc_file.read().decode('utf-8')

                    # Prepare update data
                    update_data = {
                        "name": project_name.strip(),
                        "description": project_description.strip() if project_description else None,
                        "github_url": github_url.strip() if github_url else None,
                        "business_context": business_context,
                        "technical_document": technical_document,
                        "architecture_document": architecture_document
                    }

                    # Call API to update project
                    try:
                        with st.spinner("Updating project..."):
                            response = requests.put(
                                f"{agent_client.base_url}/projects/{project_id}",
                                json=update_data,
                                timeout=30
                            )

                        if response.status_code == 200:
                            st.success(f"✅ Chat '{project_name}' updated successfully!")
                            st.balloons()
                            # Update current project in session if it's the active one
                            if st.session_state.get('active_project_id') == project_id:
                                st.session_state.current_project = response.json()
                            st.rerun()
                        elif response.status_code == 400:
                            st.error(f"❌ {response.json().get('detail', 'Update failed')}")
                        else:
                            st.error(f"❌ Error updating chat: {response.status_code}")

                    except requests.exceptions.ConnectionError:
                        st.error("❌ Cannot connect to the agent server. Make sure it's running.")
                    except requests.exceptions.Timeout:
                        st.error("❌ Request timed out. Please try again.")
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")

            with col2:
                if st.button("❌ Cancel", use_container_width=True):
                    st.rerun()

            with col3:
                if st.button("🗑️ Delete", use_container_width=True):
                    st.session_state.confirm_delete_project = project_id
                    st.rerun()

            # Confirmation for delete
            if st.session_state.get('confirm_delete_project') == project_id:
                st.warning(f"⚠️ Are you sure you want to delete chat '{project_name}'? This action cannot be undone!")
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("✅ Yes, Delete", type="primary", use_container_width=True):
                        try:
                            with st.spinner("Deleting chat..."):
                                response = requests.delete(
                                    f"{agent_client.base_url}/projects/{project_id}",
                                    timeout=10
                                )

                            if response.status_code == 204:
                                st.success(f"✅ Chat '{project_name}' deleted successfully!")
                                # Clear session state if deleted project was active
                                if st.session_state.get('active_project_id') == project_id:
                                    st.session_state.active_project_id = None
                                    st.session_state.current_project = None
                                    st.session_state.thread_id = None
                                    st.session_state.messages = []
                                st.session_state.confirm_delete_project = None
                                st.rerun()
                            else:
                                st.error(f"❌ Error deleting chat: {response.status_code}")

                        except requests.exceptions.ConnectionError:
                            st.error("❌ Cannot connect to the agent server.")
                        except Exception as e:
                            st.error(f"❌ Error: {str(e)}")

                with col2:
                    if st.button("❌ Cancel Delete", use_container_width=True):
                        st.session_state.confirm_delete_project = None
                        st.rerun()

        @st.dialog("Create New Chat", width="large")
        def create_project_dialog() -> None:
            """Dialog for creating a new chat session with documentation uploads."""
            st.markdown("### Chat Information")

            # Chat name and description
            project_name = st.text_input(
                "Chat Name *",
                placeholder="e.g., Q1 2024 MBS Analysis",
                help="Enter a unique name for your chat session"
            )

            project_description = st.text_area(
                "Chat Description",
                placeholder="Brief description of this analysis session...",
                help="Describe what this chat session is about",
                height=100
            )

            github_url = st.text_input(
                "Reference URL (Optional)",
                placeholder="https://...",
                help="Enter a reference URL for this analysis session"
            )

            st.markdown("### Documentation Files (Markdown Format)")
            st.info("📝 Upload your MBS analysis documentation files in Markdown (.md) format")

            # File uploaders for documentation
            business_context_file = st.file_uploader(
                "Market Context Document",
                type=['md'],
                help="Upload market analysis and business context"
            )

            technical_doc_file = st.file_uploader(
                "Analysis Notes",
                type=['md'],
                help="Upload technical analysis notes and observations"
            )

            architecture_doc_file = st.file_uploader(
                "Research Document",
                type=['md'],
                help="Upload research documents and background materials"
            )

            # Create button
            col1, col2 = st.columns([1, 4])
            with col1:
                if st.button("Create Chat", type="primary", use_container_width=True):
                    # Validation
                    if not project_name or project_name.strip() == "":
                        st.error("❌ Chat name is required!")
                        return

                    # Read file contents
                    business_context = None
                    if business_context_file is not None:
                        business_context = business_context_file.read().decode('utf-8')

                    technical_document = None
                    if technical_doc_file is not None:
                        technical_document = technical_doc_file.read().decode('utf-8')

                    architecture_document = None
                    if architecture_doc_file is not None:
                        architecture_document = architecture_doc_file.read().decode('utf-8')

                    # Prepare project data
                    project_data = {
                        "name": project_name.strip(),
                        "description": project_description.strip() if project_description else None,
                        "github_url": github_url.strip() if github_url else None,
                        "business_context": business_context,
                        "technical_document": technical_document,
                        "architecture_document": architecture_document
                    }

                    # Call API to create project
                    try:
                        with st.spinner("Creating project..."):
                            response = requests.post(
                                f"{agent_client.base_url}/projects/",
                                json=project_data,
                                timeout=30
                            )

                        if response.status_code == 201:
                            st.success(f"✅ Chat '{project_name}' created successfully!")
                            st.balloons()
                            st.session_state.show_create_project = False
                            st.rerun()
                        elif response.status_code == 400:
                            st.error(f"❌ {response.json().get('detail', 'Chat already exists')}")
                        else:
                            st.error(f"❌ Error creating chat: {response.status_code}")

                    except requests.exceptions.ConnectionError:
                        st.error("❌ Cannot connect to the agent server. Make sure it's running.")
                    except requests.exceptions.Timeout:
                        st.error("❌ Request timed out. Please try again.")
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")

            with col2:
                if st.button("Cancel", use_container_width=True):
                    st.session_state.show_create_project = False
                    st.rerun()

        # Fetch and display projects
        st.markdown("---")
        st.markdown("### 💬 Chat Sessions")

        # Fetch all projects
        try:
            response = requests.get(f"{agent_client.base_url}/projects/", timeout=10)
            if response.status_code == 200:
                projects_data = response.json()
                projects = projects_data.get('projects', [])

                if projects:
                    # Initialize active project in session state
                    if 'active_project_id' not in st.session_state:
                        st.session_state.active_project_id = None

                    # Display each project as a button with edit option
                    for project in projects:
                        project_id = project['id']
                        project_name = project['name']
                        project_session = project.get('session_id')

                        # Determine if this is the active project
                        is_active = (st.session_state.get('active_project_id') == project_id)

                        # Create button with styling based on active state
                        button_type = "primary" if is_active else "secondary"

                        # Create two columns: one for project button, one for edit button
                        col1, col2 = st.columns([5, 1])

                        with col1:
                            project_clicked = st.button(
                                f"{project_name}",
                                key=f"project_{project_id}",
                                use_container_width=True,
                                type=button_type
                            )

                        with col2:
                            edit_clicked = st.button(
                                "✏️",
                                key=f"edit_{project_id}",
                                use_container_width=True,
                                help="View/Edit chat details"
                            )

                        if edit_clicked:
                            view_edit_project_dialog(project_id)

                        if project_clicked:
                            # Handle project click
                            from uuid import uuid4

                            # Fetch full project details
                            try:
                                project_detail_response = requests.get(
                                    f"{agent_client.base_url}/projects/{project_id}",
                                    timeout=10
                                )
                                if project_detail_response.status_code == 200:
                                    project_data = project_detail_response.json()
                                    st.session_state.current_project = project_data
                                else:
                                    st.error("Failed to load chat details")
                                    continue
                            except Exception as e:
                                st.error(f"Error loading chat: {str(e)}")
                                continue

                            # If project doesn't have a session, create one
                            if not project_session:
                                new_session_id = str(uuid4())

                                # Update project with new session ID
                                try:
                                    update_response = requests.patch(
                                        f"{agent_client.base_url}/projects/{project_id}/session?session_id={new_session_id}",
                                        timeout=10
                                    )

                                    if update_response.status_code == 200:
                                        st.session_state.thread_id = new_session_id
                                        st.session_state.active_project_id = project_id
                                        st.session_state.messages = []
                                        st.session_state.send_project_context = True  # Flag to send context
                                        st.success(f"✓ Loaded chat: {project_name}")
                                        st.rerun()
                                    else:
                                        st.error(f"Failed to create session for chat")
                                except Exception as e:
                                    st.error(f"Error creating chat session: {str(e)}")
                            else:
                                # Use existing session
                                st.session_state.thread_id = project_session
                                st.session_state.active_project_id = project_id

                                # Fetch message history for this session
                                try:
                                    history = agent_client.get_history(thread_id=project_session).messages
                                    st.session_state.messages = history
                                    # Only send context if this is a new/empty session
                                    st.session_state.send_project_context = (len(history) == 0)
                                except:
                                    st.session_state.messages = []
                                    st.session_state.send_project_context = True

                                st.success(f"✓ Loaded chat: {project_name}")
                                st.rerun()

                else:
                    st.info("No chat sessions yet. Create your first chat!")

        except requests.exceptions.ConnectionError:
            st.warning("⚠️ Cannot connect to server. Chat sessions unavailable.")
        except Exception as e:
            st.warning(f"⚠️ Error loading chat sessions: {str(e)}")

        # Add Create Chat button
        st.markdown("---")
        if st.button("➕ Create New Chat", use_container_width=True, type="primary"):
            create_project_dialog()


    # Draw existing messages
    messages: list[ChatMessage] = st.session_state.messages
    #model_service: ModelService = ModelService(st, agent_client, model)
    feedback: Feedback = Feedback(st)

    if len(messages) == 0:
        WELCOME = """Hello! Welcome to **FNMA MBS Sentiment Analysis** - Your AI-Powered Market Intelligence Platform 📊\n

I can help you with:\n

**📄 Analyze Documents** - Upload and analyze FNMA MBS PDF documents for market sentiment\n
**📊 Sentiment Scoring** - Get detailed sentiment analysis with confidence scores\n
**💡 Market Insights** - Extract key insights and market trends from documents\n
**📈 Historical Analysis** - Compare sentiment across multiple documents and time periods\n
**🎯 Risk Assessment** - Identify potential risks and opportunities in the MBS market\n

**Create a new chat from the sidebar** to get started, or ask me anything about FNMA MBS market sentiment!"""

        with st.chat_message("ai"):
            st.markdown(WELCOME)

    # draw_messages() expects an async iterator over messages
    async def amessage_iter() -> AsyncGenerator[ChatMessage, None]:
        for m in messages:
            yield m

    await draw_messages(amessage_iter())

    # Send project context if flag is set (when project is first loaded)
    if st.session_state.get('send_project_context', False) and st.session_state.get('current_project'):
        st.session_state.send_project_context = False  # Clear flag
        project_context = build_project_context_message(st.session_state.current_project)

        # Display the context message
        with st.chat_message("ai"):
            st.markdown(project_context)

        # Store the context to prepend to next user message
        st.session_state.pending_project_context = project_context

    # Generate new message if the user provided new input
    if user_input := st.chat_input():
        # Prepend project context to first message if available
        if st.session_state.get('pending_project_context'):
            full_message = f"{st.session_state.pending_project_context}\n\n---\n\nUser Request: {user_input}"
            st.session_state.pending_project_context = None  # Clear after using
        else:
            full_message = user_input

        messages.append(ChatMessage(type="human", content=user_input))
        st.chat_message("human").write(user_input)
        try:
            with st.spinner("🚀 FNMA MBS Sentiment Analysis is analyzing..."):
                stream = agent_client.astream(
                    message=full_message,  # Send with context if available
                    model='gpt-4o',
                    thread_id=st.session_state.thread_id,
                )
                await draw_messages(stream, is_new=True)

            st.rerun()  # Clear stale containers
        except AgentInvokerClientError as e:
            st.error(f"Error generating response: {e}")
            st.stop()



async def draw_messages(
    messages_agen: AsyncGenerator[ChatMessage | str, None],
    is_new: bool = False,
) -> None:

    # Keep track of the last message container
    last_message_type = None
    st.session_state.last_message = None

    # Placeholder for intermediate streaming tokens
    streaming_content = ""
    streaming_placeholder = None

    # Iterate over the messages and draw them
    while msg := await anext(messages_agen, None):
        # str message represents an intermediate token being streamed
        if isinstance(msg, str):
            # If placeholder is empty, this is the first token of a new message
            # being streamed. We need to do setup.
            if not streaming_placeholder:
                if last_message_type != "ai":
                    last_message_type = "ai"
                    st.session_state.last_message = st.chat_message("ai")
                with st.session_state.last_message:
                    streaming_placeholder = st.empty()

            streaming_content += msg
            streaming_placeholder.write(streaming_content)
            continue
        if not isinstance(msg, ChatMessage):
            st.error(f"Unexpected message type: {type(msg)}")
            st.write(msg)
            st.stop()
        print(msg.type)
        match msg.type:
            # A message from the user, the easiest case
            case "human":
                last_message_type = "human"
                st.chat_message("human").write(msg.content)



            # A message from the agent is the most complex case, since we need to
            # handle streaming tokens and tool calls.
            case "ai":
                # If we're rendering new messages, store the message in session state
                if is_new:
                    st.session_state.messages.append(msg)

                # If the last message type was not AI, create a new chat message
                if last_message_type != "ai":
                    last_message_type = "ai"
                    st.session_state.last_message = st.chat_message("ai")

                with st.session_state.last_message:
                    # If the message has content, write it out.
                    # Reset the streaming variables to prepare for the next message.
                    if msg.content:
                        if streaming_placeholder:
                            streaming_placeholder.write(msg.content)
                            streaming_content = ""
                            streaming_placeholder = None
                        else:
                            st.write(msg.content)

                    if msg.tool_calls:
                        # Create a status container for each tool call and store the
                        # status container by ID to ensure results are mapped to the
                        # correct status container.
                        call_results = {}
                        for tool_call in msg.tool_calls:
                            tool_name = tool_call["name"]
                            display_name = get_tool_display_name(tool_name)
                            loading_message = get_tool_loading_message(tool_name)

                            # Show loading indicator for new messages
                            if is_new:
                                with st.spinner(loading_message):
                                    status = st.status(
                                        display_name,
                                        state="running",
                                    )
                            else:
                                status = st.status(
                                    display_name,
                                    state="complete",
                                )

                            call_results[tool_call["id"]] = status
                            status.write("Input:")
                            status.write(tool_call["args"])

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

                            # Record the message if it's new, and update the correct
                            # status container with the result
                            if is_new:
                                st.session_state.messages.append(tool_result)
                            status = call_results[tool_result.tool_call_id]
                            status.write("Output:")
                            status.write(tool_result.content)
                            status.update(state="complete")

            # Handle custom messages (like project context)
            case "custom":
                # Custom messages are displayed as AI messages
                if is_new:
                    st.session_state.messages.append(msg)

                # Skip displaying if it's project context that was already shown
                if msg.custom_data.get("is_project_context", False):
                    # Already displayed, just skip
                    pass
                else:
                    # Display other custom messages
                    st.chat_message("ai").write(msg.content)

            # In case of an unexpected message type, log an error and stop
            case _:
                st.error(f"Unexpected ChatMessage type: {msg.type}")
                st.write(msg)
                st.stop()

if __name__ == "__main__":
    asyncio.run(main())
