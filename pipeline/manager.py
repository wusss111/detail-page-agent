import json
from config import MAX_REVIEW_LOOPS, PASS_THRESHOLD


class PipelineManager:
    """5 Agent 工作流编排器"""

    def __init__(self, agents: dict):
        self.agents = agents

    def run(self, form_data: dict, progress_callback=None) -> dict:
        """执行完整 pipeline，返回最终状态字典（全顺序执行，避免多线程网络问题）"""
        state = {"form_data": form_data}

        # Phase 1: 顺序执行卖点分析和人群分析
        if progress_callback:
            progress_callback("selling_point", "running")
        state["selling_point_input"] = self.agents["selling_point"].build_user_message(state)
        self.agents["selling_point"].run(state)
        if progress_callback:
            progress_callback("selling_point", "done")

        if progress_callback:
            progress_callback("audience", "running")
        state["audience_input"] = self.agents["audience"].build_user_message(state)
        self.agents["audience"].run(state)
        if progress_callback:
            progress_callback("audience", "done")

        # Phase 2: 文案生成
        if progress_callback:
            progress_callback("copywriter", "running")
        state["copywriter_input"] = self.agents["copywriter"].build_user_message(state)
        self.agents["copywriter"].run(state)
        if progress_callback:
            progress_callback("copywriter", "done")

        # Phase 3: 评审-优化循环
        for loop in range(MAX_REVIEW_LOOPS + 1):
            if progress_callback:
                progress_callback("reviewer", "running")
            state["reviewer_input"] = self.agents["reviewer"].build_user_message(state)
            self.agents["reviewer"].run(state)

            review = self._parse_review(state.get("reviewer_output", "{}"))
            total_score = review.get("total_score", 0)
            passed = review.get("passed", total_score >= PASS_THRESHOLD)

            if progress_callback:
                progress_callback("reviewer", "done")

            if passed or loop >= MAX_REVIEW_LOOPS:
                state["final_score"] = total_score
                state["review_loops"] = loop
                break

            if progress_callback:
                progress_callback("optimizer", "running")
            state["optimizer_input"] = self.agents["optimizer"].build_user_message(state)
            self.agents["optimizer"].run(state)
            # 用优化后的文案替换当前文案，供下一轮评审
            state["copywriter_output"] = state.get("optimizer_output", state["copywriter_output"])
            if progress_callback:
                progress_callback("optimizer", "done")

        if progress_callback:
            progress_callback("done", "")

        return state

    def _parse_review(self, review_text: str) -> dict:
        """从评审输出中提取 JSON"""
        try:
            # 尝试直接解析整个文本（如果模型严格按 JSON 输出）
            return json.loads(review_text)
        except json.JSONDecodeError:
            pass
        # 尝试从 markdown 代码块中提取 JSON
        if "```json" in review_text:
            start = review_text.index("```json") + 7
            end = review_text.index("```", start)
            try:
                return json.loads(review_text[start:end].strip())
            except json.JSONDecodeError:
                pass
        if "```" in review_text:
            start = review_text.index("```") + 3
            end = review_text.index("```", start)
            try:
                return json.loads(review_text[start:end].strip())
            except json.JSONDecodeError:
                pass
        # 尝试找 { } 包裹的 JSON
        try:
            start = review_text.index("{")
            end = review_text.rindex("}") + 1
            return json.loads(review_text[start:end])
        except (json.JSONDecodeError, ValueError):
            pass
        return {"total_score": 0, "passed": False}
