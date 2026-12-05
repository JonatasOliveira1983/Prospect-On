import sys
import os
import json
import urllib.request
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/plain, */*'
}

GRANDE_SP_MUNICIPIOS = {
    'sao paulo', 'são paulo', 'guarulhos', 'sao bernardo do campo', 'são bernardo do campo',
    'santo andre', 'santo andré', 'osasco', 'sao caetano do sul', 'são caetano do sul',
    'diadema', 'maua', 'mauá', 'barueri', 'santana de parnaiba', 'santana de parnaíba',
    'cotia', 'taboao da serra', 'taboão da serra', 'embu das artes', 'itapecerica da serra',
    'mogi das cruzes', 'suzano', 'poa', 'poá', 'ferraz de vasconcelos', 'itaquaquecetuba',
    'ribeirao pires', 'ribeirão pires', 'rio grande da serra', 'carapicuiba', 'carapicuíba',
    'itapevi', 'jandira', 'franco da rocha', 'caieiras', 'cajamar', 'aruja', 'arujá',
    'atibaia', 'jundiai', 'jundiaí', 'santos', 'guaruja', 'guarujá', 'cubatao', 'cubatão',
    'santa branca', 'jacarei', 'jacareí', 'valinhos', 'vinhedo', 'campinas'
}

# Consultar /proposta sem filtro de modalidade para pegar todas as modalidades
found_pintura = []
for pag in range(1, 15):
    url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial=20261112&dataFinal=20261231&uf=SP&pagina={pag}&tamanhoPagina=100"
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, context=ctx, timeout=15) as r:
            res = json.loads(r.read().decode('utf-8'))
            items = res.get("data", [])
            if not items:
                break
            for it in items:
                obj = (it.get("objetoCompra") or "").lower()
                val = it.get("valorTotalEstimado") or 0
                fim = it.get("dataEncerramentoProposta") or ""
                mun = (it.get("orgaoEntidade", {}).get("municipioNome") or "").lower()
                org = (it.get("orgaoEntidade", {}).get("razaoSocial") or "").lower()
                pid = it.get("numeroControlePNCP")
                
                if not fim or fim[:10] <= "2026-11-12":
                    continue
                    
                is_sp = any(m in mun for m in GRANDE_SP_MUNICIPIOS) or any(m in org for m in GRANDE_SP_MUNICIPIOS)
                if any(k in org for k in ['tribunal', 'usp', 'secretaria', 'fundação', 'subprefeitura', 'pmesp', 'policia']):
                    is_sp = True
                    
                if not is_sp:
                    continue
                    
                if any(k in obj for k in ['pintur', 'fachad']):
                    found_pintura.append({
                        "val": val,
                        "fim": fim,
                        "mun": mun or "São Paulo",
                        "org": it.get("orgaoEntidade", {}).get("razaoSocial"),
                        "id": pid,
                        "obj": it.get("objetoCompra")
                    })
    except Exception as e:
        print(f"Erro pag {pag}: {e}")
        break

print(f"Total Pintura encontrados no PNCP: {len(found_pintura)}")
for p in found_pintura:
    print(f"  R$ {p['val']:11,.2f} | Fim: {p['fim']} | {p['mun']} | {p['org'][:35]} | ID: {p['id']}")
    print(f"     Obj: {p['obj'][:75]}")

with open("backend/scratch/all_pintura_live.json", "w", encoding="utf-8") as f:
    json.dump(found_pintura, f, ensure_ascii=False, indent=2)
