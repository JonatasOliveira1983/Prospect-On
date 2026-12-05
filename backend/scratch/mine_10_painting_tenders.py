# -*- coding: utf-8 -*-
import sys
import os
from pathlib import Path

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
    'franco da rocha', 'caieiras', 'cajamar', 'aruja', 'arujá', 'itaquaquecetuba', 'santos', 'cubatão', 'guarujá'
]

# Termos focados estritamente em SERVIÇOS de pintura e obras
termos_busca = [
    'serviços+de+pintura',
    'pintura+predial',
    'reforma+e+pintura',
    'pintura+fachada',
    'manutencao+predial+pintura',
    'pintura+escola',
    'pintura+unidade',
    'conservacao+predial+pintura'
]

print("OBSCURA STEALTH: Executando mineração cirúrgica no PNCP...")

candidatos = []
seen_ids = set()

for termo in termos_busca:
    for page in range(1, 15):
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

            # Veto 1: Se for apenas aquisição de material (comércio de tintas, pincéis, rolos)
            if re.search(r'aquisi[cç][aã]o de material|compra de tintas|fornecimento de material de pintura|balde de tinta|solvente|pincel|rolo de l[aã]|massa pl[aá]stica', desc.lower()) and not re.search(r'servi[cç]o|execu[cç][aã]o|prestação|obra|mão de obra', desc.lower()):
                continue

            # Veto 2: Não queremos telecom ou elétrica (Laya Veto)
            if re.search(r'telecom|fibra [oó]ptica|subesta[cç][aã]o|qgbt|cabeamento estruturado', full_text) and not ('fachada' in full_text or 'predial' in full_text or 'pintura' in full_text):
                continue

            # Veto 3: Deve ser explicitamente serviço ou obra de pintura
            if not re.search(r'servi[cç]o.*pintur|pintur.*predial|pintur.*fachada|reforma.*pintur|execu[cç][aã]o.*pintur|manuten[cç][aã]o.*pintur|revitaliza[cç][aã]o.*pintur|pintura interna|pintura externa|pintura de edif[ií]cio', full_text):
                continue

            # Veto 4: Deve ser de SP, Grande ABC ou Cidades Vizinhas
            pertence_regiao = any(c in mun for c in CIDADES_ALVO) or any(c in full_text for c in CIDADES_ALVO)
            if not pertence_regiao:
                continue

            # Veto 5: Não cancelado
            if it.get('cancelado'):
                continue

            seen_ids.add(it_id)

            valor = it.get('valor_total_estimado') or 0.0
            disputa = it.get('data_fim_recebimento_propostas') or it.get('data_abertura_proposta') or it.get('data_publicacao_pncp') or "Consulte Edital"
            
            candidatos.append({
                'id_pncp': it_id,
                'titulo': it.get('title') or "Edital de Licitação",
                'numero_edital': it.get('numero') or it.get('title'),
                'ano': it.get('ano') or 2026,
                'orgao': orgao,
                'municipio': it.get('municipio_nome') or "São Paulo / RMSP",
                'objeto': desc,
                'informacao_complementar': info_comp,
                'valor_estimado': valor,
                'modalidade': it.get('modalidade_licitacao_nome') or "Pregão Eletrônico / Dispensa",
                'data_disputa': disputa,
                'situacao': it.get('situacao_nome') or "Em Andamento",
                'link_pncp': f"https://pncp.gov.br/app/editais/{it_id}",
                'link_origem': it.get('link_sistema_origem') or it.get('item_url'),
                'portal_origem': "Compras.gov.br" if "comprasnet" in str(it.get('link_sistema_origem')).lower() else "BEC-SP / Municipal"
            })

            if len(candidatos) >= 20:
                break
        if len(candidatos) >= 20:
            break
    if len(candidatos) >= 20:
        break

print(f"Total de licitações legítimas de pintura encontradas: {len(candidatos)}")

# Salva resultado em JSON
out_file = Path(__file__).resolve().parent / "top10_licitacoes_pintura_sp_abc.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(candidatos, f, ensure_ascii=False, indent=2)

for i, r in enumerate(candidatos[:12], 1):
    val_str = f"R$ {r['valor_estimado']:,.2f}" if r['valor_estimado'] > 0 else "Valor a apurar / Sigiloso"
    print(f"\n[{i}] {r['orgao']} | {r['municipio']} | {r['modalidade']}")
    print(f"    Objeto: {r['objeto']}")
    print(f"    Valor: {val_str} | Disputa: {r['data_disputa']}")
    print(f"    Link PNCP: {r['link_pncp']}")
