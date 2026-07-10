import json, os, urllib.request
from datetime import datetime, timezone, timedelta

TOKEN = os.environ["FOOTBALL_DATA_TOKEN"]
TZ_BR = timezone(timedelta(hours=-3))
amanha = (datetime.now(TZ_BR) + timedelta(days=1)).strftime("%Y-%m-%d")

url = f"https://api.football-data.org/v4/matches?dateFrom={amanha}&dateTo={amanha}"
req = urllib.request.Request(url, headers={"X-Auth-Token": TOKEN})
with urllib.request.urlopen(req, timeout=30) as r:
    payload = json.load(r)

matches = payload.get("matches", [])print("DATA CONSULTADA:", amanha)
print("STATUS API:", payload.get("resultSet", {}))
print("TOTAL DE JOGOS:", len(matches))

def nome(m, lado):
    return m.get(lado, {}).get("shortName") or m.get(lado, {}).get("name") or "Time"

def score_vitoria(m):
    comp = m.get("competition", {}).get("code", "")
    peso = {"BSA": 4, "PD": 4, "BL1": 4, "DED": 3, "CL": 5, "WC": 5}.get(comp, 1)
    return 58 + peso * 3

def score_gols(m):
    comp = m.get("competition", {}).get("code", "")
    peso = {"BSA": 2, "PD": 3, "BL1": 5, "DED": 5, "CL": 4, "WC": 3}.get(comp, 1)
    return 66 + peso * 3

vitorias, gols = [], []
for m in matches:
    casa, fora = nome(m, "homeTeam"), nome(m, "awayTeam")
    comp = m.get("competition", {}).get("name", "Competição")
    sv = min(score_vitoria(m), 82)
    sg = min(score_gols(m), 86)
    vitorias.append([
        f"{casa} vence {fora}",
        f"{comp} • sem odd automática",
        sv,
        "Pré-seleção estatística automática; confirmar forma, escalações e preço antes da entrada."
    ])
    gols.append([
        f"{casa} x {fora}",
        "+1,5 gols",
        sg,
        "Pré-seleção automática baseada no perfil da competição; confirmar contexto e escalações."
    ])

vitorias = sorted(vitorias, key=lambda x: x[2], reverse=True)[:5]
gols = sorted(gols, key=lambda x: x[2], reverse=True)[:5]

# A API gratuita usada nesta versão não entrega cartões/árbitro de forma suficiente.
cartoes = [
    ["Dados de cartões indisponíveis nesta fonte", "Não apostar automaticamente", 0,
     "Aguardar fonte confiável de cartões e árbitro; o app não inventará seleções."]
]

saida = {
    "atualizado_em": datetime.now(TZ_BR).strftime("%d/%m/%Y %H:%M"),
    "vitorias": vitorias,
    "gols": gols,
    "cartoes": cartoes
}

with open("dados.json", "w", encoding="utf-8") as f:
    json.dump(saida, f, ensure_ascii=False, indent=2)

print(f"Atualizado com {len(matches)} jogos encontrados.")
