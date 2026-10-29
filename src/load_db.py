import sqlite3
from pathlib import Path

import pandas as pd

DIR = Path("data/processed")
DB_PATH = Path("data/faers.db")

def main():
    reports = pd.read_parquet(DIR / "reports_clean.parquet")
    drugs = pd.read_parquet(DIR / "drugs_clean.parquet")
    reactions = pd.read_parquet(DIR / "reactions_clean.parquet")

    reports["receive_date"] = reports["receive_date"].dt.strftime("%Y-%m-%d")

    conn = sqlite3.connect(DB_PATH)

    reports.to_sql("reports", conn, if_exists="replace", index=False)
    drugs.to_sql("drugs", conn, if_exists="replace", index=False)
    reactions.to_sql("reactions", conn, if_exists="replace", index=False)
    
    daily = pd.read_csv(DIR / "daily_counts.csv")
    daily.to_sql("daily_counts", conn, if_exists="replace", index=False)

    conn.execute("CREATE INDEX IF NOT EXISTS idx_reports_id ON reports(report_id)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_drugs_report ON drugs(report_id)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_reactions_report ON reactions(report_id)")
    conn.commit()

    for tabela in ["reports", "drugs", "reactions"]:
        n = conn.execute(f"SELECT COUNT(*) FROM {tabela}").fetchone()[0]
        print(f"{tabela}: {n} linhas")

    orfas = conn.execute(
        "SELECT COUNT(*) FROM drugs WHERE report_id NOT IN (SELECT report_id FROM reports)"
    ).fetchone()[0]
    print("Drogas sem relato correspondente:", orfas)

    conn.close()

if __name__ == "__main__":
    main()