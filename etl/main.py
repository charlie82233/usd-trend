import os
from datetime import datetime
from decimal import Decimal

import psycopg
import requests

URL = "https://cpx.cbc.gov.tw/api/OpenData/FTDOpenData_Day"

UPSERT_SQL = """
INSERT INTO usd_twd (rate_date, rate)
VALUES (%s, %s)
ON CONFLICT (rate_date) DO UPDATE SET rate = EXCLUDED.rate
"""


def fetch_rates():
    response = requests.get(URL, timeout=30)
    response.raise_for_status()
    response.encoding = "utf-8-sig"
    return response.json()


def clean(records):
    rows = []
    for record in records:
        rate_date = datetime.strptime(record["日期"], "%Y%m%d").date()
        rate = Decimal(record["NTD_USD"])
        rows.append((rate_date, rate))
    return rows


def save(rows):
    with psycopg.connect(
        host=os.environ["DB_HOST"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        dbname=os.environ["POSTGRES_DB"],
    ) as conn:
        with conn.cursor() as cur:
            cur.executemany(UPSERT_SQL, rows)


if __name__ == "__main__":
    rows = clean(fetch_rates())
    save(rows)
    print(f"完成：處理 {len(rows)} 筆，最新日期 {max(rows)[0]}")
