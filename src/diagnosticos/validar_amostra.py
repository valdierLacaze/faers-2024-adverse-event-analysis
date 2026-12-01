import pandas as pd

daily = pd.read_csv("data/processed/daily_counts.csv")
reports = pd.read_parquet("data/processed/reports_clean.parquet")

print("Dias na contagem:", len(daily))
print("% grave (população):", round(daily["serious"].sum() / daily["total"].sum() * 100, 1))
print("% grave (amostra):  ", round(reports["is_serious"].mean() * 100, 1))