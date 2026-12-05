import sys
import os
import json
from datetime import datetime
sys.path.append(os.path.abspath("backend"))

from src.engine.obscura_client import ObscuraClient

obscura = ObscuraClient()

def search_pncp(keyword, uf="SP"):
    url = f"https://pncp.gov.br/api/search/?q={keyword}&tipos_documento=edital&uf={uf}&tam_pagina=25"
    res = obscura.fetch_json(url)
    items = res.get("items", []) if isinstance(res, dict) else []
    print(f"Query '{keyword}': total {len(items)} items", flush=True)
    valid = []
    for it in items:
        sit = it.get("situacao_nome") or ""
        fim = it.get("data_fim_recebimento_propostas") or ""
        orgao = it.get("orgao_nome") or ""
        municipio = it.get("municipio_nome") or ""
        obj = it.get("description") or it.get("title") or ""
        mod = it.get("modalidade_licitacao_nome") or ""
        num = it.get("numero_controle_pncp") or ""
        
        print(f" -> [{sit}] {orgao[:40]} | Fim: {fim} | Mod: {mod} | {obj[:60]}", flush=True)
        # Queremos apenas as que estão Divulgadas / Em disputa / Recebendo proposta e com fim > hoje
        if "divulgada" in sit.lower() or "receb" in sit.lower() or "abert" in sit.lower():
            valid.append(it)
    return valid

p = search_pncp("pintura predial")
t = search_pncp("cabeamento estruturado")
e = search_pncp("instalacoes eletricas")
