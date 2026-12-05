import urllib.request
import json

url = "https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao?dataInicial=20261101&dataFinal=20261110&codigoModalidadeContratacao=6&uf=SP&pagina=1&tamanhoPagina=5"
headers = {"User-Agent": "Mozilla/5.0"}
req = urllib.request.Request(url, headers=headers)
with urllib.request.urlopen(req, timeout=10) as r:
    d = json.loads(r.read().decode())
    item = d.get("data")[0]
    print("Item keys:", list(item.keys()))
    print("anoCompra:", item.get("anoCompra"))
    print("numeroSequencial:", item.get("numeroSequencial"))
    print("numeroControlePNCP:", item.get("numeroControlePNCP"))
