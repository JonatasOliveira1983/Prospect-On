# -*- coding: utf-8 -*-
import sys
import json
from pathlib import Path

base_dir = Path(__file__).resolve().parent.parent
if str(base_dir) not in sys.path:
    sys.path.insert(0, str(base_dir))

from src.engine.obscura_client import ObscuraClient

obscura = ObscuraClient()

matches = []

for mod in [6, 8]:
    for pag in range(1, 35):
        url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial=20261117&dataFinal=20261231&uf=SP&codigoModalidadeContratacao={mod}&pagina={pag}&tamanhoPagina=50"
        res = obscura.fetch_json(url)
        if not isinstance(res, dict):
            continue
        data = res.get("data", [])
        if not data:
            break
        
        for it in data:
            obj = (it.get("objetoCompra") or "").lower()
            dt_enc = it.get("dataEncerramentoProposta") or it.get("dataAberturaProposta") or ""
            
            if dt_enc <= "2026-11-16T19:00:00":
                continue
            
            # Buscando materiais de pintura ou materiais prediais
            if any(w in obj for w in ["tinta", "tintas", "verniz", "esmalte", "pincel", "rolo", "massa corrida", "material de pintura", "materiais para pintura", "materiais de constru"]):
                if not any(b in obj for b in ["veículo", "veiculo", "asfalto", "combustível", "pneu", "médic", "medic"]):
                    cnpj = it.get("orgaoEntidade", {}).get("cnpj")
                    seq = it.get("sequencialCompra")
                    ano = it.get("anoCompra")
                    id_pncp = f"{cnpj}-1-{seq:06d}/{ano}" if cnpj and seq and ano else ""
                    
                    matches.append({
                        "id_pncp": id_pncp,
                        "cnpj": cnpj,
                        "ano": ano,
                        "seq": seq,
                        "orgao": it.get("orgaoEntidade", {}).get("razaoSocial"),
                        "municipio": it.get("orgaoEntidade", {}).get("municipioNome"),
                        "objeto": it.get("objetoCompra"),
                        "dt_enc": dt_enc,
                        "valor": it.get("valorTotalEstimado"),
                        "modalidade": it.get("modalidadeNome")
                    })

print(f"Total encontrados: {len(matches)}")
for idx, m in enumerate(matches, 1):
    print(f"{idx}. [{m['dt_enc']}] {m['orgao'][:30]} | R$ {m['valor']} | {m['id_pncp']} | {m['objeto'][:60]}")
