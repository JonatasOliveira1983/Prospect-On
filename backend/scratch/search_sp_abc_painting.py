# -*- coding: utf-8 -*-
import sys
import os
from pathlib import Path

# Ajusta path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.engine.obscura_client import ObscuraClient
import json
import re

obscura = ObscuraClient()

CIDADES_ALVO = [
    'são paulo', 'sao paulo', 'santo andré', 'santo andre', 'são bernardo', 'sao bernardo', 
    'são caetano', 'sao caetano', 'diadema', 'mauá', 'maua', 'ribeirão pires', 'ribeirao pires', 
    'rio grande da serra', 'osasco', 'guarulhos', 'barueri', 'santana de parnaíba', 'santana de parnaiba',
    'cotia', 'taboão da serra', 'taboao da serra', 'embu das artes', 'carapicuíba', 'carapicuiba',
    'itapevi', 'mogi das cruzes', 'suzano', 'poá', 'poa', 'ferraz de vasconcelos', 'itapecerica',
    'franco da rocha', 'caieiras', 'cajamar', 'aruja', 'arujá', 'itaquaquecetuba', 'cubatão', 'santos'
]

print("Iniciando varredura com motor OBSCURA...")

resultados = []
seen_ids = set()

# Termos focados em serviços e obras de pintura
termos = ['pintura', 'pintura+predial', 'pintura+fachada', 'reforma+predial', 'conservacao+predial']

for termo in termos:
    for page in range(1, 8):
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
            
            mun = (it.get('municipio_nome') or '').lower()
            uf = (it.get('uf') or '').upper()
            if uf != 'SP':
                continue
            
            orgao = it.get('orgao_nome') or ''
            desc = it.get('description') or it.get('title') or ''
            info_comp = it.get('informacao_complementar') or ''
            
            full_text = f"{orgao} {desc} {info_comp} {mun}".lower()
            
            # Filtro 1: Deve conter menção a pintura ou acabamento de pintura
            if 'pintur' not in full_text and 'fachada' not in full_text:
                continue
            
            # Filtro 2: Veto de contaminação (Laya Auditor) - Se for puramente telecom ou elétrica
            if ('fibra óptica' in full_text or 'switch' in full_text or 'cabeamento estruturado' in full_text) and not ('pintur' in full_text):
                continue
                
            # Filtro 3: Deve ser de SP, Grande ABC ou Cidades Vizinhas
            match_cidade = any(c in mun for c in CIDADES_ALVO) or any(c in full_text for c in CIDADES_ALVO)
            if not match_cidade:
                continue

            # Filtro 4: Não queremos editais já cancelados
            if it.get('cancelado'):
                continue

            seen_ids.add(it_id)
            
            valor = it.get('valor_total_estimado') or 0.0
            disputa = it.get('data_fim_recebimento_propostas') or it.get('data_abertura_proposta') or it.get('data_publicacao_pncp')
            
            resultados.append({
                'id_pncp': it_id,
                'titulo': it.get('title'),
                'numero_edital': it.get('numero'),
                'ano': it.get('ano'),
                'orgao': orgao,
                'municipio': it.get('municipio_nome') or "São Paulo / RMSP",
                'objeto': desc,
                'valor_estimado': valor,
                'modalidade': it.get('modalidade_licitacao_nome') or "Pregão Eletrônico / Dispensa",
                'data_disputa': disputa,
                'situacao': it.get('situacao_nome') or "Em Andamento",
                'link_pncp': f"https://pncp.gov.br/app/editais/{it_id}",
                'link_origem': it.get('link_sistema_origem') or it.get('item_url')
            })

            if len(resultados) >= 15:
                break
        if len(resultados) >= 15:
            break
    if len(resultados) >= 15:
        break

print(f"Total de licitações qualificadas encontradas: {len(resultados)}")

# Salva resultado em JSON para uso
out_file = Path(__file__).resolve().parent / "licitacoes_pintura_sp_abc.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(resultados, f, ensure_ascii=False, indent=2)

for i, r in enumerate(resultados[:10], 1):
    val_str = f"R$ {r['valor_estimado']:,.2f}" if r['valor_estimado'] > 0 else "Valor Sigiloso / A apurar"
    print(f"\n[{i}] {r['orgao']} ({r['municipio']})")
    print(f"    Objeto: {r['objeto'][:140]}...")
    print(f"    Valor: {val_str} | Modalidade: {r['modalidade']}")
    print(f"    Disputa/Prazo: {r['data_disputa']} | PNCP: {r['id_pncp']}")
