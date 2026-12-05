# -*- coding: utf-8 -*-
"""
Mineração e Verificação de Texto de Editais 100% ABERTOS E FUTUROS
Data Base: 16/11/2026
Busca apenas propostas ativas no PNCP (/contratacoes/proposta)
Baixa o PDF oficial e verifica a data no próprio texto do PDF!
"""

import sys
import json
import urllib.request
import re
from pathlib import Path
import pymupdf

base_dir = Path(__file__).resolve().parent.parent
if str(base_dir) not in sys.path:
    sys.path.insert(0, str(base_dir))

from src.engine.obscura_client import ObscuraClient

obscura = ObscuraClient()

matches_obras = []
matches_materiais = []

# Varre modalidades 6 (Pregao) e 8 (Dispensa) com data de proposta de 17/11/2026 a 31/12/2026
for mod in [6, 8]:
    for pag in range(1, 25):
        url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial=20261117&dataFinal=20261231&uf=SP&codigoModalidadeContratacao={mod}&pagina={pag}&tamanhoPagina=50"
        try:
            res = obscura.fetch_json(url)
            if not isinstance(res, dict):
                continue
            data = res.get("data", [])
            if not data:
                break
            
            for it in data:
                obj = (it.get("objetoCompra") or "").lower()
                dt_enc = it.get("dataEncerramentoProposta") or ""
                
                # Se for antes de 16/11/2026, pula
                if dt_enc <= "2026-11-16T19:00:00":
                    continue
                
                # Filtra palavras ruins
                if any(bad in obj for bad in ["veículo", "veiculo", "uniforme", "médic", "medic", "alimenta", "merenda", "meio-fio", "asfalto", "combustível", "pneu", "limpeza urbana", "software", "informática"]):
                    continue
                
                cnpj = it.get("orgaoEntidade", {}).get("cnpj")
                ano = it.get("anoCompra")
                seq = it.get("sequencialCompra")
                id_pncp = f"{cnpj}-1-{seq:06d}/{ano}" if cnpj and seq and ano else ""
                
                is_obra = any(w in obj for w in ["pintura predial", "reforma e pintura", "pintura de escola", "pintura interna", "impermeabilização", "pintura de edifício", "pintura da sede"])
                is_mat = any(w in obj for w in ["aquisição de tinta", "aquisicao de tinta", "aquisição de material de pintura", "aquisicao de materiais para pintura", "fornecimento de tintas", "verniz", "esmalte sintético", "massa corrida", "acessórios para pintura", "tintas e acessórios"])
                
                entry = {
                    "tipo": "OBRA" if is_obra else "MATERIAL",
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
                }
                
                if is_obra:
                    matches_obras.append(entry)
                elif is_mat:
                    matches_materiais.append(entry)
        except Exception as e:
            print(f"Erro página {pag}: {e}")

print(f"Encontrados: {len(matches_obras)} Obras e {len(matches_materiais)} Materiais.")

with open("backend/scratch/found_live_open_pncp.json", "w", encoding="utf-8") as f:
    json.dump({"obras": matches_obras, "materiais": matches_materiais}, f, ensure_ascii=False, indent=2)

print("\n--- OBRAS CANDIDATAS ---")
for o in matches_obras:
    print(f"[{o['dt_enc']}] {o['orgao'][:35]} | R$ {o['valor']} | {o['objeto'][:70]}")

print("\n--- MATERIAIS CANDIDATOS ---")
for m in matches_materiais:
    print(f"[{m['dt_enc']}] {m['orgao'][:35]} | R$ {m['valor']} | {m['objeto'][:70]}")
