import subprocess
import json
import urllib.parse
from datetime import datetime

today_str = "2026-11-24T00:00:00"

print("Varrendo todas as contratações do Estado de SP com encerramento >= 24/11/2026...")

# We search broad keywords for civil / painting / predial in SP
search_queries = [
    "pintura",
    "pintura predial",
    "reforma predial",
    "manutencao predial",
    "conservacao predial",
    "servicos comuns de engenharia",
    "reforma"
]

live_tenders = {}

for q in search_queries:
    encoded = urllib.parse.quote(q)
    for p in range(1, 6):
        url = f"https://pncp.gov.br/api/search/?q={encoded}&tipos_documento=edital&uf=sp&tam_pagina=50&pagina={p}"
        try:
            cmd = ["curl.exe", "-s", "--max-time", "12", url]
            res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
            if not res.stdout:
                continue
            data = json.loads(res.stdout)
            items = data.get("items", [])
            if not items:
                break
            
            for it in items:
                fim = it.get("data_fim_recebimento_propostas") or ""
                # Must be strictly >= today
                if not fim or fim < today_str:
                    continue
                
                cid = it.get("numero_controle_pncp") or it.get("id")
                if not cid or cid in live_tenders:
                    continue
                
                mun = (it.get("municipio_nome") or "").strip()
                org = (it.get("orgao_nome") or "").strip()
                obj = (it.get("objeto") or it.get("description") or "").strip()
                val = it.get("valor_global") or it.get("valor_total_estimado") or 0
                mod = it.get("modalidade_licitacao_nome", "")
                
                # Check if it has painting/reforma
                obj_l = obj.lower()
                is_relevant = any(w in obj_l for w in ['pintur', 'reform', 'predial', 'fachada', 'alvenaria', 'conserva', 'escola', 'posto'])
                
                if is_relevant:
                    live_tenders[cid] = {
                        "municipio": mun,
                        "orgao": org,
                        "objeto": obj,
                        "valor": val,
                        "data_fim": fim,
                        "modalidade": mod,
                        "pncp": cid,
                        "link": it.get("item_url", "")
                    }
        except Exception as e:
            pass

print(f"\nTOTAL DE LICITAÇÕES ABERTAS / VIGENTES EM SP: {len(live_tenders)}")

# Sort by date
sorted_live = sorted(live_tenders.values(), key=lambda x: x["data_fim"])

for idx, t in enumerate(sorted_live):
    v = t["valor"] or 0
    print("-" * 80)
    print(f"[{idx+1}] [{t['municipio']}] {t['orgao']}")
    print(f"    DATA LIMITE: {t['data_fim']} | {t['modalidade']} | Valor: R$ {v:,.2f}")
    print(f"    Objeto: {t['objeto'][:140]}...")
    print(f"    PNCP: {t['pncp']}")

with open("backend/scratch/live_sp_active_tenders.json", "w", encoding="utf-8") as f:
    json.dump(sorted_live, f, ensure_ascii=False, indent=2)
