import urllib.request
import urllib.parse
import json
import ssl
import time

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

today_iso = "2026-11-26"
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

# Test different queries for SP
queries = [
    "pintura SP",
    "pintura predial SP",
    "pintura predio",
    "pintura escola",
    "pintura reforma",
    "pintura unidade",
    "manutencao predial pintura",
    "pintura interna externa"
]

results = {}

for q in queries:
    url = f"https://pncp.gov.br/api/search/?q={urllib.parse.quote(q)}&tipos_documento=edital&ufs=SP&tam_pagina=100&pagina=1"
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
            data = json.loads(r.read().decode("utf-8"))
            items = data.get("items", [])
            print(f"Query '{q}': {len(items)} itens")
            for it in items:
                uf = (it.get("uf") or "").upper()
                if uf != "SP":
                    continue

                pncp_id = it.get("numero_controle_pncp") or it.get("id")
                if not pncp_id or pncp_id in results:
                    continue
                
                fim = it.get("data_fim_recebimento_propostas") or it.get("data_fim_vigencia") or ""
                if not fim or fim[:10] < today_iso:
                    continue
                
                obj = it.get("objeto") or it.get("description") or ""
                if "pintur" not in obj.lower():
                    continue
                
                val = it.get("valor_global") or it.get("valor_total_estimado") or 0
                if val and float(val) > 120000:
                    continue

                results[pncp_id] = {
                    "pncp_id": pncp_id,
                    "cnpj": it.get("orgao_cnpj"),
                    "ano": it.get("ano"),
                    "seq": it.get("numero_sequencial"),
                    "municipio": (it.get("municipio_nome") or "").strip(),
                    "uf": uf,
                    "orgao": (it.get("orgao_nome") or "").strip(),
                    "modalidade": it.get("modalidade_licitacao_nome"),
                    "valor": val,
                    "data_fim": fim,
                    "data_pub": it.get("data_publicacao_pncp") or "",
                    "objeto": obj
                }
    except Exception as e:
        print(f"Erro em '{q}': {e}")
    time.sleep(1.5)

print(f"\n=== TOTAL DE OPORTUNIDADES REAIS EM SP ABERTAS (>= {today_iso}, <= R$ 120k) ENCONTRADAS: {len(results)} ===")
for k, v in sorted(results.items(), key=lambda x: x[1].get("data_fim") or ""):
    val_str = f"R$ {float(v['valor']):,.2f}" if v["valor"] else "Sigiloso/Não inf."
    print("-" * 80)
    print(f"[{v['municipio']} - {v['uf']}] {v['orgao']}")
    print(f"Modalidade: {v['modalidade']} | Valor: {val_str}")
    print(f"Fim Propostas: {v['data_fim']} | PNCP: {v['pncp_id']}")
    print(f"CNPJ: {v['cnpj']} | Ano: {v['ano']} | Seq: {v['seq']}")
    print(f"Objeto: {v['objeto'][:220]}")
