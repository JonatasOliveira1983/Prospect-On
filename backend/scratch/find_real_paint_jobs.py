import subprocess
import json
import urllib.parse

OBSCURA = r"C:\Users\jonat\Desktop\Sistemas 2026\1 - BASE Technológica\tools\obscura\obscura.exe"

# Search for "serviço de pintura" and "serviços de pintura"
queries = [
    "serviço de pintura",
    "serviços de pintura",
    "pintura de prédios",
    "pintura interna e externa",
    "reforma e pintura"
]

all_items = {}

for q in queries:
    q_enc = urllib.parse.quote(q)
    url = f"https://pncp.gov.br/api/search/?q={q_enc}&tipos_documento=edital&status=recebendo_proposta&uf=SP&pagina=1&tam_pagina=50"
    cmd = [OBSCURA, "fetch", url, "--dump", "original", "--stealth"]
    print(f"Buscando '{q}' em SP...", flush=True)
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        stdout = res.stdout.strip()
        idx = stdout.find('{"items":')
        if idx != -1:
            data = json.loads(stdout[idx:])
            for it in data.get("items", []):
                ctrl = it.get("numero_controle_pncp")
                if ctrl and ctrl not in all_items:
                    all_items[ctrl] = it
    except Exception as e:
        print(f"Erro {q}: {e}")

print(f"\nTotal único de licitações com termos de pintura em SP: {len(all_items)}")

for ctrl, it in all_items.items():
    muni = it.get("municipio_nome")
    val = it.get("valor_total_estimado") or 0.0
    desc = it.get("description")
    fim = it.get("data_fim_vigencia")
    print(f"[{muni} | R$ {val:,.2f}] {it.get('modalidade_licitacao_nome')} - {it.get('orgao_nome')}")
    print(f"   Objeto: {desc[:150]}")
    print(f"   Controle: {ctrl} | Fim: {fim}")
    print("-" * 60)
