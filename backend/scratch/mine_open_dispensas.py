import urllib.request
import json
from datetime import datetime, timedelta

today = datetime.now().strftime("%Y%m%d")
future = (datetime.now() + timedelta(days=20)).strftime("%Y%m%d")

# Código modalidade 8 = Dispensa de Licitação
url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial={today}&dataFinal={future}&codigoModalidadeContratacao=8&uf=SP&pagina=1&tamanhoPagina=50"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})

print(f"Buscando DISPENSAS ELETRÔNICAS COM LANCES ABERTOS no PNCP ({today} a {future})...")
try:
    with urllib.request.urlopen(req, timeout=15) as res:
        data = json.loads(res.read().decode())
        print(f"Total de Dispensas Abertas em SP: {data.get('totalRegistros')}")
        for it in data.get("data", [])[:15]:
            obj = it.get("objetoCompra", "")
            fim = it.get("dataEncerramentoProposta")
            val = it.get("valorTotalEstimado")
            orgao = it.get("nomeRazaoSocialOrgao")
            print(f"Fim: {fim} | R$ {val} | Org: {orgao} | Obj: {obj[:90]}")
except Exception as e:
    print(f"Erro: {e}")
