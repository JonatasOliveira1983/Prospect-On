import urllib.request
import json

try:
    url = "https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao?dataInicial=20241101&dataFinal=20241108&codigoModalidadeContratacao=6&pagina=1&tamanhoPagina=2"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode())
        items = data.get("data", [])
        if items:
            it = items[0]
            cnpj = it.get("orgaoEntidade", {}).get("cnpj")
            ano = it.get("anoCompra")
            seq = it.get("sequencialCompra")
            print(f"Sample PNCP item: CNPJ={cnpj}, Ano={ano}, Seq={seq}")
            print(f"Web URL: https://pncp.gov.br/app/editais/{cnpj}/{ano}/{seq}")
except Exception as e:
    print("Error:", e)
