import pandas as pd
from pathlib import Path

DIR = Path("data/processed")

SEX_MAP = {"1": "Masculino", "2": "Feminino", "0": "Desconhecido"}
ROLE_MAP = {"1": "Suspeito", "2": "Concomitante", "3": "Interação"}
AGE_TO_YEARS = {"800": 10, "801": 1, "802": 1 / 12, "803": 1 / 52,
                "804": 1 / 365, "805": 1 / 8760}
AGE_GROUP_MAP = {"1": "0-1", "2": "0-1", "3": "2-11",
                 "4": "12-17", "5": "18-64", "6": "65+"}
AGE_BINS = [0, 2, 12, 18, 65, 121]
AGE_LABELS = ["0-1", "2-11", "12-17", "18-64", "65+"]

def clean_text(serie):
    """Tira espaços nas pontas e espaços duplicados"""
    return serie.str.strip().str.replace(r"\s+", " ", regex=True)

def clean_reports(reports):
    df = reports.copy()

    df["receive_date"] = pd.to_datetime(df["receive_date"], format="%Y%m%d", errors="coerce")

    df["is_serious"] = df["serious"].map({"1": 1, "2": 0})
    df = df.dropna(subset=["is_serious"]).copy()
    df["is_serious"] = df["is_serious"].astype(int)

    df["sex"] = df["sex"].map(SEX_MAP).fillna("Desconhecido")

    df["age_value"] = pd.to_numeric(df["age_value"], errors="coerce")
    df["age_years"] = df["age_value"] * df["age_unit"].map(AGE_TO_YEARS)
    df["age_years"] = df["age_years"].where(df["age_years"].between(0, 120))

    df["age_band"] = pd.cut(df["age_years"], bins=AGE_BINS,
                            labels=AGE_LABELS, right=False).astype("object")
    df["age_band"] = (df["age_band"]
                      .fillna(df["age_group"].map(AGE_GROUP_MAP))
                      .fillna("Desconhecida"))

    return df[["report_id", "receive_date", "is_serious", "country",
               "sex", "age_years", "age_band"]]

def clean_drugs(drugs):
    df = drugs.copy()
    df["role"] = df["role"].map(ROLE_MAP).fillna("Outro")

    for col in ["drug_name", "generic_name", "active_substance"]:
        df[col] = clean_text(df[col]).str.upper()

    df["substance"] = (df["active_substance"]
                       .fillna(df["generic_name"])
                       .fillna(df["drug_name"]))

    df["pharm_class"] = (clean_text(df["pharm_class"])
                         .str.replace(r"\s*\[EPC\]$", "", regex=True)
                         .fillna("Sem classe informada"))

    return df[["report_id", "drug_name", "role", "substance",
               "pharm_class"]].drop_duplicates()


def clean_reactions(reactions):
    df = reactions.dropna(subset=["reaction"]).copy()
    df["reaction"] = (clean_text(df["reaction"])
                      .str.replace("^", "'", regex=False))

    chave = df["reaction"].str.lower()
    mais_comum = df.groupby(chave)["reaction"].agg(lambda s: s.mode().iloc[0])
    df["reaction"] = chave.map(mais_comum)

    return df.drop_duplicates()

if __name__ == "__main__":
    reports = pd.read_parquet(DIR / "reports_raw.parquet")
    drugs = pd.read_parquet(DIR / "drugs_raw.parquet")
    reactions = pd.read_parquet(DIR / "reactions_raw.parquet")

    reports_c = clean_reports(reports)
    drugs_c = clean_drugs(drugs)
    reactions_c = clean_reactions(reactions)

    # Mantém só drogas e reações de relatos que sobreviveram à limpeza
    ids = set(reports_c["report_id"])
    drugs_c = drugs_c[drugs_c["report_id"].isin(ids)]
    reactions_c = reactions_c[reactions_c["report_id"].isin(ids)]

    print("reports:  ", reports.shape, "->", reports_c.shape)
    print("drugs:    ", drugs.shape, "->", drugs_c.shape)
    print("reactions:", reactions.shape, "->", reactions_c.shape)
    print("\nFaixa etária:")
    print(reports_c["age_band"].value_counts())
    print("\nIdade em anos nula (%):", round(reports_c["age_years"].isna().mean() * 100, 1))

    reports_c.to_parquet(DIR / "reports_clean.parquet", index=False)
    drugs_c.to_parquet(DIR / "drugs_clean.parquet", index=False)
    reactions_c.to_parquet(DIR / "reactions_clean.parquet", index=False)
