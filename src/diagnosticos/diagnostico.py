import pandas as pd

reports = pd.read_parquet("data/processed/reports_raw.parquet")
drugs = pd.read_parquet("data/processed/drugs_raw.parquet")

print("\n== Nulos (%) em reports ==")
print((reports.isna().mean() * 100).round(1))

print("\n== Nulos (%) em drugs ==")
print((drugs.isna().mean() * 100).round(1))

suspeitas = drugs[drugs["role"] == "1"]
print("\n== Nulos de pharm_class só nas drogas SUSPEITAS (%) ==")
print(round(suspeitas["pharm_class"].isna().mean() * 100, 1))

print("\n== report_id repetidos ==")
print(reports["report_id"].duplicated().sum())

for coluna in ["serious", "sex", "age_unit", "age_group"]:
    print(f"\n== {coluna} ==")
    print(reports[coluna].value_counts(dropna=False))

print("\n== role (papel do medicamento) ==")
print(drugs["role"].value_counts(dropna=False))