# -*- coding: utf-8 -*-
"""
Busca exaustiva em todas as páginas de /contratacoes/proposta para SP
Período: 17/11/2026 a 31/12/2026
Busca apenas compras públicas onde a data de encerramento da proposta é ESTRITAMENTE FUTURA.
"""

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
    for pag in range(1, 30):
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
            
            # Se for antes de agora, descarta
            if dt_enc <= "2026-11-16T19:00:00":
                continue
            
            # Palavras-chave amplas de pintura e materiais
            keywords = [
                "pintura", "tinta", "tintas", "verniz", "esmalte", "emassamento",
                "massa corrida", "massa acrílica", "massa acrilica", "pincel",
                "rolo de pintura", "material de pintura", "materiais para pintura",
                "materiais de construção", "materiais de construcao", "impermeabilização",
                "fachada", "alvenaria", "reforma predial", "manutenção predial"
            ]
            
            # Exclusões
            bad_keywords = [
                "veículo", "veiculo", "uniforme", "médic", "medic", "alimenta",
                "merenda", "meio-fio", "asfalto", "combustível", "pneu",
                "limpeza urbana", "software", "computador", "leite", "pão", "papelaria"
            ]
            
            if any(k in obj for k in keywords) and not any(b in obj for b in bad_keywords):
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

print(f"Total de itens estritamente futuros encontrados: {len(matches)}")
with open("backend/scratch/strictly_future_propostas_all.json", "w", encoding="utf-8") as f:
    json.dump(matches, f, ensure_ascii=False, indent=2)

for idx, m in enumerate(matches, 1):
    print(f"{idx:02d}. [{m['dt_enc']}] {m['orgao'][:35]} | R$ {m['valor']} | {m['objeto'][:65]}")
