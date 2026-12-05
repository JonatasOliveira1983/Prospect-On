import urllib.request
import urllib.parse
import json

queries = ["pintura", "reforma", "predial", "fachada", "impermeabilizacao", "manutencao predial"]
results = {}

for q in queries:
    q_enc = urllib.parse.quote(q)
    # Search proposals closing between 2026-11-18 and 2026-12-31 (gives plenty of time to participate, > 8 days ahead!)
    url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial=20261118&dataFinal=20261231&uf=SP&q={q_enc}&pagina=1&tamanhoPagina=15"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            d = json.loads(r.read().decode())
            total = d.get("totalRegistros", 0)
            items = d.get("data", [])
            print(f"Query '{q}': {total} registros encontrados (propostas encerram entre 18/11 e 31/12/2026)")
            results[q] = items
    except Exception as e:
        print(f"Error query '{q}': {e}")

# Inspect first few results from each query
for q, items in results.items():
    print(f"\n=== RESULTADOS PARA: {q} ===")
    for it in items[:3]:
        print(f"Órgão: {it.get('orgaoEntidade', {}).get('razaoSocial')}")
        print(f"Objeto: {it.get('objetoCompra')}")
        print(f"Encerramento Proposta: {it.get('dataEncerramentoProposta')}")
        print(f"CNPJ: {it.get('orgaoEntidade', {}).get('cnpj')} | Ano: {it.get('anoCompra')} | Seq: {it.get('numeroSequencial')} | Edital: {it.get('numeroEdital')}")
        print(f"Link: {it.get('linkSistemaOrigem')}")
