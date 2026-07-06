"""
情绪识别模块：关键词规则匹配
输入：用户文本
输出：情绪类型字符串
"""
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from model import llm
from core.logger import logger
import json

def detect_by_keywords(text: str) -> str:
  text = text.lower().strip()

  # 规则：关键词列表
  emotion_rules = {
      "anxiety": ["焦虑", "慌", "怕", "不知道怎么办", "方向", "淘汰", "跟不上"],
      "inferior": ["菜", "没用", "失败", "不如别人", "不配", "差距大"],
      "frustrated": ["挂了", "报错", "调不通", "面试没过", "已读不回", "心态崩"],
      "tired": ["累", "熬不住", "撑不住", "熬夜", "难受", "难过"]
  }

  # 遍历关键词，匹配情绪
  for emotion, keywords in emotion_rules.items():
    for keyword in  keywords:
      if keyword in text:
        print("匹配到情绪：", emotion)
        return emotion
      
  return None


def detect_by_llm(text: str) -> str:
  """
    调用大模型分析情绪，只返回5种类型之一：normal/anxiety/inferior/frustrated/tired
    用极简Prompt控制输出，只返回结果，不生成多余内容
  """
  text = text.lower().strip()
  prompt = PromptTemplate.from_template(template="""
    你是用户情绪分析器，只根据用户输入判断情绪类型，只能返回以下5个单词之一：
    normal / anxiety / inferior / frustrated / tired
    不要输出任何其他内容，不要解释，不要加标点。

    用户输入：{text}
  """)

  chain = prompt | llm | StrOutputParser()
  
  try:
    emotion = chain.invoke(
      input=text,
      config={"tags": ["nostream"]}
    ) #
    print("llm output:", emotion)
    return emotion
  except:
    logger.error(f"问题：{text}，情绪分析失败")
    return "normal"


def detect_user_emotion(text: str) -> str:
  """
    两层情绪识别：先关键词匹配，再大模型兜底
    返回：情绪类型字符串
  """
  emotion = detect_by_keywords(text)
  if(emotion):
    return emotion
  return detect_by_llm(text)