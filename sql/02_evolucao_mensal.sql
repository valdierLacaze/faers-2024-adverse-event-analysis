-- Evolução mensal de relatos na base inteira (não na amostra)
WITH mensal AS (
    SELECT strftime('%Y-%m', date) AS mes,
           SUM(total) AS relatos,
           SUM(serious) AS graves
    FROM daily_counts
    GROUP BY mes
)
SELECT mes,
       relatos,
       ROUND(100.0 * graves / relatos, 1) AS pct_grave,
       LAG(relatos) OVER (ORDER BY mes) AS mes_anterior,
       ROUND(100.0 * (relatos - LAG(relatos) OVER (ORDER BY mes))
             / LAG(relatos) OVER (ORDER BY mes), 1) AS var_pct
FROM mensal
ORDER BY mes;