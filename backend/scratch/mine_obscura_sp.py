import subprocess
import json
import os
import urllib.parse

OBSCURA = r"C:\Users\jonat\Desktop\Sistemas 2026\1 - BASE Technológica\tools\obscura\obscura.exe"

queries = [
    ("pintura", "pintura"),
    ("conservacao predial", "conservacao"),
    ("manutencao predial", "manutencao"),
    ("cabeamento estruturado", "cabeamento"),
    ("instalacao eletrica", "eletrica"),
    ("rede logica", "redelogica")
]

all_items = {}

for q_text, tag in queries:
    # URL encoded
    q_enc = urllib.parse.quote(q_text)
    # Search for recebendo_proposta, uf SP
    url = f"https://pncp.gov.br/api/search/?q={q_enc}&status=recebendo_proposta&uf=SP&pagina=1&tam_pagina=20"
    out_file = f"backend/scratch/obscura_{tag}.json"
    cmd = [OBSCURA, "fetch", url, "--dump", "original", "--stealth"]
    print(f"Fetching {q_text}...", flush=True)
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        # Parse output
        # obscure prints response to stdout
        stdout = res.stdout.strip()
        # Find json start
        start_idx = stdout.find('{')
        if start_idx != -1:
            data = json.loads(stdout[start_idx:])
            items = data.get("items", [])
            print(f"  -> Got {len(items)} items for {q_text}", flush=True)
            for it in items:
                num_controle = it.get("numeroControlePNCP")
                if num_controle and num_controle not in all_items:
                    all_items[num_controle] = it
        else:
            print(f"  -> No JSON found in output for {q_text}", flush=True)
    except Exception as e:
        print(f"  -> Error {q_text}: {e}", flush=True)

print(f"\nTotal unique items found across SP: {len(all_items)}", flush=True)
with open("backend/scratch/all_obscura_candidates.json", "w", encoding="utf-8") as f:
    json.dump(list(all_items.values()), f, ensure_ascii=False, indent=2)
