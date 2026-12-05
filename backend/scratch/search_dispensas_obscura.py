import subprocess
import json

obscura_bin = r"C:\Users\jonat\Desktop\Sistemas 2026\1 - BASE Technológica\tools\obscura\obscura.exe"

queries = [
    "pintura",
    "fachada",
    "cabeamento",
    "telecomunicacoes",
    "eletrica",
    "manutencao+predial",
    "conservacao+predial",
    "instalacoes+eletricas"
]

hits = []
seen = set()

SP_METRO = ['SÃO PAULO', 'SAO PAULO', 'SANTO ANDRÉ', 'SANTO ANDRE', 'SÃO BERNARDO', 
            'SAO BERNARDO', 'SÃO CAETANO', 'SAO CAETANO', 'DIADEMA', 'MAUÁ', 'MAUA', 
            'GUARULHOS', 'OSASCO', 'BARUERI', 'COTIA', 'SUZANO', 'MOGI DAS CRUZES', 
            'TABOÃO', 'EMBU DAS ARTES', 'ITAQUAQUECETUBA', 'POÁ', 'SANTANA DE PARNAÍBA',
            'RIO GRANDE DA SERRA', 'RIBEIRÃO PIRES', 'RIBEIRAO PIRES']

for q in queries:
    url = f"https://pncp.gov.br/api/search/?q={q}&tipos_documento=edital&uf=sp&status=recebendo_proposta&tam_pagina=25"
    cmd = [obscura_bin, "fetch", url, "--dump", "original", "--stealth"]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    try:
        data = json.loads(res.stdout)
        total = data.get("total", 0)
        print(f"Query '{q}': {total} registros recebendo proposta no estado de SP")
        for it in data.get("items", []):
            pid = it.get("numero_controle_pncp")
            if pid in seen:
                continue
            seen.add(pid)
            
            cid = (it.get("municipio_nome") or "").upper()
            org = (it.get("orgao_nome") or "").upper()
            val = float(it.get("valor_total_estimado") or 0.0)
            dt = it.get("data_fim_vigencia") or it.get("data_abertura_proposta") or ""
            desc = it.get("description", "")
            title = it.get("title", "")
            
            # Check SP metro
            is_metro = any(c in cid for c in SP_METRO) or any(c in org for c in SP_METRO)
            if not is_metro:
                continue
                
            print(f"   --> METRO [{cid}] R$ {val:,.2f} | Fim: {dt} | {pid} | {title} | {desc[:60]}")
            hits.append(it)
    except Exception as e:
        print(f"Erro na query {q}: {e}")

print(f"\nTotal de certames com propostas abertas na Grande SP: {len(hits)}")
with open("backend/scratch/real_active_obscura_metro.json", "w", encoding="utf-8") as f:
    json.dump(hits, f, ensure_ascii=False, indent=2)
