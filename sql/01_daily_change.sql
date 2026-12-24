SELECT
    rate_date,
    rate,
    rate - LAG(rate) OVER (ORDER BY rate_date) AS change
FROM usd_twd
ORDER BY rate_date DESC
LIMIT 10;
