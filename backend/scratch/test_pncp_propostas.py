import urllib.request
import json

# Search proposals open for reception:
# GET /api/consulta/v1/contratacoes/proposta
# Parameters: dataInicial, dataFinal, uf, codigoModalidadeContratacao, q
url = "https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial=20261110&dataFinal=20261231&uf=SP&pagina=1&tamanhoPagina=20"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
try:
    with urllib.request.urlopen(req, timeout=10) as r:
        d = json.loads(r.read().decode())
        print("Propostas abertas total:", d.get("totalRegistros"))
        for item in d.get("data", [])[:5]:
            print("---")
            print("Orgao:", item.get("orgaoEntidade", {}).get("razaoSocial"))
            print("Objeto:", item.get("objetoCompra"))
            print("Data encerramento proposta:", item.get("dataEncerramentoProposta") or item.get("dataFimRecebimentoPropostas"))
            print("Data abertura proposta:", item.get("dataAberturaProposta"))
            print("Link:", item.get("linkSistemaOrigem"))
            print("CNPJ:", item.get("orgaoEntidade", {}).get("cnpj"), "Ano:", item.get("anoCompra"), "Seq:", item.get("numeroSequencial"))
except Exception as e:
    print("Error:", e)
