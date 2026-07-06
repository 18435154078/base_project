from langchain.agents.middleware import wrap_model_call,Runtime, wrap_model_call,SummarizationMiddleware,dynamic_prompt
from typing import Callable
from langchain.agents.factory import ModelRequest
from langchain.agents import AgentState
from agent.emotion_detect import detect_user_emotion
from agent.prompt_config import build_final_system_prompt,BASE_SYSTEM_PROMPT

@dynamic_prompt
def get_user_emotion(
  request: ModelRequest
):
  """
    情绪识别+动态Prompt替换中间件
    流程：关键词匹配→大模型兜底→生成最终Prompt→注入request上下文
  """

  print("进入情绪识别中间件")

  # 取出request中的input
  question = request.messages[-1].content or ''
  print("问题:", question)
  if(question == ""):
    return BASE_SYSTEM_PROMPT

  # 2. 情绪识别
  emotion_type = detect_user_emotion(question)
  print("情绪识别结果:", emotion_type)

  # 3. 重构提示词
  system_prompt = build_final_system_prompt(emotion_type)

  print("最终Prompt:", system_prompt)
  return system_prompt