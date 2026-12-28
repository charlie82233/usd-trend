import json
import os
import re

from google import genai

from agent import query_db

MAX_TRIES = 3

FACTS_SQL = """
WITH daily AS (
    SELECT
        rate_date,
        rate,
        rate - LAG(rate) OVER (ORDER BY rate_date) AS change,
        ROUND(AVG(rate) OVER (ORDER BY rate_date ROWS BETWEEN 19 PRECEDING AND CURRENT ROW), 3) AS ma20,
        ROUND(AVG(rate) OVER (ORDER BY rate_date ROWS BETWEEN 59 PRECEDING AND CURRENT ROW), 3) AS ma60
    FROM usd_twd
)
SELECT * FROM daily
ORDER BY rate_date DESC
LIMIT 1
"""

PROMPT = """
根據以下資料，用繁體中文寫兩到三句美元兌台幣匯率摘要。

日期：{rate_date}
收盤匯率：{rate}
比前一個營業日：{change}（正數是美元升值，負數是美元貶值）
20 日均線：{ma20}
60 日均線：{ma60}

規則：
- 只能使用上面的數字，照抄，不要自己計算新的數字
- 不預測未來，不給買賣建議
- 只寫摘要本身，不要標題和 Markdown
"""


def numbers_are_valid(text, facts):
    allowed = {str(abs(facts[key])) for key in ("rate", "change", "ma20", "ma60")}
    used = set(re.findall(r"\d+\.\d+", text))
    return str(facts["rate"]) in used and used <= allowed


def create_summary():
    facts = query_db(FACTS_SQL)[0]
    client = genai.Client()
    for _ in range(MAX_TRIES):
        interaction = client.interactions.create(
            model=os.environ["GEMINI_MODEL"],
            input=PROMPT.format(**facts),
        )
        text = (interaction.output_text or "").strip()
        if numbers_are_valid(text, facts):
            return {"date": str(facts["rate_date"]), "text": text}
    raise RuntimeError("摘要的數字和資料庫不一致")


if __name__ == "__main__":
    print(json.dumps(create_summary(), ensure_ascii=False))
