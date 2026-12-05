# -*- coding: utf-8 -*-
import sys
import os
from pathlib import Path
import json
import re
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.engine.obscura_client import ObscuraClient

obscura = ObscuraClient()
now_dt = datetime(2026, 11, 16, 8, 8, 47)
now_str = "2026-11-16"

print(f"Buscando licitações ativas no PNCP a partir de {now_str}...", flush=True)

# Lista de palavras-chave
queries = [
    "pintura",
    "pintura+predial",
    "pintura+muro",
    "pintura+escola",
    "reforma+pintura",
    "fachada",
    "impermeabilizacao"
]

encontradas = []
seen_ids = set()

# IDs já conhecidos (as 5 auditadas)
ids_conhecidos = {
    "46377800000127-1-000602/2026",
    "01311145000140-1-000011/2026",
    "46377222000129-1-000402/2026",
    "prudente_fachada_07",
    "itatiba_edital"
}

for q in queries:
    print(f"Consultando query: {q}...", flush=True)
    for page in range(1, 15):
        url = f"https://pncp.gov.br/api/search/?q={q}&tipos_documento=edital&uf=sp&pagina={page}&tam_pagina=50"
        data = obscura.fetch_json(url)
        if not data or not isinstance(data, dict):
            continue
        items = data.get("items", [])
        if not items:
            break
            
        for it in items:
            it_id = it.get("numero_controle_pncp") or it.get("id")
            if not it_id or it_id in seen_ids or it_id in ids_conhecidos:
                continue

            # Verifica cancelamento
            if it.get("cancelado"):
                continue

            # Verifica datas
            dt_fim = it.get("data_fim_recebimento_propostas") or it.get("data_abertura_proposta") or ""
            dt_pub = it.get("data_publicacao_pncp") or ""
            
            # Se não tem dt_fim, usa outras datas se houver indicação
            dt_target = dt_fim or dt_pub
            if not dt_target:
                continue

            # Extrai data YYYY-MM-DD
            dt_clean = dt_target[:10]
            if dt_clean < now_str:
                continue # Já passou

            # Calcula dias restantes
            try:
                dt_obj = datetime.strptime(dt_clean, "%Y-%m-%d")
                dias_restantes = (dt_obj - now_dt).days
                if dias_restantes < 0:
                    continue
            except Exception:
                continue

            # Texto e filtros de pintura
            orgao = it.get("orgao_nome") or ""
            mun = it.get("municipio_nome") or ""
            desc = it.get("description") or it.get("title") or ""
            info_comp = it.get("informacao_complementar") or ""
            full_text = f"{orgao} {desc} {info_comp} {mun}".lower()

            # Veto de materiais puros (não queremos compras de latas avulsas)
            if re.search(r'aquisi[cç][aã]o de material|compra de tintas|aquisição de tintas|solvente|pincel', desc.lower()) and not re.search(r'servi[cç]o|execu[cç][aã]o|obra|mão de obra|predial', desc.lower()):
                continue

            # Veto de telecom/TI (Laya)
            if re.search(r'telecom|fibra [oó]ptica|subesta[cç][aã]o|cabeamento estruturado|switch', full_text) and not ('pintur' in full_text or 'fachada' in full_text):
                continue

            # Deve ser de pintura / fachada / conservação predial
            if not re.search(r'pintur|fachada', full_text):
                continue

            seen_ids.add(it_id)
            valor = it.get("valor_total_estimado") or 0.0

            item_dict = {
                "id_pncp": it_id,
                "orgao": orgao,
                "municipio": mun,
                "objeto": desc,
                "valor_estimado": valor,
                "modalidade": it.get("modalidade_licitacao_nome") or "Pregão Eletrônico",
                "data_disputa": dt_target,
                "dias_restantes": dias_restantes,
                "link_pncp": f"https://pncp.gov.br/app/editais/{it_id}",
                "portal": "Compras.gov.br" if "comprasnet" in str(it.get("link_sistema_origem")).lower() else "BEC-SP / Municipal"
            }
            encontradas.append(item_dict)
            print(f" -> Encontrada: {orgao} ({mun}) | Data: {dt_clean} ({dias_restantes} dias) | R$ {valor:,.2f}", flush=True)

            if len(encontradas) >= 12:
                break
        if len(encontradas) >= 12:
            break
    if len(encontradas) >= 12:
        break

print(f"\nTotal com data futura encontradas: {len(encontradas)}", flush=True)

out_json = Path(__file__).resolve().parent / "mais_5_licitacoes_futuras.json"
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(encontradas, f, ensure_ascii=False, indent=2)
