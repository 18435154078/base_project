from rag.knowledge_base_service import knowledge_base_service
from langchain.tools import tool
from email.mime.text import MIMEText
import smtplib
from core.logger import logger


@tool
def get_knowledge(question: str) -> str:
  """检索天气知识库相关信息碎片"""
  try:
    logger.info(f"检索天气知识库，问题: {question}")
    return knowledge_base_service.get_knowledge_info(question)
  except Exception as e:
    logger.error(f"检索天气知识库时发生错误: {e}")
    return f"检索失败"


@tool
def send_mail_smtp(receiver: str, title: str, content: str):
    """
      发送邮件
      :param receiver: 收件邮箱
      :param title: 邮件标题
      :param content: 正文内容
      :return: str
    """
    # 配置（改成你自己的）
    sender = "1064883707@qq.com"
    auth_code = "einkivhqwrkcbbhf"

    msg = MIMEText(content, "plain", "utf-8")
    msg["Subject"] = title
    msg["From"] = sender
    msg["To"] = receiver

    # QQSMTP固定地址
    server = smtplib.SMTP_SSL("smtp.qq.com", 465)
    server.login(sender, auth_code)
    server.send_message(msg)
    server.close()
    logger.info(f"邮件发送成功，收件人: {receiver}, 标题: {title}")
    return "邮件发送成功"