from enum import Enum
from typing import TypedDict, Sequence, Annotated
import operator
from langgraph.graph import StateGraph, START, END, MessagesState
from langchain_core.messages import HumanMessage, SystemMessage,AIMessage,ToolMessage
from langgraph.prebuilt import ToolNode
from model import llm
from testToSQL.tools import get_table_info, execute_sql, check_sql


class RouteEnum(Enum):
    START = "__START__"
    END = "__END__"
    TOOLS = "tools"


class SqlAgentState(TypedDict):
    # messages: list[HumanMessage | AIMessage | ToolMessage]
    messages: Annotated[Sequence[HumanMessage | AIMessage | ToolMessage], operator.add]
    table_schema: str | None

BASE_SYSTEM_PROMPT = """
  你是专业自然语言转SQL助手，仅允许基于已获取的table_schema表结构生成SQL：
  1. 仅输出标准大写SELECT语句；
  2. 生成SQL后必须调用check_sql校验，校验通过才能执行execute_sql；
  3. 禁止编造不存在的表、字段。
  表结构：
  {table_schema}
"""

# 1. 绑定工具
tools = [execute_sql, check_sql]
llm_with_tools = llm.bind_tools(tools)
tool_node = ToolNode(tools)


# 2. 思考节点
def thought_node(state):
    messages = [BASE_SYSTEM_PROMPT.format(table_schema=state['table_schema'])] + state['messages']
    res = llm_with_tools.invoke(messages)
    return {"messages": [res]}

# 检测是否已经查到表结构
def judge_schema_exist(state):
    if state.get("table_schema"):
        return "thought_node"
    else:
        return "force_get_table_info"

# 手动调用 get_table_info 工具
def force_get_table_info(state):
    schema_text = get_table_info.invoke({})
    return {"table_schema": schema_text}

# 3. 循环判断
def should_continue(state):
    return "tools" if state["messages"][-1].tool_calls else END

# def should_continue(state: SqlAgentState) -> str:
#     last_msg = state["messages"][-1]
#     if hasattr(last_msg, "tool_calls") and len(last_msg.tool_calls) > 0:
#         return "run_tools"
#     return END


# 4. 建图+编排
builder = StateGraph(SqlAgentState)
builder.add_node("thought_node", thought_node)
builder.add_node("tools", tool_node)
builder.add_node("force_get_table_info", force_get_table_info)


builder.add_edge(START, "force_get_table_info")
builder.add_edge("force_get_table_info", "thought_node")
builder.add_conditional_edges("thought_node", should_continue, {"tools": "tools", END: END})
builder.add_edge("tools", "thought_node")
agent = builder.compile()

# 5. 运行
history = [HumanMessage(content="最后一条会话记录的内容？")]
# res = agent.invoke({"messages": history})['messages'][-1].content
res = agent.invoke({"messages": history})['messages'][-1].content
print(res)

