from agents.base import BaseAgent
from prompts.selling_point import SELLING_POINT_PROMPT, build_selling_point_input


class SellingPointAgent(BaseAgent):
    def __init__(self):
        super().__init__("selling_point")

    def system_prompt(self) -> str:
        return SELLING_POINT_PROMPT

    def build_user_message(self, state: dict) -> str:
        form_data = state.get("form_data", {})
        return build_selling_point_input(form_data)
