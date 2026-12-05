# -*- coding: utf-8 -*-
import urllib.request
import json
import urllib.parse

def search_pncp(keyword):
    encoded = urllib.parse.quote(keyword)
    # dataInicial and dataFinal are mandatory for PNCP API
    url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao?dataInicial=20261001&dataFinal=20261130&uf=SP&palavraChave={encoded}&pagina=1&tamanhoPagina=5"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            items = data.get('data', [])
            print(f"=== Keyword '{keyword}': found {len(items)} items ===")
            for it in items[:3]:
                cnpj = it.get('orgaoEntidade', {}).get('cnpj')
                ano = it.get('anoCompra')
                seq = it.get('sequencialCompra')
                num = it.get('numeroCompra')
                obj = (it.get('objetoCompra') or '')[:90]
                print(f"  [{num}] CNPJ: {cnpj} | Ano: {ano} | Seq: {seq}")
                print(f"     Objeto: {obj}")
    except Exception as e:
        print(f"Keyword '{keyword}' error:", e)

if __name__ == "__main__":
    search_pncp("Martinopolis")
    search_pncp("Potim")
    search_pncp("Iaras")
    search_pncp("Guariba")
    search_pncp("Aguas de Sao Pedro")
