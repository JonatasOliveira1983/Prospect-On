import sys
import os
import json
from datetime import datetime

sys.path.append(os.path.abspath("backend"))
from src.engine.obscura_client import ObscuraClient

obscura = ObscuraClient()

dt_ini = "20261112"
dt_fim = "20261231"

all_items = []
seen_ids = set()

# Buscando Pregoes Eletronicos (mod 6) e Dispensas (mod 8)
for mod in [6, 8]:
    for pag in range(1, 25):
        url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial={dt_ini}&dataFinal={dt_fim}&uf=SP&codigoModalidadeContratacao={mod}&pagina={pag}&tamanhoPagina=50"
        try:
            res = obscura.fetch_json(url)
            data = res.get("data", []) if isinstance(res, dict) else []
            if not data:
                break
            print(f"Mod {mod} Pag {pag}: {len(data)} contratações", flush=True)
            for it in data:
                pid = it.get("numeroControlePNCP")
                if pid and pid not in seen_ids:
                    seen_ids.add(pid)
                    all_items.append(it)
        except Exception as e:
            print(f"Erro Mod {mod} Pag {pag}: {e}", flush=True)
            break

print(f"\nTotal coletado no PNCP: {len(all_items)}", flush=True)

with open("backend/scratch/pncp_expanded_pool.json", "w", encoding="utf-8") as f:
    json.dump(all_items, f, ensure_ascii=False)
