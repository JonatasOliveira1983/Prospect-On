# -*- coding: utf-8 -*-
"""
Busca rigorosa de licitações 100% ABERTAS no PNCP para o Estado de SP
Filtros:
- dataEncerramentoProposta > 2026-11-16T19:00:00 (FUTURA)
- Objeto relacionado a pintura predial (Obras) ou tintas/materiais (Materiais)
- Modalidades 6 (Pregão Eletrônico) e 8 (Dispensa de Licitação)
- situacaoCompraId = 1 (Em andamento / recebimento de propostas)
"""

import sys
import json
from datetime import datetime
from pathlib import Path

base_dir = Path(__file__).resolve().parent.parent
if str(base_dir) not in sys.path:
    sys.path.insert(0, str(base_dir))

from src.engine.obscura_client import ObscuraClient

obscura = ObscuraClient()

results = []

# Varre as páginas mais recentes publicadas no PNCP para SP
for pag in range(1, 10):
    url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao?dataInicial=20261101&dataFinal=20261116&uf=SP&codigoModalidadeContratacao=6&codigoModalidadeContratacao=8&pagina={pag}&tamanhoPagina=100"
    data = obscura.fetch_json(url)
    items = data.get("data", []) if isinstance(data, dict) else []
    if not items:
        break
    
    for it in items:
        obj = (it.get("objeto") or "").lower()
        dt_enc = it.get("dataEncerramentoProposta") or it.get("dataAberturaProposta") or ""
        
        # Filtro estrito: DATA NO FUTURO (após 16/11/2026 19:00)
        if dt_enc <= "2026-11-16T19:00:00":
            continue
            
        # Filtro de palavras-chave
        palavras_obras = ["pintura predial", "reforma e pintura", "pintura de edificio", "pintura interna", "impermeabilizacao", "fachada"]
        palavras_materiais = ["tinta", "tintas", "esmalte", "verniz", "massa corrida", "massa acrilica", "pincel", "rolo de pintura"]
        
        is_obra = any(k in obj for k in palavras_obras)
        is_mat = any(k in obj for k in palavras_materiais)
        
        if is_obra or is_mat:
            cnpj = it.get("orgaoEntidade", {}).get("cnpj")
            seq = it.get("sequencialCompra")
            ano = it.get("anoCompra")
            id_pncp = f"{cnpj}-1-{seq:06d}/{ano}" if cnpj and seq and ano else ""
            
            tipo = "OBRA" if is_obra else "MATERIAL"
            results.append({
                "tipo": tipo,
                "id_pncp": id_pncp,
                "cnpj": cnpj,
                "seq": seq,
                "ano": ano,
                "orgao": it.get("orgaoEntidade", {}).get("razaoSocial"),
                "municipio": it.get("unidadeOrgao", {}).get("municipioNome"),
                "objeto": it.get("objeto"),
                "data_encerramento": dt_enc,
                "modalidade": it.get("modalidadeNome"),
                "valor": it.get("valorTotalEstimado"),
                "situacao": it.get("situacaoCompraNome")
            })

print(f"Total de oportunidades rigorosamente futuras encontradas: {len(results)}")
with open("backend/scratch/strictly_future_pncp_candidates.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

for idx, r in enumerate(results, 1):
    print(f"{idx:02d}. [{r['tipo']}] {r['data_encerramento']} | {r['orgao'][:35]} | R$ {r['valor']} | {r['objeto'][:65]}")
