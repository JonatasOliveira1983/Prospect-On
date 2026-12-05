import sys
import json
from datetime import datetime
sys.path.insert(0, 'backend')
from src.engine.obscura_client import ObscuraClient

obs = ObscuraClient()
queries = ['reforma', 'pintura', 'predial', 'manutencao', 'obra', 'revitalizacao', 'conservacao']
active_tenders = []
seen = set()

for q in queries:
    url = f'https://pncp.gov.br/api/search/?q={q}&tipos_documento=edital&uf=sp&status=recebendo_proposta&ordenacao=-data_publicacao_pncp&tam_pagina=40'
    d = obs.fetch_json(url)
    items = d.get('items', []) if isinstance(d, dict) else []
    for it in items:
        cid = it.get('numero_controle_pncp') or it.get('id')
        if not cid or cid in seen:
            continue
        fim = it.get('data_fim_recebimento_propostas') or it.get('data_fim_vigencia') or ''
        if not fim:
            continue
        
        # Verifica se data fim é no futuro (novembro 2026 para frente)
        try:
            clean_fim = fim.split('.')[0].replace('Z', '')
            dt_fim = datetime.fromisoformat(clean_fim)
            # data atual de auditoria
            if dt_fim < datetime(2026, 11, 10):
                continue
        except Exception:
            continue

        seen.add(cid)
        active_tenders.append(it)

print(f"Total de licitações reais VIGENTES E ABERTAS em SP: {len(active_tenders)}")
for it in active_tenders[:15]:
    fim = it.get('data_fim_recebimento_propostas') or it.get('data_fim_vigencia')
    pub = it.get('data_publicacao_pncp', '')[:10]
    mod = it.get('modalidade_licitacao_nome')
    mun = it.get('municipio_nome')
    org = it.get('orgao_nome', '')[:35]
    desc = it.get('description', '')[:70]
    val = it.get('valor_total_estimado')
    print(f"PUB: {pub} | PRAZO: {fim} | {mod} | {mun} | R$ {val} | {org} | {desc}")
