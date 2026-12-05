import subprocess
import json
import urllib.parse
import os

OBSCURA = r"C:\Users\jonat\Desktop\Sistemas 2026\1 - BASE Technológica\tools\obscura\obscura.exe"

CIDADES_ALVO = [
    "SÃO PAULO", "SAO PAULO", "SANTO ANDRÉ", "SANTO ANDRE", "SÃO BERNARDO DO CAMPO", "SAO BERNARDO DO CAMPO",
    "SÃO CAETANO DO SUL", "SAO CAETANO DO SUL", "DIADEMA", "MAUÁ", "MAUA", "RIBEIRÃO PIRES", "RIBEIRAO PIRES",
    "RIO GRANDE DA SERRA", "GUARULHOS", "OSASCO", "BARUERI", "CARAPICUÍBA", "CARAPICUIBA", "COTIA",
    "TABOÃO DA SERRA", "TABOAO DA SERRA", "EMBU DAS ARTES", "ITAPEVI", "SANTANA DE PARNAÍBA", "SANTANA DE PARNAIBA",
    "MOGI DAS CRUZES", "SUZANO", "POÁ", "POA", "FERRAZ DE VASCONCELOS", "ITAPECERICA DA SERRA", "CAIEIRAS",
    "FRANCO DA ROCHA", "CAJAMAR", "JUNDIAÍ", "JUNDIAI", "CAMPINAS", "SOROCABA", "SANTOS"
]

queries = [
    "pintura predial",
    "serviços de pintura",
    "serviço de pintura",
    "pintura interna",
    "pintura de fachada",
    "pintura alvenaria",
    "pintura de edifício",
    "manutenção e pintura predial"
]

found_opportunities = {}

for q in queries:
    q_enc = urllib.parse.quote(q)
    url = f"https://pncp.gov.br/api/search/?q={q_enc}&tipos_documento=edital&status=recebendo_proposta&uf=SP&pagina=1&tam_pagina=50"
    cmd = [OBSCURA, "fetch", url, "--dump", "original", "--stealth"]
    print(f"Buscando com Obscura: '{q}'...", flush=True)
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        stdout = res.stdout.strip()
        idx = stdout.find('{"items":')
        if idx != -1:
            data = json.loads(stdout[idx:])
            items = data.get("items", [])
            print(f"  -> Retornou {len(items)} editais", flush=True)
            for it in items:
                muni = (it.get("municipio_nome") or "").upper().strip()
                desc = (it.get("description") or "").upper()
                ctrl = it.get("numero_controle_pncp")
                val = it.get("valor_total_estimado") or 0.0
                
                # We want actual paint service, not just paint buckets/supplies
                # Exclude purely automotive, signage, or material supply
                is_pure_material = "AQUISIÇÃO DE MATERIAIS" in desc or "FORNECIMENTO DE TINTAS" in desc or "AQUISIÇÃO DE TINTA" in desc
                is_auto = "VEÍCULOS" in desc or "FROTA" in desc or "FUNILARIA" in desc
                
                if not is_pure_material and not is_auto and "PINTURA" in desc:
                    if ctrl not in found_opportunities:
                        found_opportunities[ctrl] = {
                            "controle": ctrl,
                            "orgao": it.get("orgao_nome"),
                            "municipio": it.get("municipio_nome"),
                            "uf": it.get("uf"),
                            "valor": val,
                            "objeto": it.get("description"),
                            "fim": it.get("data_fim_vigencia"),
                            "modalidade": it.get("modalidade_licitacao_nome"),
                            "link_pncp": f"https://pncp.gov.br/app/editais/{ctrl.replace('/', '/')}"
                        }
        else:
            print(f"  -> Sem JSON para '{q}'", flush=True)
    except Exception as e:
        print(f"  -> Erro na busca '{q}': {e}", flush=True)

print(f"\n=======================================================", flush=True)
print(f"TOTAL DE OPORTUNIDADES REAIS DE SERVIÇO DE PINTURA ENCONTRADAS EM SP: {len(found_opportunities)}", flush=True)

with open("backend/scratch/paint_services_sp.json", "w", encoding="utf-8") as f:
    json.dump(list(found_opportunities.values()), f, ensure_ascii=False, indent=2)

# Sort by municipality priority (Metro SP first) and value
for ctrl, it in found_opportunities.items():
    m_up = it["municipio"].upper() if it["municipio"] else ""
    is_metro = any(c in m_up for c in CIDADES_ALVO)
    tag = "★ GRANDE SP / CAPITAL" if is_metro else "OUTRO MUNICIPIO SP"
    print(f"[{tag} | {it['municipio']} | R$ {it['valor']:,.2f}] {it['modalidade']} - {it['orgao']}")
    print(f"   Objeto: {it['objeto'][:140]}")
    print(f"   Controle: {ctrl} | Disputa/Fim: {it['fim']}")
    print("-" * 65)
