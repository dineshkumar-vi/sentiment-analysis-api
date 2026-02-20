from typing import AsyncGenerator

import streamlit

from Frontend.AgentInvoker import AgentInvoker, AgentInvokerClientError
from Data import ChatMessage


class ModelService:

    def __init__(self, st: streamlit, agent_invoker: AgentInvoker, model: str):
        super().__init__()
        self.st = st
        self.agent_invoker = agent_invoker
        self.model = model

    async def draw_messages(self,
        messages_agen: AsyncGenerator[ChatMessage | str, None],
        is_new: bool = False,
    ) -> None:

        # Keep track of the last message container
        last_message_type = None
        self.st.session_state.last_message = None

        # Placeholder for intermediate streaming tokens
        streaming_content = ""
        streaming_placeholder = None

        # Iterate over the messages and draw them
        while msg := await anext(messages_agen, None):
            print('Msg', msg)
            if isinstance(msg, str):
                # If placeholder is empty, this is the first token of a new message
                # being streamed. We need to do setup.
                if not streaming_placeholder:
                    if last_message_type != "ai":
                        last_message_type = "ai"
                        self.st.session_state.last_message = self.st.chat_message("ai")
                    with self.st.session_state.last_message:
                        streaming_placeholder = self.st.empty()

                streaming_content += msg
                streaming_placeholder.write(streaming_content)
                continue
            if not isinstance(msg, ChatMessage):
                self.st.error(f"Unexpected message type: {type(msg)}")
                self.st.write(msg)
                self.st.stop()
            match msg.type:
                # A message from the user, the easiest case
                case "human":
                    last_message_type = "human"
                    self.st.chat_message("human").write(msg.content)

                case "ai":
                    # If we're rendering new messages, store the message in session state
                    if is_new:
                        self.st.session_state.messages.append(msg)

                    # If the last message type was not AI, create a new chat message
                    if last_message_type != "ai":
                        last_message_type = "ai"
                        self.st.session_state.last_message = self.st.chat_message("ai")

                    with self.st.session_state.last_message:
                        if msg.content:
                            if streaming_placeholder:
                                streaming_placeholder.write(msg.content)
                                streaming_content = ""
                                streaming_placeholder = None
                            else:
                                self.st.write(msg.content)

                        if msg.tool_calls:
                            call_results = {}
                            for tool_call in msg.tool_calls:
                                status = self.st.status(
                                    f"""Tool Call: {tool_call["name"]}""",
                                    state="running" if is_new else "complete",
                                )
                                call_results[tool_call["id"]] = status
                                status.write("Input:")
                                status.write(tool_call["args"])

                            # Expect one ToolMessage for each tool call.
                            for _ in range(len(call_results)):
                                tool_result: ChatMessage = await anext(messages_agen)
                                if tool_result.type != "tool":
                                    self.st.error(f"Unexpected ChatMessage type: {tool_result.type}")
                                    self.st.write(tool_result)
                                    self.st.stop()

                                if is_new:
                                    self.st.session_state.messages.append(tool_result)
                                status = call_results[tool_result.tool_call_id]
                                status.write("Output:")
                                status.write(tool_result.content)
                                status.update(state="complete")

                # In case of an unexpected message type, log an error and stop
                case _:
                    self.st.error(f"Unexpected ChatMessage type: {msg.type}")
                    self.st.write(msg)
                    self.st.stop()


    async def invoke_model(self, user_input : str,
                         use_streaming: bool, messages: list[ChatMessage]):
        try:
            if use_streaming:
                stream = self.agent_invoker.astream(
                            message=user_input,
                            model=self.model,
                            thread_id=self.st.session_state.thread_id,
                )
                await self.draw_messages(stream, is_new=True)
            else:
                response = await self.agent_invoker.ainvoke(
                    message=user_input,
                    model=self.model,
                    thread_id=self.st.session_state.thread_id,
                )
                messages.append(response)
                self.st.chat_message("ai").write(response.content)
            self.st.rerun()  # Clear stale containers
        except AgentInvokerClientError as e:
            self.st.error(f"Error generating response: {e}")
            self.st.stop()




