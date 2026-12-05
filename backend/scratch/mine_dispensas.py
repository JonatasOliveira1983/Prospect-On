import subprocess
import json
import urllib.parse

OBSCURA = r"C:\Users\jonat\Desktop\Sistemas 2026\1 - BASE Technológica\tools\obscura\obscura.exe"

dispensa_queries = [
    "pintura",
    "manutencao predial",
    "eletrica",
    "cabeamento",
    "telecom"
]

results = []

for q in dispensa_queries:
    q_enc = urllib.parse.quote(q)
    # Search dispensas de licitação (modalidade 8 ou termo dispensa)
    url = f"https://pncp.gov.br/api/search/?q={q_enc}&tipos_documento=aviso&status=recebendo_proposta&uf=SP&pagina=1&tam_pagina=50"
    cmd = [OBSCURA, "fetch", url, "--dump", "original", "--stealth"]
    print(f"Buscando avisos de dispensa para '{q}'...", flush=True)
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        stdout = res.stdout.strip()
        idx = stdout.find('{"items":')
        if idx != -1:
            data = json.loads(stdout[idx:])
            items = data.get("items", [])
            print(f"  -> Retornou {len(items)} avisos", flush=True)
            for it in items:
                results.append(it)
    except Exception as e:
        print(f"  -> Erro: {e}", flush=True)

print(f"\nTotal de avisos de dispensa capturados: {len(results)}")
with open("backend/scratch/dispensas_sp_obscura.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
