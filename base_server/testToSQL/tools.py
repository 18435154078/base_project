from sqlalchemy import inspect, text
from langchain.tools import tool
from database import get_db

gen = get_db()
db= next(gen)

@tool
def get_table_info():
  """
    查询数据库内全部表名+表注释，以及每张表的字段名、字段类型、字段注释
  """
  res = ""
  inspector = inspect(db.bind)
  all_table_names = inspector.get_table_names()

  for table_name in all_table_names:
    table_options = inspector.get_table_options(table_name)
    res += f"""\n表名：{table_name}\n描述：{table_options.get('mysql_comment')}"""
    columns = inspector.get_columns(table_name)
    for column in columns:
      res += f"""
      \t列名：{column['name']} --- 类型：{column['type']}"""
  # print(res)
  return res

@tool
def check_sql(sql: str):
  """
    检查SQL合法性
  """
  print('check_sql',sql)
  sql_upper = sql.strip().upper()
  if not sql_upper.startswith("SELECT") and not sql_upper.startswith("SHOW"):
    return False, "非法SQL：仅支持SELECT查询语句，禁止增删改、建表、删表操作"
  
  # 高危关键词黑名单
  # black_words = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "TRUNCATE", "GRANT", "REVOKE", "CREATE"]
  # for word in black_words:
  #   if word in sql_upper:
  #       return False, f"非法SQL：包含危险操作关键词 {word}，已拦截"

@tool
def execute_sql(sql: str):
  """
    执行SQL，返回查询结果
  """
  print('execute_sql',sql)
  result_list = db.execute(text(sql)).all()
  return result_list


if __name__ == '__main__':
  pass
  