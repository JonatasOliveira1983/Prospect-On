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

print(f"Varrendo PNCP com perfil BASE FORTE a partir de {now_str}...", flush=True)

# ═════════════════════════════════════════════════════════════════════
# 1. BUSCA DE OBRAS / SERVIÇOS DE PINTURA (Filtro 350m² / Dispensas / Sem acervo)
# ═════════════════════════════════════════════════════════════════════
obras_candidatas = []
seen_ids_obras = set()

# IDs já utilizados anteriormente para garantir novidades
blacklist_obras = {
    "46377800000127-1-000602/2026", # SSP SP 40 BPMI
    "01311145000140-1-000011/2026", # Camara RGS
    "46377222000129-1-000402/2026", # SEFAZ SP
    "46377800000127-1-002652/2026"
}

termos_obras = [
    "pintura predial",
    "manutencao predial pintura",
    "servicos de pintura",
    "reforma e pintura",
    "pintura de muros",
    "pintura de salas"
]

for termo in termos_obras:
    q_url = termo.replace(" ", "+")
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
            if not it_id or it_id in seen_ids_obras or it_id in blacklist_obras:
                continue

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

            # Deve ser prestação de serviço / obra
            if not re.search(r'servi[cç]o.*pintur|pintur.*predial|reforma.*pintur|execu[cç][aã]o.*pintur|mão de obra.*pintur|pintura de muro|pintura de fachada', full_text):
                continue

            # Veto de materiais (aqui queremos obras)
            if re.search(r'aquisi[cç][aã]o de tintas|compra de tintas|fornecimento de material de pintura', desc.lower()) and not re.search(r'servi[cç]o|mão de obra|execu[cç][aã]o', desc.lower()):
                continue

            # Datas
            dt_fim = it.get("data_fim_recebimento_propostas") or it.get("data_abertura_proposta")
            dt_pub = it.get("data_publicacao_pncp") or ""

            dt_disputa = None
            if dt_fim and dt_fim[:10] >= now_str:
                dt_disputa = dt_fim
            elif dt_pub and dt_pub[:10] >= "2026-10-25":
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

            valor = it.get("valor_total_estimado") or 0.0

            # FILTRO BASE FORTE: Queremos obras de pequeno a médio porte (até R$ 350k ou dispensas até R$ 120k)
            # onde os 350m² ou dispensa de acervo se aplicam perfeitamente
            if valor > 500000.0:
                continue

            seen_ids_obras.add(it_id)
            obras_candidatas.append({
                "tipo": "OBRA_SERVICO",
                "id_pncp": it_id,
                "orgao": orgao,
                "municipio": mun,
                "objeto": desc,
                "valor_estimado": valor,
                "modalidade": it.get("modalidade_licitacao_nome") or "Dispensa Eletrônica / Pregão",
                "data_disputa": dt_disputa,
                "dias_restantes": dias_restantes,
                "link_pncp": f"https://pncp.gov.br/app/editais/{it_id}"
            })
            print(f" [OBRA] {orgao} ({mun}) | Disputa: {dt_disputa[:10]} ({dias_restantes} dias) | R$ {valor:,.2f}", flush=True)

            if len(obras_candidatas) >= 5:
                break
        if len(obras_candidatas) >= 5:
            break
    if len(obras_candidatas) >= 5:
        break

# ═════════════════════════════════════════════════════════════════════
# 2. BUSCA DE FORNECIMENTO / VENDA DE MATERIAIS DE PINTURA
# ═════════════════════════════════════════════════════════════════════
print("\nVarrendo editais de FORNECIMENTO / VENDA DE MATERIAIS DE PINTURA...", flush=True)
materiais_candidatas = []
seen_ids_mat = set()

termos_materiais = [
    "aquisicao de material de pintura",
    "aquisicao de tintas",
    "compra de tintas",
    "material de pintura",
    "tintas e vernizes",
    "fornecimento de tintas"
]

for termo in termos_materiais:
    q_url = termo.replace(" ", "+")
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
            if not it_id or it_id in seen_ids_mat:
                continue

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

            # Deve ser de aquisição / fornecimento de tintas e materiais de pintura
            if not re.search(r'aquisi[cç][aã]o.*pintur|compra.*tinta|fornecimento.*tinta|material de pintura|tinta.*esmalte|tinta.*acrílic|solvente|trincha|verniz', full_text):
                continue

            # Datas
            dt_fim = it.get("data_fim_recebimento_propostas") or it.get("data_abertura_proposta")
            dt_pub = it.get("data_publicacao_pncp") or ""

            dt_disputa = None
            if dt_fim and dt_fim[:10] >= now_str:
                dt_disputa = dt_fim
            elif dt_pub and dt_pub[:10] >= "2026-10-25":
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

            seen_ids_mat.add(it_id)
            valor = it.get("valor_total_estimado") or 0.0

            materiais_candidatas.append({
                "tipo": "VENDA_MATERIAIS",
                "id_pncp": it_id,
                "orgao": orgao,
                "municipio": mun,
                "objeto": desc,
                "valor_estimado": valor,
                "modalidade": it.get("modalidade_licitacao_nome") or "Pregão Eletrônico / Dispensa",
                "data_disputa": dt_disputa,
                "dias_restantes": dias_restantes,
                "link_pncp": f"https://pncp.gov.br/app/editais/{it_id}"
            })
            print(f" [MATERIAL] {orgao} ({mun}) | Disputa: {dt_disputa[:10]} ({dias_restantes} dias) | R$ {valor:,.2f}", flush=True)

            if len(materiais_candidatas) >= 5:
                break
        if len(materiais_candidatas) >= 5:
            break
    if len(materiais_candidatas) >= 5:
        break

total_final = {
    "obras": obras_candidatas,
    "materiais": materiais_candidatas
}

with open(Path(__file__).resolve().parent / "10_oportunidades_base_forte_vigentes.json", "w", encoding="utf-8") as f:
    json.dump(total_final, f, ensure_ascii=False, indent=2)

print(f"\nBusca finalizada! Obras: {len(obras_candidatas)} | Materiais: {len(materiais_candidatas)}", flush=True)
