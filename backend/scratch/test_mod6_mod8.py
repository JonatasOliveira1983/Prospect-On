import urllib.request
import json

for mod in [6, 8]:
    url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial=20261118&dataFinal=20261231&codigoModalidadeContratacao={mod}&uf=SP&pagina=1&tamanhoPagina=20"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            d = json.loads(r.read().decode())
            print(f"Mod {mod} total: {d.get('totalRegistros')}")
            for item in d.get("data", [])[:5]:
                print(f"[{item.get('modalidadeNome')}] {item.get('orgaoEntidade', {}).get('razaoSocial')}")
                print(f"   Objeto: {item.get('objetoCompra')[:120]}")
                print(f"   Encerramento: {item.get('dataEncerramentoProposta')} | Disputa: {item.get('dataAberturaProposta')}")
                print(f"   Link Origem: {item.get('linkSistemaOrigem')}")
                cnpj = item.get('orgaoEntidade', {}).get('cnpj')
                ano = item.get('anoCompra')
                seq = item.get('numeroSequencial')
                print(f"   PNCP: https://pncp.gov.br/app/editais/{cnpj}/{ano}/{seq}")
    except Exception as e:
        print(f"Error mod {mod}: {e}")
