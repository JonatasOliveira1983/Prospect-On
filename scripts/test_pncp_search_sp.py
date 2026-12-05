import urllib.request
import urllib.parse
import json

cities_interior = [
    "penápolis", "penapolis", "avanhandava", "birigui", "araçatuba", "aracatuba",
    "promissão", "promissao", "lins", "barbosa", "glicério", "glicerio", "braúna", "brauna",
    "alto alegre", "coroados", "guaiçara", "getulina", "luiziânia", "luiziania", "clementina",
    "marília", "marilia", "bauru", "tupã", "tupa", "andradina", "valparaíso", "valparaiso",
    "mirandópolis", "mirandopolis", "garça", "garca", "assis", "ourinhos",
    "são josé do rio preto", "rio preto", "catanduva", "votuporanga", "barretos", "colina",
    "olímpia", "olimpia", "bebedouro", "pradópolis", "pradopolis", "ribeirão preto", "ribeirao preto",
    "sertãozinho", "sertaozinho", "araraquara", "são carlos", "sao carlos", "jaú", "jau", "botucatu"
]

print("Buscando no PNCP contratações abertas em SP Interior...")

url = "https://pncp.gov.br/api/search/?q=pintura+predial&tipos_documento=edital&uf=sp&tam_pagina=50&pagina=1"

req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req, timeout=12) as r:
        d = json.loads(r.read().decode('utf-8'))
        items = d.get('items', [])
        print(f"Total retornados na busca 'pintura predial': {len(items)}")
        for it in items:
            fim = it.get('data_fim_recebimento_propostas') or ''
            pub = it.get('data_publicacao_pncp') or ''
            obj = it.get('objeto') or ''
            mun = it.get('municipio_nome') or ''
            org = it.get('orgao_nome') or ''
            val = it.get('valor_global') or 0
            print(f"[{mun}] Fim: {fim} | Pub: {pub[:10]} | R$ {val} | {obj[:80]}")
except Exception as e:
    print("Erro:", e)
