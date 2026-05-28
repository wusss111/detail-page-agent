from agents.base import BaseAgent
from prompts.optimizer import OPTIMIZER_PROMPT


class OptimizerAgent(BaseAgent):
    def __init__(self):
        super().__init__("optimizer")

    def system_prompt(self) -> str:
        return OPTIMIZER_PROMPT

    def build_user_message(self, state: dict) -> str:
        copy_output = state.get("copywriter_output", "")
        review_output = state.get("reviewer_output", "")

        return f"""请根据以下评审意见优化文案。

## 当前文案
{copy_output}

## 评审报告
{review_output}

请逐条响应评审建议并输出优化后的文案。"""
