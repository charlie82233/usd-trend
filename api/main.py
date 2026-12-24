import os
from pathlib import Path

import psycopg
from fastapi import FastAPI, Query
from fastapi.responses import FileResponse
from psycopg.rows import dict_row

app = FastAPI(title="USD Trend")

RATES_SQL = """
WITH ma AS (
    SELECT
        rate_date,
        rate,
        ROUND(AVG(rate) OVER (ORDER BY rate_date ROWS BETWEEN 19 PRECEDING AND CURRENT ROW), 3) AS ma20,
        ROUND(AVG(rate) OVER (ORDER BY rate_date ROWS BETWEEN 59 PRECEDING AND CURRENT ROW), 3) AS ma60
    FROM usd_twd
),
latest AS (
    SELECT * FROM ma
    ORDER BY rate_date DESC
    LIMIT %s
)
SELECT
    rate_date,
    rate::float AS rate,
    ma20::float AS ma20,
    ma60::float AS ma60
FROM latest
ORDER BY rate_date
"""


@app.get("/api/rates")
def get_rates(days: int = Query(default=250, ge=1, le=2500)):
    with psycopg.connect(
        host=os.environ["DB_HOST"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        dbname=os.environ["POSTGRES_DB"],
        row_factory=dict_row,
    ) as conn:
        return conn.execute(RATES_SQL, (days,)).fetchall()


@app.get("/")
def index():
    return FileResponse(Path(__file__).parent / "index.html")
