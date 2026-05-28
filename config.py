import os

# DeepSeek API
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DEEPSEEK_MODEL = "deepseek-chat"

# 代理配置（留空则不使用代理，填写示例：http://127.0.0.1:7890）
HTTP_PROXY = os.getenv("HTTP_PROXY", "")
HTTPS_PROXY = os.getenv("HTTPS_PROXY", os.getenv("http_proxy", ""))

# Pipeline
MAX_REVIEW_LOOPS = 3
PASS_THRESHOLD = 80

# LLM params
TEMPERATURE = 0.7
MAX_TOKENS = 4096
