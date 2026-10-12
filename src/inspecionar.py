import json

with open("data/raw/events_20240101_20240107.json") as f:
    dados = json.load(f)

print("Quantidade de relatos:", len(dados))
print(json.dumps(dados[0], indent=2)[:3000])

