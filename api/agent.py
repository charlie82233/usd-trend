import os

import psycopg
from psycopg.rows import dict_row

MAX_ROWS = 100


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
