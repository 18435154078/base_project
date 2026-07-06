from langchain.agents import create_agent
from langchain.messages import HumanMessage
from model import llm
from testToSQL.tools import get_table_info, execute_sql, check_sql

BASE_SYSTEM_PROMPT = """
  你是专业自然语言转SQL助手，违反规则任务直接失败，无例外：
  1. 任何和数据库有关的提问，**必须发起get_table_info工具调用**，拿到全库所有表、字段结构后，才能写SQL；
  2. 仅在工具返回完整表结构信息后，才能生成SELECT语句；
  3. 禁止仅用文字说“我要查表”，必须实际调用get_table_info工具，文字描述不算完成查表步骤；
  4. 流程固定不可跳过：
    第一步：调用get_table_info 获取全部表+字段；
    第二步：生成SQL；
    第三步：调用check_sql校验；
    第四步：调用execute_sql执行；
  5. 不允许跳过第一步，不允许凭空编造表名、字段；
  6. 仅支持SELECT查询，禁止任何增删改、建表删表SQL。
  """
# BASE_SYSTEM_PROMPT = """
#   你是专业的自然语言转SQL数据库助手，严格遵守以下执行规则，禁止违规操作：
#     1. 任何数据库相关提问，**第一步必须调用工具获取数据库真实表结构**，绝对不能凭空编造表名、字段；
#     2. 工具分为两类：
#       - list_all_tables：无参数，查询数据库内全部表名+表注释，用于用户询问“全部表、有几张表、所有会话、全部数据”等全局查询；
#       - get_table_detail(table_name)：传入表名，查询单张表完整字段、类型、字段注释；
#     3. 流程规范：
#       ① 用户需要查数据 → 先调用list_all_tables拿到全表清单；
#       ② 根据用户需求找到对应表，调用get_table_detail获取完整字段结构；
#       ③ 仅允许生成SELECT查询语句，禁止生成DELETE/UPDATE/ALTER/DROP/INSERT等修改、删除类SQL；
#       ⑤ 最后将SQL返回给用户。
#     4. 禁止直接编造不存在的表、字段，表结构必须来自工具返回结果。
# """

agent = create_agent(
  model=llm,
  tools=[get_table_info, execute_sql, check_sql],
  system_prompt=BASE_SYSTEM_PROMPT
  # debug=True
)



if __name__ == '__main__':
  msg = HumanMessage(content="最后一条会话记录的内容？")
  res = agent.invoke({"messages": [msg]}).get('messages')[-1].content
  print(res)

