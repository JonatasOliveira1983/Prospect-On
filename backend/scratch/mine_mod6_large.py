import sys
import os
import json
import time

sys.path.append(os.path.abspath("backend"))
from src.engine.obscura_client import ObscuraClient

obscura = ObscuraClient()

GRANDE_SP_MUNICIPIOS = {
    'sao paulo', 'são paulo', 'guarulhos', 'sao bernardo do campo', 'são bernardo do campo',
    'santo andre', 'santo andré', 'osasco', 'sao caetano do sul', 'são caetano do sul',
    'diadema', 'maua', 'mauá', 'barueri', 'santana de parnaiba', 'santana de parnaíba',
    'cotia', 'taboao da serra', 'taboão da serra', 'embu das artes', 'itapecerica da serra',
    'mogi das cruzes', 'suzano', 'poa', 'poá', 'ferraz de vasconcelos', 'itaquaquecetuba',
    'ribeirao pires', 'ribeirão pires', 'rio grande da serra', 'carapicuiba', 'carapicuíba',
    'itapevi', 'jandira', 'franco da rocha', 'caieiras', 'cajamar', 'aruja', 'arujá',
    'atibaia', 'jundiai', 'jundiaí', 'santos', 'guaruja', 'guarujá', 'cubatao', 'cubatão',
    'santa branca', 'jacarei', 'jacareí'
}

dt_ini = "20261111"
dt_fim = "20261231"

matches_over500k = []

for pag in range(1, 20):
    url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/proposta?dataInicial={dt_ini}&dataFinal={dt_fim}&uf=SP&codigoModalidadeContratacao=6&pagina={pag}&tamanhoPagina=50"
    for attempt in range(3):
        try:
            res = obscura.fetch_json(url)
            data = res.get("data", []) if isinstance(res, dict) else []
            print(f"Mod 6 Pag {pag}: {len(data)} itens", flush=True)
            if not data:
                break
            for it in data:
                obj = (it.get("objetoCompra") or "").lower()
                val = it.get("valorTotalEstimado") or 0
                fim = it.get("dataEncerramentoProposta") or ""
                mun = (it.get("orgaoEntidade", {}).get("municipioNome") or "").lower()
                org = (it.get("orgaoEntidade", {}).get("razaoSocial") or "").lower()
                
                # Check strictly future
                if not fim or fim[:10] <= "2026-11-12":
                    continue
                    
                is_sp = any(m in mun for m in GRANDE_SP_MUNICIPIOS) or any(m in org for m in GRANDE_SP_MUNICIPIOS)
                if any(k in org for k in ['tribunal', 'usp', 'secretaria', 'fundação', 'subprefeitura', 'pmesp', 'policia', 'camara municipal de sao paulo', 'prefeitura de sao paulo']):
                    is_sp = True
                    
                if not is_sp:
                    continue
                    
                if val >= 450000:
                    matches_over500k.append({
                        "val": val,
                        "fim": fim,
                        "mun": it.get("orgaoEntidade", {}).get("municipioNome") or "São Paulo",
                        "org": it.get("orgaoEntidade", {}).get("razaoSocial"),
                        "id": it.get("numeroControlePNCP"),
                        "obj": it.get("objetoCompra")
                    })
            break
        except Exception as e:
            print(f"Erro Pag {pag} tentativa {attempt+1}: {e}", flush=True)
            time.sleep(2)

print(f"\nTotal achados > 450k em SP: {len(matches_over500k)}")
for m in matches_over500k:
    print(f"  R$ {m['val']:11,.2f} | Fim: {m['fim']} | Mun: {m['mun']} | ID: {m['id']}")
    print(f"     Org: {m['org'][:40]} | Obj: {m['obj'][:70]}")

with open("backend/scratch/mod6_over500k_matches.json", "w", encoding="utf-8") as f:
    json.dump(matches_over500k, f, ensure_ascii=False, indent=2)
