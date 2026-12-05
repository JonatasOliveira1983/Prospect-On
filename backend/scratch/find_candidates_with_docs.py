import requests
import json
import time
import os
import pymupdf as fitz
from datetime import datetime

headers = {'User-Agent': 'Mozilla/5.0'}

# SP Metropolitan IBGE codes and city names
SP_CITIES = ['SÃO PAULO', 'SAO PAULO', 'SANTO ANDRÉ', 'SANTO ANDRE', 'SÃO BERNARDO DO CAMPO', 
             'SAO BERNARDO DO CAMPO', 'SÃO CAETANO DO SUL', 'SAO CAETANO DO SUL', 'DIADEMA', 
             'MAUÁ', 'MAUA', 'GUARULHOS', 'OSASCO', 'BARUERI', 'COTIA', 'SUZANO', 
             'MOGI DAS CRUZES', 'TABOÃO DA SERRA', 'TABOAO DA SERRA', 'EMBU DAS ARTES', 
             'ITAQUAQUECETUBA', 'POÁ', 'POA', 'SANTANA DE PARNAÍBA', 'SANTANA DE PARNAIBA']

print("=== BUSCA FORENSE DE EDITAIS COM ARQUIVOS OFICIAIS ===")
print(f"Data atual: 13/11/2026")

# Let's search live PNCP proposals with dataInicial=20261113
# We search modalidade 6 (Pregão) and modalidade 8 (Dispensa)
candidates = []

for mod in [8, 6]:
    for page in range(1, 10):
        url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial=20261113&dataFinal=20261231&uf=SP&codigoModalidadeContratacao={mod}&pagina={page}&tamanhoPagina=50"
        try:
            r = requests.get(url, headers=headers, timeout=15)
            if r.status_code == 200:
                data = r.json()
                items = data.get('data', [])
                if not items:
                    break
                for it in items:
                    cid = (it.get('unidadeOrgao', {}).get('municipioNome') or '').upper()
                    orgao = (it.get('orgaoEntidade', {}).get('razaoSocial') or '').upper()
                    obj = (it.get('objetoCompra') or '').lower()
                    val = float(it.get('valorTotalEstimado') or 0.0)
                    dt_fim = it.get('dataEncerramentoProposta') or it.get('dataAberturaProposta') or ''
                    
                    # Must be SP metro
                    is_sp = any(c in cid for c in SP_CITIES) or any(c in orgao for c in SP_CITIES)
                    if not is_sp:
                        continue
                        
                    # Filter out purely material purchases
                    if any(w in obj for w in ['aquisição de tintas', 'aquisicao de tinta', 'aquisição de cabos', 'aquisição de material', 'aquisição de papel', 'aquisição de combust']):
                        continue
                        
                    is_paint = any(w in obj for w in ['pintur', 'fachada'])
                    is_telecom = any(w in obj for w in ['telecom', 'cabeamento', 'eletric', 'elétric', 'rede de dados', 'rede lógica', 'infraestrutura de ti'])
                    is_predial = any(w in obj for w in ['manutenção predial', 'manutencao predial', 'conservação predial', 'conservacao predial'])
                    
                    if is_paint or is_telecom or is_predial:
                        candidates.append({
                            'cnpj': it.get('orgaoEntidade', {}).get('cnpj'),
                            'ano': it.get('anoCompra'),
                            'seq': it.get('sequencialCompra'),
                            'mod_id': mod,
                            'mod_nome': 'Dispensa' if mod == 8 else 'Pregão',
                            'cidade': cid,
                            'orgao': orgao,
                            'valor': val,
                            'dt_fim': dt_fim,
                            'obj': obj
                        })
                        print(f"Candidato: [{cid}] R$ {val:,.2f} | {obj[:80]}")
            else:
                break
        except Exception as e:
            print(f"Mod {mod} Pag {page} erro: {e}")
            break
        time.sleep(0.3)

print(f"\nTotal de candidatos pré-filtrados na Grande SP: {len(candidates)}")
with open('backend/scratch/real_candidates_with_docs.json', 'w', encoding='utf-8') as f:
    json.dump(candidates, f, ensure_ascii=False, indent=2)
