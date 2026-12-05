import requests
import json
import time

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

sp_cities = ['SÃO PAULO', 'SAO PAULO', 'SANTO ANDRÉ', 'SANTO ANDRE', 'SÃO BERNARDO DO CAMPO', 'SAO BERNARDO DO CAMPO', 
             'SÃO CAETANO DO SUL', 'SAO CAETANO DO SUL', 'DIADEMA', 'MAUÁ', 'MAUA', 'GUARULHOS', 'OSASCO', 
             'BARUERI', 'COTIA', 'SUZANO', 'MOGI DAS CRUZES', 'TABOÃO DA SERRA', 'TABOAO DA SERRA', 'EMBU DAS ARTES', 
             'ITAQUAQUECETUBA', 'POÁ', 'POA', 'SANTANA DE PARNAÍBA', 'SANTANA DE PARNAIBA']

found = []

for page in range(1, 15):
    url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial=20261113&dataFinal=20261231&uf=SP&codigoModalidadeContratacao=6&pagina={page}&tamanhoPagina=50"
    try:
        r = requests.get(url, headers=headers, timeout=20)
        if r.status_code == 200:
            data = r.json()
            items = data.get('data', [])
            if not items:
                break
            for it in items:
                cidade = (it.get('unidadeOrgao', {}).get('municipioNome') or '').upper()
                orgao = (it.get('orgaoEntidade', {}).get('razaoSocial') or '').upper()
                obj = (it.get('objetoCompra') or '').lower()
                val = float(it.get('valorTotalEstimado') or 0.0)
                
                is_sp = any(c in cidade for c in sp_cities) or any(c in orgao for c in sp_cities)
                if not is_sp:
                    continue
                
                # Check keywords
                kw_paint = any(w in obj for w in ['pintur', 'fachada'])
                kw_telecom = any(w in obj for w in ['telecom', 'cabeamento', 'eletric', 'elétric', 'rede de dados', 'fibra', 'infraestrutura de rede', 'rede lógica'])
                kw_maint = any(w in obj for w in ['conservação predial', 'manutenção predial', 'reforma predial', 'serviços contínuos'])
                
                if (kw_paint or kw_telecom or kw_maint) and not any(w in obj for w in ['aquisição de tintas', 'fornecimento de tinta', 'aquisição de cabos', 'aquisição de material']):
                    found.append(it)
                    print(f"Page {page} MATCH: [{cidade}] R$ {val:,.2f} | {obj[:80]}")
        else:
            print(f"Page {page} returned {r.status_code}")
    except Exception as e:
        print(f"Page {page} error: {e}")
    time.sleep(0.5)

print(f"\nTotal matches found: {len(found)}")
with open('backend/scratch/live_pregoes_sp_metro.json', 'w', encoding='utf-8') as f:
    json.dump(found, f, ensure_ascii=False, indent=2)
