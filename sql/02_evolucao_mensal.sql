SELECT age_band,
       sex,
       COUNT(*) AS relatos,
       ROUND(100.0 * AVG(is_serious), 1) AS pct_grave
FROM reports
WHERE age_band <> 'Desconhecida'
  AND sex <> 'Desconhecido'
GROUP BY age_band, sex
ORDER BY CASE age_band
             WHEN '0-1' THEN 1
             WHEN '2-11' THEN 2
             WHEN '12-17' THEN 3
             WHEN '18-64' THEN 4
             ELSE 5
         END,
         sex;