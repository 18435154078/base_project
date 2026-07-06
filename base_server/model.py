from core.config import settings
from langchain_deepseek import ChatDeepSeek


llm = ChatDeepSeek(
  api_key=settings.DEEPSEEK_API_KEY,
  base_url=settings.DEEPSEEK_BASE_URL,
  model=settings.DEEPSEEK_MODEL,

  # api_key=settings.QWEN_API_KEY,
  # base_url=settings.QWEN_BASE_URL,
  # model=settings.QWEN_MODEL,

  # api_key=settings.OLLAMA_API_KEY,
  # base_url=settings.OLLAMA_BASE_URL,
  # model=settings.OLLAMA_MODEL,

  # api_key = settings.DOUBAO_API_KEY,
  # base_url = settings.DOUBAO_BASE_URL,
  # model = settings.DOUBAO_MODEL,
  temperature=0,
  streaming=True,
  verbose=True,  # 打开调试模式
)
