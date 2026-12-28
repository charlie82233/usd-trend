# USD Trend 美元兌台幣趨勢

抓取中央銀行公布的美元兌台幣每日收盤匯率，存進 PostgreSQL，用 SQL 計算漲跌與移動平均，以網頁折線圖呈現，並可用中文向 AI agent 提問。

線上版：https://charlie82233.github.io/usd-trend/

![趨勢圖](docs/screenshot.png)

## 架構

```
央行開放資料 → etl（Python）→ db（PostgreSQL）→ api（FastAPI）→ 網頁（Chart.js）
                                                  ↕
                                               Gemini
```

| 服務 | 功能 |
|---|---|
| `etl` | 抓取匯率、轉換型別、寫入資料庫，執行完就結束 |
| `db` | 儲存匯率，資料放在 Docker volume |
| `api` | 用 SQL 計算均線，提供 API、網頁和 AI agent |

## AI agent

![AI 提問](docs/ask.png)

1. 使用者用中文提問
2. Gemini 透過工具呼叫（tool calling）產生 SQL
3. 程式檢查 SQL，再以唯讀帳號查詢資料庫
4. Gemini 根據查詢結果，用中文回答

網頁會同時顯示執行的 SQL，方便核對。

### 安全設計

- **唯讀帳號**：agent 使用 `usd_readonly`，只能查詢 `usd_twd`
- **SQL 檢查**：只接受單一 `SELECT` 或 `WITH` 查詢
- **限制用量**：查詢最多 5 秒、100 筆，每個問題最多來回 5 輪
- **API key**：本機放在 `.env`，線上放在 GitHub Secrets

程式的檢查可能被繞過，例如把 `DELETE` 藏在 `WITH` 裡，這時由資料庫權限擋下。

### 線上版的每日摘要

GitHub Pages 不能執行後端，所以線上版不提供提問，改由 GitHub Actions 定時產生摘要。數字由固定的 SQL 計算，並檢查摘要中的數字與資料庫一致，不一致就不發布。

## 執行方式

需要先安裝 Docker Desktop 和 Git。

```bash
git clone https://github.com/charlie82233/usd-trend.git
cd usd-trend
cp .env.example .env
docker compose up -d --build
```

打開 http://localhost:8001

要使用 AI 提問，請到 [Google AI Studio](https://aistudio.google.com/apikey) 申請 API key，填入 `.env` 的 `GEMINI_API_KEY`，再重新執行 `docker compose up -d`。沒有 key 仍可使用圖表。

更新匯率：

```bash
docker compose run --rm etl
```

## SQL 分析

| 檔案 | 內容 | 使用的語法 |
|---|---|---|
| `sql/01_daily_change.sql` | 每日漲跌 | `LAG` |
| `sql/02_moving_average.sql` | 20 日、60 日移動平均 | 視窗函數 |
| `sql/03_monthly_stats.sql` | 每月平均、最高、最低 | `GROUP BY` |
| `sql/04_trend.sql` | 比較兩條均線，判斷強弱 | CTE、`CASE WHEN` |

```bash
docker compose exec -T db psql -U usd -d usd_trend < sql/01_daily_change.sql
```

## 專案結構

```
db/                 建立資料表和唯讀帳號
etl/                抓取央行匯率
api/                API、網頁、AI agent、每日摘要
sql/                分析查詢
.github/workflows/  自動測試和部署
```

## 設計重點

- **重複執行不會產生重複資料**：以日期為主鍵，寫入時使用 `ON CONFLICT DO UPDATE`
- **匯率使用 `NUMERIC`**：避免浮點數誤差
- **密碼不進版本控制**：放在 `.env`，repo 只提供 `.env.example`
- **自動測試**：開 PR 時由 GitHub Actions 執行 pytest

## 限制

- AI 可能誤解問題或產生不正確的 SQL，需要核對
- 提問內容會傳送給 Google，請勿輸入個人資料
- 線上版由 GitHub Actions 定時更新；本機版需要手動執行 `etl`
- 自動測試尚未涵蓋資料庫寫入、唯讀權限和 Gemini 的回答品質
- 只呈現歷史資料，不做預測，也不構成投資建議

## 資料來源

[中央銀行：銀行間市場新臺幣對美元收盤匯率](https://data.gov.tw/dataset/7232)
