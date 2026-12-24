SELECT
    TO_CHAR(rate_date, 'YYYY-MM') AS month,
    ROUND(AVG(rate), 3) AS avg_rate,
    MAX(rate) AS max_rate,
    MIN(rate) AS min_rate,
    COUNT(*) AS days
FROM usd_twd
GROUP BY TO_CHAR(rate_date, 'YYYY-MM')
ORDER BY month DESC
LIMIT 12;
