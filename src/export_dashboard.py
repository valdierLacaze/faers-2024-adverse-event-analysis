import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = Path("data/faers.db")
OUT_DIR = Path("dashboard/data")
OUT_DIR.mkdir(parents=True, exist_ok=True)

CONSULTAS = {
    "mensal": """
        SELECT strftime('%Y-%m-01', date) AS mes,
               SUM(total) AS relatos,
               SUM(serious) AS graves,
               SUM(total) - SUM(serious) AS nao_graves,
               ROUND(100.0 * SUM(serious) / SUM(total), 1) AS pct_grave
        FROM daily_counts
        GROUP BY mes
        ORDER BY mes
    """,
    "idade_sexo": """
        SELECT age_band, sex,
               CASE age_band WHEN '0-1' THEN 1 WHEN '2-11' THEN 2
                             WHEN '12-17' THEN 3 WHEN '18-64' THEN 4
                             ELSE 5 END AS ordem_idade,
               COUNT(*) AS relatos,
               ROUND(100.0 * AVG(is_serious), 1) AS pct_grave
        FROM reports
        WHERE age_band <> 'Desconhecida' AND sex <> 'Desconhecido'
        GROUP BY age_band, sex
    """,
    "substancias": """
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
    """,
}


def main():
    conn = sqlite3.connect(DB_PATH)

    for nome, consulta in CONSULTAS.items():
        df = pd.read_sql(consulta, conn)
        df.to_csv(OUT_DIR / f"{nome}.csv", index=False, encoding="utf-8-sig")
        print(f"{nome}.csv: {len(df)} linhas")

    # Reações: reaproveita a consulta que você já salvou em sql/
    consulta = Path("sql/04_reacoes_por_substancia.sql").read_text(encoding="utf-8")
    df = pd.read_sql(consulta, conn)
    df.to_csv(OUT_DIR / "reacoes_top3.csv", index=False, encoding="utf-8-sig")
    print(f"reacoes_top3.csv: {len(df)} linhas")

    conn.close()


if __name__ == "__main__":
    main()