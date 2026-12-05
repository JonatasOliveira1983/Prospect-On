import requests
import json
import time

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

ibge_codes = {
    'São Paulo': '3550308',
    'Guarulhos': '3518800',
    'São Bernardo do Campo': '3548708',
    'Santo André': '3547809',
    'Osasco': '3534401',
    'São Caetano do Sul': '3548807',
    'Diadema': '3513801',
    'Mauá': '3529401',
    'Barueri': '3505708'
}

# We can query /v1/contratacoes/proposta?dataFinal=20261231&codigoMunicipioIbge=...
results = {}

for city, ibge in ibge_codes.items():
    url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataFinal=20261231&codigoMunicipioIbge={ibge}&pagina=1&tamanhoPagina=50"
    try:
        r = requests.get(url, headers=headers, timeout=12)
        if r.status_code == 200:
            data = r.json()
            total = data.get('totalRegistros', 0)
            items = data.get('data', [])
            print(f"{city} (IBGE {ibge}): {total} contratações abertas")
            results[city] = items
        else:
            print(f"{city}: status {r.status_code}")
    except Exception as e:
        print(f"{city}: error {e}")
    time.sleep(0.5)

with open('backend/scratch/sp_metro_propostas.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print("Saved to backend/scratch/sp_metro_propostas.json")
