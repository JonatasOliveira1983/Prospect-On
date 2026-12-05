import urllib.request
import urllib.parse
import json
from datetime import datetime

today_iso = "2026-11-24"

print(f"Buscando oportunidades estritamente VIGENTES (recebimento de propostas >= {today_iso}) na microrregião...")

# Micro-region and regional hubs around Penápolis/Avanhandava:
# Penápolis, Avanhandava, Birigui, Araçatuba, Promissão, Lins, Barbosa, Glicério, Braúna, Alto Alegre, Marília, Bauru
cities = [
    "Penápolis", "Penapolis", "Avanhandava", "Birigui", "Araçatuba", "Aracatuba", 
    "Promissão", "Promissao", "Lins", "Barbosa", "Glicério", "Glicerio", "Braúna", "Brauna", 
    "Alto Alegre", "Coroados", "Guaiçara", "Getulina", "Clementina"
]

all_found = {}

# 1. Query search API
for query_term in ["pintura", "reforma", "manutencao predial", "predial", "escola", "fachada"]:
    for c in ["Penapolis", "Avanhandava", "Birigui", "Aracatuba", "Lins", "Promissao", "Glicerio", "Brauna"]:
        q = f"{query_term} {c}"
        url = f"https://pncp.gov.br/api/search/?q={urllib.parse.quote(q)}&tipos_documento=edital&uf=sp&tam_pagina=20&pagina=1"
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=8) as r:
                d = json.loads(r.read().decode('utf-8'))
                for it in d.get('items', []):
                    fim = it.get('data_fim_recebimento_propostas') or ''
                    pub = it.get('data_publicacao_pncp') or ''
                    pncp_id = it.get('numero_controle_pncp') or it.get('id')
                    
                    if not pncp_id or pncp_id in all_found:
                        continue
                    
                    obj = it.get('objeto') or it.get('description') or ''
                    mun = (it.get('municipio_nome') or '').strip()
                    orgao = (it.get('orgao_nome') or '').strip()
                    val = it.get('valor_global') or it.get('valor_total_estimado') or 0
                    mod = it.get('modalidade_licitacao_nome', '')
                    
                    # Date verification: must be open now (fim >= 2026-11-24) or published in last 20 days without end date
                    is_active = False
                    if fim:
                        if fim[:10] >= today_iso:
                            is_active = True
                    elif pub and pub[:10] >= "2026-11-01":
                        is_active = True
                    
                    # Check text contains any target city
                    text_blob = f"{mun} {orgao} {obj}".lower()
                    has_city = any(ct.lower() in text_blob for ct in cities)
                    has_painting = any(w in obj.lower() for w in ['pintur', 'reform', 'predial', 'fachada', 'alvenaria'])
                    
                    if is_active and has_city and has_painting:
                        all_found[pncp_id] = {
                            'municipio': mun,
                            'orgao': orgao,
                            'objeto': obj,
                            'valor': val,
                            'data_fim': fim,
                            'data_pub': pub,
                            'modalidade': mod,
                            'pncp': pncp_id,
                            'link': it.get('item_url', '')
                        }
        except Exception as e:
            pass

print(f"\nTotal de oportunidades VIGENTES encontradas: {len(all_found)}")

sorted_active = sorted(all_found.values(), key=lambda x: x.get('data_fim') or x.get('data_pub') or '', reverse=True)

for item in sorted_active:
    v = item['valor'] or 0
    print("-" * 75)
    print(f"[{item['municipio']}] {item['orgao']}")
    print(f"Data Fim Propostas: {item['data_fim']} | Data Pub: {item['data_pub'][:10]} | Modalidade: {item['modalidade']}")
    print(f"Valor: R$ {v:,.2f} | PNCP: {item['pncp']}")
    print(f"Objeto: {item['objeto'][:150]}...")
