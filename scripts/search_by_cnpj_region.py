import urllib.request
import json

# Target agency CNPJs in the micro-region
cnpjs = {
    "44444768000114": "Prefeitura Municipal de Avanhandava",
    "46599593000118": "Prefeitura Municipal de Penápolis",
    "49896798000108": "Câmara Municipal de Penápolis",
    "46223780000129": "DAEP - Depto Autônomo de Água e Esgoto de Penápolis",
    "44444750000112": "Prefeitura Municipal de Barbosa",
    "46151718000180": "Prefeitura Municipal de Birigui",
    "46231924000140": "Prefeitura Municipal de Promissão",
    "44444743000110": "Prefeitura Municipal de Glicério",
    "44444735000174": "Prefeitura Municipal de Alto Alegre"
}

print("Consultando contratações diretas nos CNPJs dos órgãos da região no PNCP...")

for cnpj, nome in cnpjs.items():
    # Consulta publicações do ano de 2026
    url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao?dataInicial=20260101&dataFinal=20261130&cnpjOrgao={cnpj}&pagina=1&tamanhoPagina=15"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            items = data.get('data', [])
            print(f"\n[{nome}] CNPJ {cnpj}: {len(items)} publicações em 2026")
            for it in items:
                obj = it.get('objetoCompra', '')
                mod = it.get('modalidadeNome', '')
                num = it.get('numeroCompra', '')
                val = it.get('valorTotalEstimado', 0)
                # Check for civil works, painting, maintenance
                kw_match = any(w in obj.lower() for w in ['pintur', 'reform', 'predial', 'engenharia', 'manuten', 'obra', 'servico', 'serviço'])
                if kw_match:
                    print(f"   -> [{mod} nº {num}] R$ {val:,.2f} | Objeto: {obj[:120]}")
    except Exception as e:
        # print(f"Erro {nome}: {e}")
        pass
