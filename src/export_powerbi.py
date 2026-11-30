"""Recria o Excel usado como fonte do relatório Power BI."""

from contextlib import closing
from pathlib import Path
import sqlite3

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "dashboard" / "data"
DB_PATH = ROOT / "data" / "faers.db"
CSV_TABLES = ("mensal", "idade_sexo", "substancias", "reacoes_top3")

CLASSES = """
SELECT d.pharm_class,
       COUNT(DISTINCT r.report_id) AS relatos,
       COUNT(DISTINCT CASE WHEN r.is_serious = 1 THEN r.report_id END) AS graves
FROM drugs d
JOIN reports r ON r.report_id = d.report_id
WHERE d.role = 'Suspeito' AND d.pharm_class IS NOT NULL
GROUP BY d.pharm_class
ORDER BY relatos DESC, d.pharm_class
"""

PARES = """
SELECT d.substance, x.reaction,
       COUNT(DISTINCT r.report_id) AS relatos,
       COUNT(DISTINCT CASE WHEN r.is_serious = 1 THEN r.report_id END) AS graves
FROM drugs d
JOIN reports r ON r.report_id = d.report_id
JOIN reactions x ON x.report_id = d.report_id
WHERE d.role = 'Suspeito' AND d.substance IS NOT NULL
GROUP BY d.substance, x.reaction
ORDER BY relatos DESC, d.substance, x.reaction
"""


def main():
    tables = {
        name: pd.read_csv(DATA_DIR / f"{name}.csv", encoding="utf-8-sig")
        for name in CSV_TABLES
    }
    tables["mensal"]["mes"] = pd.to_datetime(tables["mensal"]["mes"], format="%Y-%m-%d")

    with closing(sqlite3.connect(f"{DB_PATH.as_uri()}?mode=ro", uri=True)) as database:
        tables["classes"] = pd.read_sql_query(CLASSES, database)
        tables["pares"] = pd.read_sql_query(PARES, database)

    output = DATA_DIR / "FAERS2024-Fonte.xlsx"
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for name, dataframe in tables.items():
            dataframe.to_excel(writer, sheet_name=name, index=False)

    print(f"Fonte do Power BI: {output}")


if __name__ == "__main__":
    main()
