import urllib.request
import json
import time
from datetime import datetime

# Modalities: 6 = Pregão Eletrônico, 8 = Concorrência Eletrônica
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

tenders_found = []
# Let's search pages of publication from Nov 1 to Nov 10, 2026
for mod in [6, 8]:
    for page in range(1, 4):
        url = f"https://pncp.gov.br/api/consulta/v1/contratacoes/publicacao?dataInicial=20261101&dataFinal=20261110&codigoModalidadeContratacao={mod}&uf=SP&pagina={page}&tamanhoPagina=50"
        print(f"Buscando Mod {mod} Pag {page}...")
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=12) as r:
                data = json.loads(r.read().decode())
                items = data.get("data", [])
                for it in items:
                    obj = (it.get("objetoCompra") or "").strip()
                    orgao = it.get("orgaoEntidade", {}).get("razaoSocial") or ""
                    cnpj = it.get("orgaoEntidade", {}).get("cnpj") or ""
                    ano = it.get("anoCompra")
                    seq = it.get("numeroSequencial")
                    link_origem = it.get("linkSistemaOrigem")
                    modalidade_nome = it.get("modalidadeNome")
                    
                    # Keywords:
                    kw = ["pintura", "reforma", "fachada", "predial", "manuten", "conserva", "alvenaria", "telhado", "impermeabiliz", "engenharia", "eletric", "civil"]
                    matched = [k for k in kw if k in obj.lower()]
                    if matched and cnpj and ano and seq:
                        tenders_found.append({
                            "orgao": orgao,
                            "cnpj": cnpj,
                            "ano": ano,
                            "seq": seq,
                            "objeto": obj,
                            "link_origem": link_origem,
                            "modalidade_nome": modalidade_nome,
                            "matched": matched
                        })
        except Exception as e:
            print(f"Erro: {e}")
        time.sleep(1.5)

print(f"\nTotal pré-selecionados: {len(tenders_found)}")

# Now for each, let's query its detail to check exact dataFimRecebimentoPropostas and ensure it's in the FUTURE (> 2026-11-17)
future_tenders = []
for t in tenders_found:
    detail_url = f"https://pncp.gov.br/api/pncp/v1/orgaos/{t['cnpj']}/compras/{t['ano']}/{t['seq']}"
    try:
        req = urllib.request.Request(detail_url, headers=headers)
        with urllib.request.urlopen(req, timeout=10) as r:
            det = json.loads(r.read().decode())
            data_fim = det.get("dataEncerramentoProposta") or det.get("dataFimRecebimentoPropostas")
            data_ini = det.get("dataAberturaProposta")
            num_processo = det.get("numeroProcesso") or det.get("numeroCompraDispensadaOuInexigivel") or f"{det.get('numeroCompra')}/{det.get('anoCompra')}"
            link_edital = det.get("linkSistemaOrigem") or f"https://pncp.gov.br/app/editais/{t['cnpj']}/{t['ano']}/{t['seq']}"
            valor_est = det.get("valorTotalEstimado")
            info_comp = det.get("informacaoComplementar") or ""
            
            print(f"-> {t['orgao'][:40]} | Fim: {data_fim} | Valor: {valor_est}")
            
            # Check if data_fim is in future
            if data_fim:
                # Compare with 2026-11-17
                if data_fim >= "2026-11-17":
                    t["data_fim_proposta"] = data_fim
                    t["data_abertura"] = data_ini
                    t["numero_processo"] = num_processo
                    t["link_edital"] = link_edital
                    t["valor_estimado"] = valor_est
                    t["info_complementar"] = info_comp
                    t["numero_controle_pncp"] = det.get("numeroControlePNCP")
                    future_tenders.append(t)
                    print(f"   [APROVADA - PRAZO FUTURO COM TEMPO HÁBIL] {data_fim}")
            else:
                # Some biddings have data_fim in dispute or open
                print(f"   [SEM DATA FIM EXPLICITA]")
    except Exception as e:
        print(f"   Erro no detalhe: {e}")
    time.sleep(1.2)
    if len(future_tenders) >= 15:
        break

print(f"\nTotal com prazo futuro aprovadas: {len(future_tenders)}")
with open("backend/scratch/approved_future_tenders.json", "w", encoding="utf-8") as f:
    json.dump(future_tenders, f, ensure_ascii=False, indent=2)
