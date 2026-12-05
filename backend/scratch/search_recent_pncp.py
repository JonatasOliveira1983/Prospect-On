import requests
import json
import os
import time

headers = {'User-Agent': 'Mozilla/5.0'}

# Let's search publications in PNCP for SP
# Endpoint: /v1/contratacoes/publicacao?dataInicial=20261109&dataFinal=20261113&uf=SP&codigoModalidadeContratacao=...
# We can search with small page size to avoid timeouts
print("Consultando publicações recentes no PNCP (09/11 a 13/11/2026)...")

candidates = []

SP_METRO = ['SÃO PAULO', 'SAO PAULO', 'SANTO ANDRÉ', 'SANTO ANDRE', 'SÃO BERNARDO', 
            'SAO BERNARDO', 'SÃO CAETANO', 'SAO CAETANO', 'DIADEMA', 'MAUÁ', 'MAUA', 
            'GUARULHOS', 'OSASCO', 'BARUERI', 'COTIA', 'SUZANO', 'MOGI DAS CRUZES', 
            'TABOÃO', 'EMBU DAS ARTES', 'ITAQUAQUECETUBA', 'POÁ', 'SANTANA DE PARNAÍBA']

# Test modalities: 8 (Dispensa), 6 (Pregão)
for mod in [8, 6]:
    for page in range(1, 10):
        url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao?dataInicial=20261110&dataFinal=20261113&uf=SP&codigoModalidadeContratacao={mod}&pagina={page}&tamanhoPagina=20"
        try:
            r = requests.get(url, headers=headers, timeout=10)
            if r.status_code == 200:
                data = r.json()
                items = data.get('data', [])
                if not items:
                    break
                for it in items:
                    obj = (it.get('objetoCompra') or '').lower()
                    cid = (it.get('unidadeOrgao', {}).get('municipioNome') or '').upper()
                    orgao = (it.get('orgaoEntidade', {}).get('razaoSocial') or '').upper()
                    val = float(it.get('valorTotalEstimado') or 0.0)
                    
                    # Filter SP metro
                    if not (any(c in cid for c in SP_METRO) or any(c in orgao for c in SP_METRO)):
                        continue
                        
                    # Filter pure materials
                    if any(w in obj for w in ['aquisição de papel', 'aquisição de material de consumo', 'combustív', 'merenda', 'medicamento', 'pão', 'hortifruti', 'leite']):
                        continue
                        
                    is_paint = any(w in obj for w in ['pintur', 'fachada'])
                    is_telecom = any(w in obj for w in ['telecom', 'cabeamento', 'eletric', 'elétric', 'rede de dados', 'rede lógica', 'infraestrutura de ti', 'fibra'])
                    is_maint = any(w in obj for w in ['manutenção predial', 'conservação predial', 'serviços de engenharia', 'reforma predial'])
                    
                    if is_paint or is_telecom or is_maint:
                        candidates.append(it)
                        print(f"Mod {mod} | [{cid}] R$ {val:,.2f} | {it.get('numeroControlePNCP')} | {obj[:80]}")
            else:
                break
        except Exception as e:
            print(f"Mod {mod} pag {page} timeout/erro")
            break
        time.sleep(0.3)

print(f"\nTotal candidatos encontrados: {len(candidates)}")
with open('backend/scratch/recent_pncp_candidates.json', 'w', encoding='utf-8') as f:
    json.dump(candidates, f, ensure_ascii=False, indent=2)
