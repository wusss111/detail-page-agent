from agents.base import BaseAgent
from prompts.audience import AUDIENCE_PROMPT, build_audience_input


class AudienceAgent(BaseAgent):
    def __init__(self):
        super().__init__("audience")

    def system_prompt(self) -> str:
        return AUDIENCE_PROMPT

    def build_user_message(self, state: dict) -> str:
        form_data = state.get("form_data", {})
        return build_audience_input(form_data)
