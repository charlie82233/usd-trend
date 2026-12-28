import json
import os
import sys
from datetime import datetime, timedelta, timezone

import psycopg
from google import genai
from psycopg.rows import dict_row

MAX_ROWS = 100
MAX_ROUNDS = 5

QUERY_TOOL = {
    "type": "function",
    "name": "query_db",
    "description": "執行一段 PostgreSQL 的 SELECT 查詢，回傳查到的資料",
    "parameters": {
        "type": "object",
        "properties": {
            "sql": {"type": "string", "description": "要執行的 SELECT 查詢"},
        },
        "required": ["sql"],
    },
}

INSTRUCTION = """
你是美元兌台幣匯率的查詢助理，用繁體中文簡短回答。

資料表：usd_twd
- rate_date：日期，只有營業日
- rate：收盤匯率，1 美元可以換多少台幣

今天是 {today}。

規則：
- 問題需要匯率數字時，一定要用 query_db 查詢，不可以自己猜
- 只根據查到的結果回答，並寫出日期和數字
- 查不到資料就說查不到
- 問題的標準不清楚時（例如「漂亮」「划算」），分別說明最高和最低的日期與匯率
- 不預測未來匯率，也不給買賣建議
- 跟匯率無關的問題，說明你只能回答匯率問題
"""


def check_sql(sql):
    sql = sql.strip().rstrip(";").strip()
    if ";" in sql:
        raise ValueError("一次只能執行一個查詢")
    if not sql.lower().startswith(("select", "with")):
        raise ValueError("只能使用 SELECT 查詢")
    return sql


def query_db(sql):
    sql = check_sql(sql)
    with psycopg.connect(
        host=os.environ["DB_HOST"],
        user="usd_readonly",
        password=os.environ["READONLY_PASSWORD"],
        dbname=os.environ["POSTGRES_DB"],
        row_factory=dict_row,
    ) as conn:
        return conn.execute(sql).fetchmany(MAX_ROWS)


def run_tool(call):
    try:
        result = query_db(call.arguments["sql"])
    except (KeyError, ValueError, psycopg.Error) as error:
        result = {"error": str(error)}
    return {
        "type": "function_result",
        "name": call.name,
        "call_id": call.id,
        "result": [{"type": "text", "text": json.dumps(result, default=str, ensure_ascii=False)}],
    }


def ask(question):
    client = genai.Client()
    today = datetime.now(timezone(timedelta(hours=8))).date()
    next_input = question
    previous_id = None
    queries = []

    for _ in range(MAX_ROUNDS):
        interaction = client.interactions.create(
            model=os.environ["GEMINI_MODEL"],
            system_instruction=INSTRUCTION.format(today=today),
            tools=[QUERY_TOOL],
            input=next_input,
            previous_interaction_id=previous_id,
        )
        calls = [step for step in interaction.steps if step.type == "function_call"]
        if not calls:
            return {"answer": interaction.output_text, "queries": queries}

        queries += [call.arguments.get("sql") for call in calls]
        next_input = [run_tool(call) for call in calls]
        previous_id = interaction.id

    return {"answer": "查詢太多次還沒有結果，請換個方式問。", "queries": queries}


if __name__ == "__main__":
    result = ask(sys.argv[1])
    for sql in result["queries"]:
        print("SQL：", sql)
    print("回答：", result["answer"])
