import subprocess
import json
import urllib.parse

OBSCURA = r"C:\Users\jonat\Desktop\Sistemas 2026\1 - BASE Technológica\tools\obscura\obscura.exe"

# Search specifically for "dispensa" and "pintura" or "cabeamento" in SP
queries = [
    ("dispensa pintura", "disp_pintura"),
    ("dispensa cabeamento", "disp_cabeamento"),
    ("dispensa manutencao predial", "disp_manut"),
    ("cabeamento estruturado", "cabeamento2"),
    ("reforma pintura", "reforma_pintura")
]

all_found = []

for q, tag in queries:
    q_enc = urllib.parse.quote(q)
    url = f"https://pncp.gov.br/api/search/?q={q_enc}&tipos_documento=edital&status=recebendo_proposta&uf=SP&pagina=1&tam_pagina=50"
    cmd = [OBSCURA, "fetch", url, "--dump", "original", "--stealth"]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        stdout = res.stdout.strip()
        idx = stdout.find('{"items":')
        if idx != -1:
            data = json.loads(stdout[idx:])
            for it in data.get("items", []):
                val = it.get("valor_total_estimado") or 0.0
                if 0 < val <= 100000:
                    all_found.append(it)
    except Exception as e:
        pass

print(f"Total encontrado < 100k em SP: {len(all_found)}")
with open("backend/scratch/under_100k_found.json", "w", encoding="utf-8") as f:
    json.dump(all_found, f, ensure_ascii=False, indent=2)

for it in all_found[:20]:
    print(f"[{it.get('municipio_nome')} | R$ {it.get('valor_total_estimado'):,.2f}] {it.get('modalidade_licitacao_nome')} - {it.get('orgao_nome')}")
    print(f"   Objeto: {it.get('description')[:120]}")
    print(f"   Controle: {it.get('numero_controle_pncp')} | Fim: {it.get('data_fim_vigencia')}")
    print("-" * 50)
