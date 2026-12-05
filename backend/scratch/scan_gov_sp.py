import requests
import json
import time

headers = {'User-Agent': 'Mozilla/5.0'}

cnpj = "96291141000180"
ano = "2026"

print(f"Varrendo sequenciais de compras do Gov SP ({cnpj}/2026)...")

found_leads = []

# Let's check a range around 7400 to 7600
for seq in range(7450, 7550):
    url = f"https://pncp.gov.br/api/pncp/v1/orgaos/{cnpj}/compras/{ano}/{seq}"
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            it = r.json()
            obj = (it.get('objetoCompra') or '').lower()
            val = float(it.get('valorTotalEstimado') or 0.0)
            dt = it.get('dataEncerramentoProposta') or it.get('dataAberturaProposta') or ''
            cid = (it.get('unidadeOrgao', {}).get('municipioNome') or '').upper()
            
            # Check keywords
            kw_paint = any(w in obj for w in ['pintur', 'fachada'])
            kw_telecom = any(w in obj for w in ['cabeamento', 'telecom', 'elétric', 'eletric', 'rede de dados', 'rede lógica'])
            
            if kw_paint or kw_telecom:
                print(f"ACHOU Seq {seq}: [{cid}] R$ {val:,.2f} | Fim: {dt} | {obj[:80]}")
                found_leads.append(it)
        elif r.status_code == 404:
            pass
    except Exception as e:
        pass
    time.sleep(0.1)

print(f"\nTotal achado: {len(found_leads)}")
with open('backend/scratch/gov_sp_hits.json', 'w', encoding='utf-8') as f:
    json.dump(found_leads, f, ensure_ascii=False, indent=2)
