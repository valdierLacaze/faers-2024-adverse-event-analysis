
SELECT d.substance,
       COUNT(DISTINCT r.report_id) AS relatos,
       COUNT(DISTINCT CASE WHEN r.is_serious = 1 THEN r.report_id END) AS graves,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN r.is_serious = 1 THEN r.report_id END)
             / COUNT(DISTINCT r.report_id), 1) AS pct_grave
FROM drugs d
JOIN reports r ON r.report_id = d.report_id
WHERE d.role = 'Suspeito'
GROUP BY d.substance
HAVING relatos >= 200
ORDER BY graves DESC
LIMIT 15;