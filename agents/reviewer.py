from agents.base import BaseAgent
from prompts.reviewer import REVIEWER_PROMPT


class ReviewerAgent(BaseAgent):
    def __init__(self):
        super().__init__("reviewer")

    def system_prompt(self) -> str:
        return REVIEWER_PROMPT

    def build_user_message(self, state: dict) -> str:
        copy_output = state.get("copywriter_output", "")
        selling_point_output = state.get("selling_point_output", "")
        form_data = state.get("form_data", {})

        return f"""请对以下详情页文案进行多维度评审。

品牌调性：{form_data.get('brand_tone', '')}

## 原始卖点分析（供参考）
{selling_point_output}

## 待评审文案
{copy_output}

请给出详细的评审报告。"""
