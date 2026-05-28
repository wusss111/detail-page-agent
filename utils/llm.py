import os
import time
import httpx
from openai import OpenAI
from config import (
    DEEPSEEK_BASE_URL, DEEPSEEK_MODEL,
    TEMPERATURE, MAX_TOKENS,
)

_client = None
_last_api_key = None
_last_proxy = None


def _get_client():
    global _client, _last_api_key, _last_proxy
    # 每次调用时实时读取环境变量（Streamlit 运行时更新）
    current_key = os.getenv("DEEPSEEK_API_KEY", "")
    current_proxy = os.getenv("HTTPS_PROXY") or os.getenv("HTTP_PROXY") or None

    if _client is not None and _last_api_key == current_key and _last_proxy == current_proxy:
        return _client

    timeout = httpx.Timeout(60.0, connect=15.0)
    http_client = httpx.Client(timeout=timeout, proxy=current_proxy)
    _client = OpenAI(
        api_key=current_key,
        base_url=DEEPSEEK_BASE_URL,
        http_client=http_client,
    )
    _last_api_key = current_key
    _last_proxy = current_proxy
    return _client


def call_llm(system_prompt: str, user_message: str, temperature: float = TEMPERATURE) -> str:
    client = _get_client()
    last_error = None

    for attempt in range(3):
        try:
            resp = client.chat.completions.create(
                model=DEEPSEEK_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                temperature=temperature,
                max_tokens=MAX_TOKENS,
            )
            return resp.choices[0].message.content
        except Exception as e:
            last_error = e
            wait = 2 ** attempt
            if attempt < 2:
                time.sleep(wait)

    raise RuntimeError(f"LLM 调用失败（已重试3次）: {last_error}")
