import requests
import json
import time

headers = {'User-Agent': 'Mozilla/5.0'}

# Search on PNCP for contratacoes/proposta
# Since broad query times out, let's query specific dates or smaller pages
# Today is 2026-11-13. Valid future deadlines are between 2026-11-14 and 2026-12-15

print("Buscando dispensas e pregões abertos em SP...")

valid_leads = []

# Try multiple specific ranges or modalities
for mod, mod_name in [(8, "Dispensa"), (6, "Pregao")]:
    for page in range(1, 6):
        url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial=20261114&dataFinal=20261130&uf=SP&codigoModalidadeContratacao={mod}&pagina={page}&tamanhoPagina=30"
        try:
            r = requests.get(url, headers=headers, timeout=12)
            if r.status_code == 200:
                data = r.json()
                items = data.get('data', [])
                print(f"Mod {mod_name} Pag {page}: {len(items)} itens retornados (Total: {data.get('totalRegistros')})")
                for it in items:
                    obj = (it.get('objetoCompra') or '').lower()
                    cid = (it.get('unidadeOrgao', {}).get('municipioNome') or '').upper()
                    val = float(it.get('valorTotalEstimado') or 0.0)
                    dt = it.get('dataEncerramentoProposta') or it.get('dataAberturaProposta') or ''
                    
                    # Check SP metro
                    sp_cities = ['SÃO PAULO', 'SAO PAULO', 'SANTO ANDRÉ', 'SANTO ANDRE', 'SÃO BERNARDO', 
                                 'SÃO CAETANO', 'DIADEMA', 'MAUÁ', 'GUARULHOS', 'OSASCO', 'BARUERI', 
                                 'COTIA', 'SUZANO', 'MOGI DAS CRUZES', 'TABOÃO', 'EMBU DAS ARTES', 
                                 'ITAQUAQUECETUBA', 'POÁ', 'SANTANA DE PARNAÍBA']
                    if any(c in cid for c in sp_cities):
                        valid_leads.append(it)
                        print(f"  --> METRO: [{cid}] R$ {val:,.2f} | Fim: {dt} | {obj[:70]}")
            else:
                print(f"Mod {mod_name} Pag {page}: status {r.status_code}")
                break
        except Exception as e:
            print(f"Mod {mod_name} Pag {page} erro: {e}")
            break
        time.sleep(0.4)

print(f"\nTotal encontrados na Grande SP: {len(valid_leads)}")
with open('backend/scratch/live_metro_future.json', 'w', encoding='utf-8') as f:
    json.dump(valid_leads, f, ensure_ascii=False, indent=2)
