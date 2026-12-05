import sys
import os
import json
from datetime import datetime, timedelta
sys.path.append(os.path.abspath("backend"))

from src.engine.obscura_client import ObscuraClient

obscura = ObscuraClient()

dt_ini = "20261111"
dt_fim = "20261231"

all_found = []

for mod in [6, 8]: # 6=Pregão, 8=Dispensa
    for pag in [1, 2, 3, 4]:
        url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial={dt_ini}&dataFinal={dt_fim}&uf=SP&codigoModalidadeContratacao={mod}&pagina={pag}&tamanhoPagina=50"
        try:
            res = obscura.fetch_json(url)
            data = res.get("data", []) if isinstance(res, dict) else []
            print(f"Mod {mod} Pag {pag}: {len(data)} itens", flush=True)
            for it in data:
                all_found.append(it)
        except Exception as e:
            print(f"Erro mod {mod} pag {pag}: {e}", flush=True)

print(f"\nTotal coletado no PNCP Propostas Abertas: {len(all_found)}", flush=True)

candidates = []
for it in all_found:
    obj = (it.get("objetoCompra") or "").lower()
    orgao = (it.get("orgaoEntidade", {}).get("razaoSocial") or "").lower()
    mun = (it.get("orgaoEntidade", {}).get("municipioNome") or "").lower()
    
    # Check if related to our categories
    paint_match = any(w in obj for w in ["pintura", "fachada", "reforma", "alvenaria", "impermeabiliz"])
    telecom_match = any(w in obj for w in ["cabeamento", "rede lógica", "rede logica", "fibra", "cftv", "elétrica", "eletrica", "subestação", "telecom", "dados e voz", "circuito fechado"])
    
    if paint_match or telecom_match:
        # Check if NOT noisy items
        if not any(bad in obj for bad in ["veículo", "veiculo", "uniforme", "merenda", "médic", "medic", "combustível"]):
            candidates.append({
                "type": "pintura" if paint_match else "telecom_eletrica",
                "orgao": it.get("orgaoEntidade", {}).get("razaoSocial"),
                "municipio": it.get("orgaoEntidade", {}).get("municipioNome"),
                "cnpj": it.get("orgaoEntidade", {}).get("cnpj"),
                "ano": it.get("anoCompra"),
                "seq": it.get("sequencialCompra"),
                "num_controle": it.get("numeroControlePNCP"),
                "objeto": it.get("objetoCompra"),
                "modalidade": it.get("modalidadeNome"),
                "valor": it.get("valorTotalEstimado"),
                "fim_proposta": it.get("dataEncerramentoProposta"),
                "ini_proposta": it.get("dataAberturaProposta")
            })

print(f"\nTotal candidatos filtrados: {len(candidates)}", flush=True)
for i, c in enumerate(candidates):
    print(f"[{i+1}] ({c['type']}) {c['municipio']} | {c['orgao']} | R$ {c['valor']} | Fim: {c['fim_proposta']}\n    Obj: {c['objeto']}\n", flush=True)

with open("backend/scratch/pncp_live_candidates.json", "w", encoding="utf-8") as f:
    json.dump(candidates, f, ensure_ascii=False, indent=2)
