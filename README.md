# USD Trend 美元兌台幣趨勢

抓取中央銀行公布的美元兌台幣每日收盤匯率，存進 PostgreSQL，用 SQL 計算漲跌與移動平均，再以網頁折線圖呈現。

![趨勢圖](docs/screenshot.png)

線上版：https://charlie82233.github.io/usd-trend/

## 架構

```
央行開放資料 → etl（Python）→ db（PostgreSQL）→ api（FastAPI）→ 網頁（Chart.js）
```

| 服務 | 功能 |
|---|---|
| `etl` | 抓取匯率、轉換型別、寫入資料庫，執行完就結束 |
| `db` | 儲存匯率，資料放在 Docker volume |
| `api` | 用 SQL 計算均線，提供 API 和網頁 |

## 執行方式

需要先安裝 Docker Desktop 和 Git。

```bash
git clone https://github.com/charlie82233/usd-trend.git
cd usd-trend
cp .env.example .env
docker compose up -d --build
```

打開 http://localhost:8001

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

## 設計重點

- **重複執行不會產生重複資料**：以日期為主鍵，寫入時使用 `ON CONFLICT DO UPDATE`
- **匯率使用 `NUMERIC`**：避免浮點數誤差
- **密碼不進版本控制**：放在 `.env`，repo 只提供 `.env.example`
- **自動測試**：開 PR 時由 GitHub Actions 執行 pytest

## 限制

- 線上版由 GitHub Actions 定時更新；本機版需要手動執行 `etl`
- 自動測試涵蓋資料轉換與 API 基本行為，尚未涵蓋資料庫寫入
- 只呈現歷史資料，不做預測，也不構成投資建議

## 資料來源

[中央銀行：銀行間市場新臺幣對美元收盤匯率](https://data.gov.tw/dataset/7232)
