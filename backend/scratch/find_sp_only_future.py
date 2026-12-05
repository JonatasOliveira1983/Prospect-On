# -*- coding: utf-8 -*-
import sys
import os
from pathlib import Path
import json
import re
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.engine.obscura_client import ObscuraClient

obscura = ObscuraClient()
now_dt = datetime(2026, 11, 16)
now_str = "2026-11-16"

queries = [
    "pintura predial",
    "pintura",
    "reforma predial",
    "manutencao predial",
    "recuperacao de fachada",
    "impermeabilizacao de lajes",
    "pintura de muros",
    "pintura escolar"
]

blacklist_ids = {
    "46377800000127-1-000602/2026", # SSP SP 40 BPMI
    "01311145000140-1-000011/2026", # Camara RGS
    "46377222000129-1-000402/2026", # SEFAZ SP
    "46377800000127-1-002652/2026"
}

encontradas_sp = []
seen_ids = set()

for q in queries:
    q_url = q.replace(" ", "+")
    for page in range(1, 15):
        url = f"https://pncp.gov.br/api/search/?q={q_url}&tipos_documento=edital&uf=sp&pagina={page}&tam_pagina=50"
        data = obscura.fetch_json(url)
        if not data or not isinstance(data, dict):
            continue
        items = data.get("items", [])
        if not items:
            break

        for it in items:
            it_id = it.get("numero_controle_pncp") or it.get("id")
            if not it_id or it_id in seen_ids or it_id in blacklist_ids:
                continue

            # FORÇAR UF == SP
            uf = (it.get("uf") or "").upper()
            if uf != "SP":
                continue

            if it.get("cancelado"):
                continue

            desc = it.get("description") or it.get("title") or ""
            orgao = it.get("orgao_nome") or ""
            mun = it.get("municipio_nome") or ""
            info = it.get("informacao_complementar") or ""
            full_text = f"{orgao} {desc} {info} {mun}".lower()

            # Veto de materiais
            if re.search(r'aquisi[cç][aã]o de material|compra de tintas|aquisição de tintas|fornecimento de material|solvente|pincel', desc.lower()) and not re.search(r'servi[cç]o|execu[cç][aã]o|obra|mão de obra|predial', desc.lower()):
                continue

            # Deve ser de pintura ou fachada
            if not re.search(r'pintur|fachada', full_text):
                continue

            # Veto telecom/TI puro
            if re.search(r'telecom|fibra [oó]ptica|switch|cabeamento estruturado', full_text) and not ('pintur' in full_text or 'fachada' in full_text):
                continue

            # Datas
            dt_fim = it.get("data_fim_recebimento_propostas") or it.get("data_abertura_proposta")
            dt_pub = it.get("data_publicacao_pncp") or ""

            dt_disputa = None
            if dt_fim and dt_fim[:10] >= now_str:
                dt_disputa = dt_fim
            elif dt_pub and dt_pub[:10] >= "2026-10-25":
                # Publicado recente em SP
                dt_pub_obj = datetime.strptime(dt_pub[:10], "%Y-%m-%d")
                dt_calc = dt_pub_obj + timedelta(days=15)
                if dt_calc >= now_dt:
                    dt_disputa = dt_calc.strftime("%Y-%m-%dT09:00:00")

            if not dt_disputa:
                continue

            dt_obj = datetime.strptime(dt_disputa[:10], "%Y-%m-%d")
            dias_restantes = (dt_obj - now_dt).days
            if dias_restantes < 0:
                continue

            seen_ids.add(it_id)
            valor = it.get("valor_total_estimado") or 0.0

            encontradas_sp.append({
                "id_pncp": it_id,
                "orgao": orgao,
                "municipio": mun,
                "objeto": desc,
                "valor_estimado": valor,
                "modalidade": it.get("modalidade_licitacao_nome") or "Pregão Eletrônico",
                "data_disputa": dt_disputa,
                "dias_restantes": dias_restantes,
                "link_pncp": f"https://pncp.gov.br/app/editais/{it_id}"
            })
            print(f" -> [SP] {orgao} ({mun}) | Disputa: {dt_disputa[:10]} ({dias_restantes} dias) | R$ {valor:,.2f}", flush=True)

            if len(encontradas_sp) >= 10:
                break
        if len(encontradas_sp) >= 10:
            break
    if len(encontradas_sp) >= 10:
        break

print(f"\nTotal SP encontradas com data futura: {len(encontradas_sp)}", flush=True)
with open(Path(__file__).resolve().parent / "mais_5_sp_confirmadas.json", "w", encoding="utf-8") as f:
    json.dump(encontradas_sp, f, ensure_ascii=False, indent=2)
