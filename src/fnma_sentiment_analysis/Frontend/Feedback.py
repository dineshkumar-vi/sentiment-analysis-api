import streamlit

from Frontend.AgentInvoker import AgentInvoker, AgentInvokerClientError

class Feedback:

    def __init__(self, st: streamlit):
        self.st = st

    async def handle_feedback(self) -> None:

        # Keep track of last feedback sent to avoid sending duplicates
        if "last_feedback" not in self.st.session_state:
            self.st.session_state.last_feedback = (None, None)

        latest_run_id = self.st.session_state.messages[-1].run_id
        feedback = self.st.feedback("stars", key=latest_run_id)

        # If the feedback value or run ID has changed, send a new feedback record
        if feedback is not None and (latest_run_id, feedback) != self.st.session_state.last_feedback:
            # Normalize the feedback value (an index) to a score between 0 and 1
            normalized_score = (feedback + 1) / 5.0

            agent_client: AgentInvoker = self.st.session_state.agent_client
            try:
                await agent_client.acreate_feedback(
                    run_id=latest_run_id,
                    key="human-feedback-stars",
                    score=normalized_score,
                    kwargs={"comment": "In-line human feedback"},
                )
            except AgentInvokerClientError as e:
                self.st.error(f"Error recording feedback: {e}")
                self.st.stop()
            self.st.session_state.last_feedback = (latest_run_id, feedback)
            self.st.toast("Feedback recorded", icon=":material/reviews:")