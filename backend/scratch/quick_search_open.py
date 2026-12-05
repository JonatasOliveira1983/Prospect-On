import urllib.request
import json
import ssl
from datetime import datetime, timedelta

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

today = datetime.now().strftime("%Y%m%d")
future = (datetime.now() + timedelta(days=45)).strftime("%Y%m%d")

print(f"Buscando propostas ativas entre {today} e {future}...", flush=True)

url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial={today}&dataFinal={future}&uf=SP&pagina=1&tamanhoPagina=20"
headers = {"User-Agent": "Mozilla/5.0"}
req = urllib.request.Request(url, headers=headers)
try:
    with urllib.request.urlopen(req, timeout=10, context=ctx) as res:
        data = json.loads(res.read().decode())
        total = data.get("totalRegistros", 0)
        print(f"Total registros encontrados no PNCP com propostas abertas: {total}", flush=True)
        items = data.get("data", [])
        for i, it in enumerate(items[:5]):
            print(f"[{i+1}] {it.get('objetoCompra')[:80]} | Órgão: {it.get('nomeRazaoSocialOrgao') or it.get('orgaoEntidade', {}).get('razaoSocial')} | Fim: {it.get('dataEncerramentoProposta')} | Mod: {it.get('modalidadeNome')}", flush=True)
except Exception as e:
    print(f"Erro: {e}", flush=True)
