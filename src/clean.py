import json
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw")
OUT_DIR = Path("data/processed")
OUT_DIR.mkdir(parents=True, exist_ok=True)

def load_raw():
    """Lê todos os arquivos semanais e junta numa lista só"""
    registros = []
    for arquivo in sorted(RAW_DIR.glob("events_*.json")):
        with open(arquivo, encoding="utf-8") as f:
            registros.extend(json.load(f))
    print(f"{len(registros)} relatos carregados")
    return registros

def first(lista):
    """Devolve o primeiro item de uma lista, ou None"""
    return lista[0] if lista else None

def flatten(registros):
    """Transforma o JSON aninhado em 3 DataFrames"""
    relatos, medicamentos, reacoes = [], [], []

    for r in registros: 
        rid = r.get("safetyreportid")
        paciente = r.get("patient", {})

        relatos.append({
            "report_id": rid,
            "receive_date": r.get("receivedate"),
            "serious": r.get("serious"),
            "country": r.get("primarysourcecountry"),
            "sex": paciente.get("patientsex"),
            "age_value": paciente.get("patientonsetage"),
            "age_unit": paciente.get("patientonsetageunit"),
            "age_group": paciente.get("patientagegroup"),        
        })

        for d in paciente.get("drug", []):
            openfda = d.get("openfda", {})
            medicamentos.append({
                "report_id": rid,
                "drug_name": d.get("medicinalproduct"),
                "role": d.get("drugcharacterization"),
                "generic_name": first(openfda.get("generic_name")),
                "pharm_class": first(openfda.get("pharm_class_epc")),
                "active_substance": d.get("activesubstance", {}).get("activesubstancename"),
            })

        for x in paciente.get("reaction", []):
            reacoes.append({
                "report_id": rid,
                "reaction": x.get("reactionmeddrapt"),
            })

    return pd.DataFrame(relatos), pd.DataFrame(medicamentos), pd.DataFrame(reacoes)

if __name__ == "__main__":
    registros = load_raw()
    reports, drugs, reactions = flatten(registros)

    print("reports:", reports.shape)
    print("drugs:", drugs.shape)
    print("reactions:", reactions.shape)

    reports.to_parquet(OUT_DIR / "reports_raw.parquet", index=False)
    drugs.to_parquet(OUT_DIR / "drugs_raw.parquet", index=False)
    reactions.to_parquet(OUT_DIR / "reactions_raw.parquet", index=False)
