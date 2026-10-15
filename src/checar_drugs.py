import pandas as pd

raw = pd.read_parquet("data/processed/drugs_raw.parquet")
clean = pd.read_parquet("data/processed/drugs_clean.parquet")

print("Relatos com pelo menos 1 droga (raw):  ", raw["report_id"].nunique())
print("Relatos com pelo menos 1 droga (clean):", clean["report_id"].nunique())

repetidas = raw[raw.duplicated(subset=["report_id", "drug_name", "role"], keep=False)]
print("\nExemplo de linhas repetidas no raw:")
print(repetidas.sort_values(["report_id", "drug_name"]).head(8).to_string())