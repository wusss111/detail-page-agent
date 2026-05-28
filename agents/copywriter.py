from agents.base import BaseAgent
from prompts.copywriter import COPYWRITER_PROMPT


class CopywriterAgent(BaseAgent):
    def __init__(self):
        super().__init__("copywriter")

    def system_prompt(self) -> str:
        return COPYWRITER_PROMPT

    def build_user_message(self, state: dict) -> str:
        selling_point_output = state.get("selling_point_output", "")
        audience_output = state.get("audience_output", "")
        form_data = state.get("form_data", {})

        return f"""请基于以下卖点分析和人群洞察，撰写{form_data.get('platform', '天猫')}详情页文案。

品牌调性：{form_data.get('brand_tone', '')}
目标平台：{form_data.get('platform', '天猫')}

## 卖点分析报告
{selling_point_output}

## 人群洞察报告
{audience_output}

请开始撰写详情页文案。"""
