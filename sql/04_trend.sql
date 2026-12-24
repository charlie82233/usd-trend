WITH ma AS (
    SELECT
        rate_date,
        rate,
        AVG(rate) OVER (ORDER BY rate_date ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) AS ma20,
        AVG(rate) OVER (ORDER BY rate_date ROWS BETWEEN 59 PRECEDING AND CURRENT ROW) AS ma60
    FROM usd_twd
)
SELECT
    rate_date,
    rate,
    ROUND(ma20, 3) AS ma20,
    ROUND(ma60, 3) AS ma60,
    CASE
        WHEN ma20 > ma60 THEN '美元偏強'
        WHEN ma20 < ma60 THEN '美元偏弱'
        ELSE '持平'
    END AS trend
FROM ma
ORDER BY rate_date DESC
LIMIT 10;
