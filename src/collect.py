import os
import json
import time
from datetime import date, timedelta
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("FDA_API_KEY")
URL = "https://api.fda.gov/drug/event.json"
RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

def fetch_page(start, end, skip=0, limit=1000):
    """Faz UM pedido à API e devolve a lista de relatos."""
    params = {
        "api_key": API_KEY,
        "search": f"receivedate:[{start} TO {end}]",
        "limit": limit,
        "skip": skip
    }
    for tentativa in range (3):
        resposta = requests.get(URL, params=params, timeout=60)
        if resposta.status_code == 404:
            return[]
        if resposta.status_code == 429:
            print("Limite de requisições atingido. Aguardando 30s...")
            time.sleep(30)
            continue

        resposta.raise_for_status()
        return resposta.json()["results"]
    
    raise RuntimeError(f"Falhou após 3 tentativas: {start} a {end}")

def weeks(inicio, fim):
    """Gera pares (data_inicial, data_final) de 7 em 7 dias."""
    dia = inicio
    while dia <= fim:
        fim_da_semana = min(dia + timedelta(days=6), fim)
        yield dia.strftime("%Y%m%d"), fim_da_semana.strftime("%Y%m%d")
        dia = fim_da_semana + timedelta(days=1)

def collect_week(start, end, max_records=2000):
    """Baixa até max_records relatos de uma semana e salva em um arquivo."""
    caminho = RAW_DIR / f"events_{start}_{end}.json"
    if caminho.exists():
        print(f"{start}-{end}: já existe, pulando...")
        return

    registros = []
    for skip in range(0, max_records, 1000):
        pagina = fetch_page(start, end, skip)
        registros.extend(pagina)
        if len(pagina) < 1000:
            break
        time.sleep(0.3)

    caminho.write_text(json.dumps(registros))
    print(f"{start}-{end}: {len(registros)} registros.")

if __name__ == "__main__":
    assert API_KEY, "Defina FDA_API_KEY no arquivo .env"
    for s, e in weeks(date(2024, 1, 1), date (2024, 12, 31)):
        collect_week(s, e)

