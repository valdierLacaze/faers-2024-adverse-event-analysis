import os
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("FDA_API_KEY")
URL = "https://api.fda.gov/drug/event.json"
OUT_DIR = Path("data/processed")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def fetch_counts(search):
    """Pede à API a contagem de relatos por dia de recebimento."""
    params = {
        "api_key": API_KEY,
        "search": search,
        "count": "receivedate",
        "limit": 1000,
    }
    resposta = requests.get(URL, params=params, timeout=60)
    resposta.raise_for_status()
    return pd.DataFrame(resposta.json()["results"])


if __name__ == "__main__":
    periodo = "receivedate:[20240101 TO 20241231]"

    total = fetch_counts(periodo).rename(columns={"time": "date", "count": "total"})
    graves = fetch_counts(periodo + " AND serious:1").rename(
        columns={"time": "date", "count": "serious"}
    )

    df = total.merge(graves, on="date", how="left")
    df["serious"] = df["serious"].fillna(0).astype(int)
    df["date"] = pd.to_datetime(df["date"], format="%Y%m%d")

    df.to_csv(OUT_DIR / "daily_counts.csv", index=False)
    print("Dias:", len(df))
    print("Total de relatos em 2024:", df["total"].sum())
    print(df.head())