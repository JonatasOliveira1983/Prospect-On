import urllib.request
import ssl
import json

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/plain, */*'
}

for pag in range(1, 15):
    url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial=20261111&dataFinal=20261231&uf=SP&codigoModalidadeContratacao=6&pagina={pag}&tamanhoPagina=50"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=10) as r:
            data = json.loads(r.read().decode('utf-8'))
            items = data.get("data", [])
            print(f"Pag {pag}: {len(items)} itens")
            if not items:
                break
            for it in items:
                obj = (it.get("objetoCompra") or "").lower()
                val = it.get("valorTotalEstimado") or 0
                fim = it.get("dataEncerramentoProposta") or ""
                mun = it.get("orgaoEntidade", {}).get("municipioNome") or ""
                org = it.get("orgaoEntidade", {}).get("razaoSocial") or ""
                pid = it.get("numeroControlePNCP")
                if any(k in obj for k in ['pintur', 'fachad', 'cabeament', 'rede l', 'fibra', 'elétric', 'eletric', 'telecom', 'predial']):
                    print(f"  FOUND: R$ {val:10,.2f} | Fim: {fim} | Mun: {mun} | Org: {org[:30]} | ID: {pid}")
                    print(f"         Obj: {obj[:70]}")
    except Exception as e:
        print(f"Erro pag {pag}: {e}")
        break
