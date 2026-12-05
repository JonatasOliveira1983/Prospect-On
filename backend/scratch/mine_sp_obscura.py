import subprocess
import json
import urllib.parse
import os
import sys

OBSCURA = r"C:\Users\jonat\Desktop\Sistemas 2026\1 - BASE Technológica\tools\obscura\obscura.exe"

CIDADES_ALVO = [
    "SÃO PAULO", "SAO PAULO", "SANTO ANDRÉ", "SANTO ANDRE", "SÃO BERNARDO DO CAMPO", "SAO BERNARDO DO CAMPO",
    "SÃO CAETANO DO SUL", "SAO CAETANO DO SUL", "DIADEMA", "MAUÁ", "MAUA", "RIBEIRÃO PIRES", "RIBEIRAO PIRES",
    "RIO GRANDE DA SERRA", "GUARULHOS", "OSASCO", "BARUERI", "CARAPICUÍBA", "CARAPICUIBA", "COTIA",
    "TABOÃO DA SERRA", "TABOAO DA SERRA", "EMBU DAS ARTES", "ITAPEVI", "SANTANA DE PARNAÍBA", "SANTANA DE PARNAIBA",
    "MOGI DAS CRUZES", "SUZANO", "POÁ", "POA", "FERRAZ DE VASCONCELOS", "ITAPECERICA DA SERRA", "CAIEIRAS",
    "FRANCO DA ROCHA", "CAJAMAR", "JUNDIAÍ", "JUNDIAI", "CAMPINAS"
]

queries = [
    "pintura",
    "cabeamento",
    "rede lógica",
    "infraestrutura de rede",
    "telecomunicações",
    "conservação predial",
    "manutenção predial",
    "elétrica predial",
    "instalações elétricas"
]

results = {}

for q in queries:
    q_enc = urllib.parse.quote(q)
    # Search status recebendo_proposta, tipos_documento=edital, uf=SP
    url = f"https://pncp.gov.br/api/search/?q={q_enc}&tipos_documento=edital&status=recebendo_proposta&uf=SP&pagina=1&tam_pagina=50"
    cmd = [OBSCURA, "fetch", url, "--dump", "original", "--stealth"]
    print(f"Buscando '{q}' no PNCP...", flush=True)
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        stdout = res.stdout.strip()
        idx = stdout.find('{"items":')
        if idx != -1:
            data = json.loads(stdout[idx:])
            items = data.get("items", [])
            print(f"  -> {len(items)} itens retornados para '{q}'", flush=True)
            for it in items:
                muni = (it.get("municipio_nome") or "").upper().strip()
                orgao = (it.get("orgao_nome") or "").upper()
                desc = (it.get("description") or "").upper()
                ctrl = it.get("numero_controle_pncp")
                val = it.get("valor_total_estimado") or 0.0
                
                # Check if municipality in target list or organ is state/federal located in SP
                is_metro = any(c in muni for c in CIDADES_ALVO) or any(c in orgao for c in CIDADES_ALVO)
                if is_metro:
                    if ctrl not in results:
                        results[ctrl] = {
                            "controle": ctrl,
                            "objeto": it.get("description"),
                            "orgao": it.get("orgao_nome"),
                            "municipio": it.get("municipio_nome"),
                            "uf": it.get("uf"),
                            "valor": val,
                            "modalidade": it.get("modalidade_licitacao_nome"),
                            "vigencia_fim": it.get("data_fim_vigencia"),
                            "data_publicacao": it.get("data_publicacao_pncp"),
                            "item_url": it.get("item_url"),
                            "link_sistema": it.get("link_sistema_origem"),
                            "query_matched": q
                        }
        else:
            print(f"  -> Falha no JSON de '{q}'", flush=True)
    except Exception as e:
        print(f"  -> Erro ao buscar '{q}': {e}", flush=True)

print(f"\n=======================================================", flush=True)
print(f"TOTAL DE OPORTUNIDADES NA GRANDE SP / ABC / CAPITAL: {len(results)}", flush=True)

with open("backend/scratch/pncp_metro_active.json", "w", encoding="utf-8") as f:
    json.dump(list(results.values()), f, ensure_ascii=False, indent=2)

for ctrl, r in results.items():
    print(f"[{r['municipio']} | R$ {r['valor']:,.2f}] {r['modalidade']} - {r['orgao']}")
    print(f"   Objeto: {r['objeto'][:120]}...")
    print(f"   Controle: {ctrl} | Vigência Fim: {r['vigencia_fim']}")
    print("-" * 60)
