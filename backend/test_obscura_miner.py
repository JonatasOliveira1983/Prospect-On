import subprocess
import json

obscura_bin = r"C:\Users\jonat\Desktop\Sistemas 2026\1 - BASE Technológica\tools\obscura\obscura.exe"

targeted_queries = [
    "pintura+osasco",
    "reforma+osasco",
    "manutencao+osasco",
    "pintura+santo+andre",
    "reforma+santo+andre",
    "pintura+sao+bernardo",
    "reforma+sao+bernardo",
    "pintura+sao+caetano",
    "pintura+atibaia",
    "reforma+atibaia",
    "hospital+pintura+sp",
    "hospital+reforma+sp",
    "escola+pintura+sp",
    "escola+reforma+sp",
]

found = []
seen_ids = set()

for q in targeted_queries:
    url = f"https://pncp.gov.br/api/search/?q={q}&tipos_documento=edital&uf=sp&tam_pagina=20"
    cmd = [obscura_bin, "fetch", url, "--dump", "original", "--stealth"]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        data = json.loads(res.stdout)
        for it in data.get("items", []):
            item_id = it.get("id") or it.get("numero_controle_pncp")
            if item_id in seen_ids:
                continue
            seen_ids.add(item_id)
            found.append(it)
    except Exception as e:
        pass

print(f"Total targeted PNCP tenders found: {len(found)}")
for r in found[:20]:
    mun = r.get("municipio_nome")
    org = r.get("orgao_nome")
    val = r.get("valor_total_estimado")
    desc = (r.get("description") or "")[:100]
    link = r.get("link_sistema_origem") or f"https://pncp.gov.br{r.get('item_url', '')}"
    print(f"[{mun}] {org} | R$ {val} | {desc} | {link}")
