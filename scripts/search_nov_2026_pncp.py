import urllib.request
import urllib.parse
import json

cities_cluster = [
    "penapolis", "penápolis", "avanhandava", "birigui", "aracatuba", "araçatuba",
    "promissao", "promissão", "lins", "barbosa", "glicerio", "glicério", "brauna", "braúna",
    "alto alegre", "coroados", "guaiçara", "getulina", "luiziania", "luiziânia", "marilia", "marília",
    "bauru", "andradina", "valparaiso", "valparaíso", "mirandopolis", "mirandópolis", "tupa", "tupã"
]

print("Consultando contratações públicas de SP abertas em NOVEMBRO DE 2026...")

keywords = ["pintura", "reforma", "predial", "manutencao"]
found_sp = {}

for kw in keywords:
    encoded = urllib.parse.quote(kw)
    for pag in range(1, 5):
        url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao?dataInicial=20261101&dataFinal=20261130&uf=SP&palavraChave={encoded}&pagina={pag}&tamanhoPagina=50"
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=10) as r:
                data = json.loads(r.read().decode('utf-8'))
                items = data.get('data', [])
                for it in items:
                    seq = it.get('sequencialCompra')
                    cnpj = it.get('orgaoEntidade', {}).get('cnpj')
                    cid = f"{cnpj}-{seq}"
                    if cid in found_sp:
                        continue
                    
                    obj = it.get('objetoCompra') or ''
                    orgao = it.get('orgaoEntidade', {}).get('razaoSocial') or ''
                    mun = it.get('unidadeOrgao', {}).get('municipioNome') or ''
                    val = it.get('valorTotalEstimado') or 0
                    fim = it.get('dataFimRecebimentoProposta') or it.get('dataAberturaProposta') or ''
                    pub = it.get('dataPublicacaoPncp') or ''
                    mod = it.get('modalidadeNome') or ''
                    
                    text_blob = f"{mun} {orgao} {obj}".lower()
                    
                    # Filter for our cities or close region
                    matched_c = [c for c in cities_cluster if c in text_blob]
                    is_paint = any(w in obj.lower() for w in ['pintur', 'reform', 'predial', 'fachada', 'alvenaria', 'conserva'])
                    
                    if matched_c and is_paint:
                        found_sp[cid] = {
                            'matched_city': matched_c[0],
                            'municipio': mun,
                            'orgao': orgao,
                            'objeto': obj,
                            'valor': val,
                            'data_fim': fim,
                            'data_pub': pub,
                            'modalidade': mod,
                            'cnpj': cnpj,
                            'ano': it.get('anoCompra'),
                            'seq': seq,
                            'num': it.get('numeroCompra')
                        }
        except Exception as e:
            # print("Err:", e)
            pass

print(f"Total encontradas no interior paulista em Novembro 2026: {len(found_sp)}")

for k, v in found_sp.items():
    print("=" * 75)
    print(f"[{v['matched_city'].upper()} | {v['municipio']}] {v['orgao']}")
    print(f"Modalidade: {v['modalidade']} nº {v['num']} | Valor: R$ {v['valor']:,.2f}")
    print(f"DATA LIMITE / SESSÃO: {v['data_fim']} | Publicação: {v['data_pub'][:10]}")
    print(f"Objeto: {v['objeto'][:140]}...")
