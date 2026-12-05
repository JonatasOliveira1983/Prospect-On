import urllib.request
import json
from datetime import datetime

# Modalities: 6 = Pregão Eletrônico, 8 = Concorrência Eletrônica
modalidades = [6, 8]
relevant_tenders = []

for mod in modalidades:
    for page in [1, 2]:
        url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao?dataInicial=20261101&dataFinal=20261110&codigoModalidadeContratacao={mod}&uf=SP&pagina={page}&tamanhoPagina=50"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                data = json.loads(r.read().decode())
                items = data.get("data", [])
                print(f"Mod {mod} Pag {page}: {len(items)} itens retornados.")
                for it in items:
                    obj = it.get("objetoCompra") or ""
                    fim_prop = it.get("dataFimRecebimentoPropostas")
                    link_origem = it.get("linkSistemaOrigem")
                    orgao = it.get("orgaoEntidade", {}).get("razaoSocial") or ""
                    cnpj = it.get("orgaoEntidade", {}).get("cnpj") or ""
                    ano = it.get("anoCompra")
                    seq = it.get("numeroSequencial")
                    num_edital = it.get("numeroEdital")
                    
                    # Filter for construction, painting, maintenance, restoration, waterproofing, building services
                    keywords = [
                        "pintura", "reforma", "fachada", "predial", "manutencao", 
                        "conservacao", "impermeabiliz", "instalacoes", "esquadrias", 
                        "alvenaria", "cobertura", "telhado", "reparo", "portao", "serralheria"
                    ]
                    matched = [k for k in keywords if k in obj.lower()]
                    
                    if matched:
                        relevant_tenders.append({
                            "orgao": orgao,
                            "cnpj": cnpj,
                            "ano": ano,
                            "seq": seq,
                            "num_edital": num_edital,
                            "objeto": obj,
                            "fim_proposta": fim_prop,
                            "link_origem": link_origem,
                            "matched": matched,
                            "modalidade_codigo": mod,
                            "modalidade_nome": it.get("modalidadeNome")
                        })
        except Exception as e:
            print(f"Erro na mod {mod} pag {page}: {e}")

print(f"\nTotal relevantes com serviços prediais/reforma/pintura: {len(relevant_tenders)}")
for t in relevant_tenders:
    print(f"[{t['matched']}] {t['orgao']} | Edital: {t['num_edital']} | Fim: {t['fim_proposta']}")
    print(f"   Objeto: {t['objeto'][:120]}")
    print(f"   Link: {t['link_origem']}")
