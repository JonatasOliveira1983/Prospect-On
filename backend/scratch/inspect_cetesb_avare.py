import urllib.request
import json

# Let's inspect CETESB Avaré
# Let's find its cnpj, ano, seq from the previous search
url = "https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao?dataInicial=20261101&dataFinal=20261110&codigoModalidadeContratacao=8&uf=SP&pagina=1&tamanhoPagina=50"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req) as r:
    data = json.loads(r.read().decode())
    for item in data.get("data", []):
        if "avare" in (item.get("objetoCompra") or "").lower() or "pintura" in (item.get("objetoCompra") or "").lower():
            cnpj = item.get("orgaoEntidade", {}).get("cnpj")
            ano = item.get("anoCompra")
            seq = item.get("numeroSequencial")
            print("Found tender:", cnpj, ano, seq)
            
            detail_url = f"https://pncp.gov.br/api/pncp/v1/orgaos/{cnpj}/compras/{ano}/{seq}"
            req2 = urllib.request.Request(detail_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req2) as r2:
                detail = json.loads(r2.read().decode())
                print("Detail keys:", list(detail.keys()))
                print("dataAberturaProposta:", detail.get("dataAberturaProposta"))
                print("dataEncerramentoProposta:", detail.get("dataEncerramentoProposta"))
                print("linkSistemaOrigem:", detail.get("linkSistemaOrigem"))
                print("numeroControlePNCP:", detail.get("numeroControlePNCP"))
                print("objetoCompra:", detail.get("objetoCompra"))
                print("informacaoComplementar:", detail.get("informacaoComplementar"))
                print("valorTotalEstimado:", detail.get("valorTotalEstimado"))
            
            # Check files / edital
            files_url = f"https://pncp.gov.br/api/pncp/v1/orgaos/{cnpj}/compras/{ano}/{seq}/arquivos"
            try:
                req3 = urllib.request.Request(files_url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req3) as r3:
                    files = json.loads(r3.read().decode())
                    print("Files:", [(f.get("titulo"), f.get("url")) for f in files])
            except Exception as e:
                print("Files error:", e)
            break
