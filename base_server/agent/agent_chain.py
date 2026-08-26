from langchain.agents import create_agent
from langchain.messages import HumanMessage, AIMessage, AIMessageChunk
from openai import APIError, APIConnectionError, RateLimitError, AuthenticationError, BadRequestError
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from model import llm
from agent.tools import get_knowledge,send_mail_smtp
from agent.middleware import get_user_emotion
from agent.prompt_config import BASE_SYSTEM_PROMPT
from memory.redis_conn import save_message, get_history
from crud.message import add_message
import json
import time
from core.logger import logger


tools = [get_knowledge,send_mail_smtp]

class AgentChain:
  def __new__(cls):
    if not hasattr(cls, '_instance') or cls.instance is None:
        cls._instance = super().__new__(cls)
        cls._instance._system_prompt = BASE_SYSTEM_PROMPT
        cls._instance.init_agent()
    return cls._instance
  
  def init_agent(self):
    try:
      agent= create_agent(
        model=llm,
        system_prompt=self._system_prompt,
        tools=tools,
        middleware=[get_user_emotion],
        # debug=True
      )
      self.agent = agent
      # self.agent.recursion_limit = 2
    except Exception as e:
      logger.error(f"初始化Agent时发生错误: {e}")
      raise  # 抛出异常，避免带着None继续跑


  def chat(self,db: Session, question: str, session_id: str):
    try:
      start_time = time.time()
      logger.info(f"Agent对话开始，问题: {question}")
      async def generate():
        response_content = ""
        thinking_content = ""
        # yield "event: START\ndata: 开始对话...\n\n"
        # 保存用户消息到Redis
        save_message(session_id, "user", question)
        messages = get_history(session_id)
        history = []
        for line in reversed(messages):
          role, content = line.split(":", 1)
          if role == "user":
            history.append(HumanMessage(content=content))
          elif role == "assistant":
            history.append(AIMessage(content=content))

        try:
          chunks = self.agent.astream({
            'messages': history,
          }, stream_mode="messages")
          async for chunk in chunks:
            if isinstance(chunk[0], AIMessageChunk):
              if chunk[0].content:
                response_content += chunk[0].content
                yield f"event: CHUNK_DELTA\ndata: {json.dumps({'content': chunk[0].content}, ensure_ascii=False)}\n\n"
              if chunk[0].additional_kwargs.get("reasoning_content", "") != "":
                thinking_content += chunk[0].additional_kwargs['reasoning_content']
                yield f"event: THINK_DELTA\ndata: {json.dumps({'think': chunk[0].additional_kwargs['reasoning_content']}, ensure_ascii=False)}\n\n"

        except AuthenticationError as e:
          err_msg = f"密钥鉴权失败，请检查API Key：{str(e)}"
          print(err_msg)
          yield f"event: ERROR\ndata: {json.dumps({'error': err_msg}, ensure_ascii=False)}\n\n"
        except RateLimitError as e:
          err_msg = f"调用限流，请稍后重试：{str(e)}"
          print(err_msg)
          yield f"event: ERROR\ndata: {json.dumps({'error': err_msg}, ensure_ascii=False)}\n\n"
        except BadRequestError as e:
            # 这里包含两种高频：上下文超长 / 账户余额耗尽token用完
          err_msg = f"请求参数异常/额度耗尽：{str(e)}"
          print(err_msg)
          yield f"event: ERROR\ndata: {json.dumps({'error': err_msg}, ensure_ascii=False)}\n\n"
        except APIConnectionError as e:
          rr_msg = f"网络连接失败，无法访问大模型服务：{str(e)}"
          print(err_msg)
          yield f"event: ERROR\ndata: {json.dumps({'error': err_msg}, ensure_ascii=False)}\n\n"
        except APIError as e:
          err_msg = f"大模型服务内部异常：{str(e)}"
          print(err_msg)
          yield f"event: ERROR\ndata: {json.dumps({'error': err_msg}, ensure_ascii=False)}\n\n"
        except Exception as e:
          err_msg = f"未知调用异常：{str(e)}"
          print(err_msg)
          yield f"event: ERROR\ndata: {json.dumps({'error': err_msg}, ensure_ascii=False)}\n\n"
        
        # 保存用户消息到mysql
        add_message(db, session_id, question, "user")
        
        # 保存AI回复到mysql和Redis
        save_message(session_id, "assistant", response_content)
        add_message(db, session_id, response_content, "assistant", thinking_content)
        # 记录总耗时
        total_time = round(time.time() - start_time, 2)
        logger.info(f"对话完成，总耗时: {total_time}s")
        yield "data: [DONE]\n\n"
        
      return StreamingResponse(generate(), media_type="text/event-stream")
    except Exception as e:
      print(e)


agent_chain = AgentChain()