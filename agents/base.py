import time
from abc import ABC, abstractmethod


class BaseAgent(ABC):
    """Agent 基类，定义统一接口"""

    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def system_prompt(self) -> str:
        """返回 System Prompt"""
        ...

    def build_user_message(self, state: dict) -> str:
        """构建给 LLM 的用户消息，默认取状态字典中自己的输入"""
        return state.get(f"{self.name}_input", "")

    def run(self, state: dict) -> dict:
        """执行 Agent 并返回更新的状态"""
        from utils.llm import call_llm

        user_msg = self.build_user_message(state)
        start = time.time()
        output = call_llm(self.system_prompt(), user_msg)
        elapsed = round(time.time() - start, 2)

        state[f"{self.name}_output"] = output
        state[f"{self.name}_elapsed"] = elapsed
        return state
