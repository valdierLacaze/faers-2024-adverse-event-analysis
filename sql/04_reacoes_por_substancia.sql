WITH top_subs AS (
    SELECT substance
    FROM drugs
    WHERE role = 'Suspeito'
    GROUP BY substance
    ORDER BY COUNT(DISTINCT report_id) DESC, substance
    LIMIT 10
),
contagem AS (
    SELECT d.substance, x.reaction,
           COUNT(DISTINCT d.report_id) AS relatos
    FROM drugs d
    JOIN top_subs t ON t.substance = d.substance
    JOIN reactions x ON x.report_id = d.report_id
    WHERE d.role = 'Suspeito'
    GROUP BY d.substance, x.reaction
),
ranking AS (
    SELECT substance, reaction, relatos,
           ROW_NUMBER() OVER (
               PARTITION BY substance
               ORDER BY relatos DESC, reaction
           ) AS posicao
    FROM contagem
)
SELECT *
FROM ranking
WHERE posicao <= 3
ORDER BY substance, posicao;