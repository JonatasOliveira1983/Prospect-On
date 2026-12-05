# -*- coding: utf-8 -*-
import sys
import os
from pathlib import Path
import json
import re

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.engine.obscura_client import ObscuraClient

obscura = ObscuraClient()
now_str = "2026-11-16"

CIDADES_ALVO = [
    'são paulo', 'sao paulo', 'santo andré', 'santo andre', 'são bernardo', 'sao bernardo', 
    'são caetano', 'sao caetano', 'diadema', 'mauá', 'maua', 'ribeirão pires', 'ribeirao pires', 
    'rio grande da serra', 'osasco', 'guarulhos', 'barueri', 'santana de parnaíba', 'santana de parnaiba',
    'cotia', 'taboão da serra', 'taboao da serra', 'embu das artes', 'carapicuíba', 'carapicuiba',
    'itapevi', 'mogi das cruzes', 'suzano', 'poá', 'poa', 'ferraz de vasconcelos', 'itapecerica',
    'franco da rocha', 'caieiras', 'cajamar', 'aruja', 'arujá', 'itaquaquecetuba', 'santos', 'cubatão', 
    'guarujá', 'campinas', 'jundiaí', 'jundiai', 'itatiba', 'sorocaba', 'valinhos', 'vinhedo'
]

print("OBSCURA STEALTH: Varrendo PNCP estritamente com DATA FUTURA (>= 16/11/2026)...")

novas_futuras = []
seen_ids = set()

# Termos focados
termos = ['pintura', 'pintura+predial', 'reforma+predial', 'pintura+fachada', 'impermeabilizacao']

for termo in termos:
    for page in range(1, 20):
        url = f"https://pncp.gov.br/api/search/?q={termo}&tipos_documento=edital&uf=sp&pagina={page}&tam_pagina=50"
        data = obscura.fetch_json(url)
        if not data or not isinstance(data, dict):
            continue
        items = data.get('items', [])
        if not items:
            break
            
        for it in items:
            it_id = it.get('numero_controle_pncp') or it.get('id')
            if not it_id or it_id in seen_ids:
                continue

            # Checar data fim recebimento de propostas ou data de abertura
            dt_fim = it.get('data_fim_recebimento_propostas') or it.get('data_abertura_proposta') or ""
            dt_prefix = dt_fim[:10]
            
            # FILTRO CRÍTICO: DEVE SER IGUAL OU POSTERIOR A HOJE (16/11/2026)
            if not dt_prefix or dt_prefix < now_str:
                continue
                
            mun = (it.get('municipio_nome') or '').lower()
            uf = (it.get('uf') or '').upper()
            if uf != 'SP':
                continue

            orgao = it.get('orgao_nome') or ''
            desc = it.get('description') or it.get('title') or ''
            info_comp = it.get('informacao_complementar') or ''
            full_text = f"{orgao} {desc} {info_comp} {mun}".lower()

            # Veto 1: Apenas comércio de tintas
            if re.search(r'aquisi[cç][aã]o de material|compra de tintas|fornecimento de tintas|solvente|pincel', desc.lower()) and not re.search(r'servi[cç]o|execu[cç][aã]o|obra|mão de obra', desc.lower()):
                continue

            # Veto 2: Não queremos telecom ou elétrica (Laya Veto)
            if re.search(r'telecom|fibra [oó]ptica|subesta[cç][aã]o|qgbt|cabeamento estruturado', full_text) and not ('fachada' in full_text or 'predial' in full_text or 'pintura' in full_text):
                continue

            # Veto 3: Deve ser serviço de pintura
            if not re.search(r'pintur|fachada', full_text):
                continue

            # Veto 4: Cidades Alvo (RMSP, Grande SP, ABC e polos vizinhos de SP)
            pertence = any(c in mun for c in CIDADES_ALVO) or any(c in full_text for c in CIDADES_ALVO)
            if not pertence:
                continue

            seen_ids.add(it_id)
            valor = it.get('valor_total_estimado') or 0.0

            novas_futuras.append({
                'id_pncp': it_id,
                'titulo': it.get('title'),
                'numero_edital': it.get('numero'),
                'ano': it.get('ano'),
                'orgao': orgao,
                'municipio': it.get('municipio_nome'),
                'objeto': desc,
                'valor_estimado': valor,
                'modalidade': it.get('modalidade_licitacao_nome'),
                'data_disputa': dt_fim,
                'link_pncp': f"https://pncp.gov.br/app/editais/{it_id}",
                'link_origem': it.get('link_sistema_origem') or it.get('item_url')
            })

            if len(novas_futuras) >= 10:
                break
        if len(novas_futuras) >= 10:
            break
    if len(novas_futuras) >= 10:
        break

print(f"Total de novas licitações COM PRAZO FUTURO localizadas: {len(novas_futuras)}")
for idx, n in enumerate(novas_futuras, 1):
    val_str = f"R$ {n['valor_estimado']:,.2f}" if n['valor_estimado'] > 0 else "Valor a apurar"
    print(f"\n({idx}) {n['orgao']} | {n['municipio']} | Data: {n['data_disputa']}")
    print(f"    Objeto: {n['objeto'][:120]}")
    print(f"    Valor: {val_str} | PNCP: {n['id_pncp']}")
