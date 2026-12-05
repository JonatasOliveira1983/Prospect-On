import sys
import os
import json

sys.path.append(os.path.abspath("backend"))
from src.engine.obscura_client import ObscuraClient

obs = ObscuraClient()

selected_ids = [
    # 5 DE PINTURA
    "63025530000104-1-002531/2025", # USP - Pintura Fachada
    "63025530000104-1-004510/2025", # USP - Pintura paredes, ferro, madeira
    "63025530000104-1-003635/2026", # USP - Pintura intumescente e predial
    "44413680000140-1-000022/2025", # COREN-SP - Revitalização e pintura fachada
    "46392114000125-1-000877/2025", # Sec. Mun. Educacao SP - Limpeza e fachada predial

    # 5 DE TELECOM & ELETRICA
    "46523239000147-1-000326/2025", # SBC - Cabeamento estruturado e elétrica
    "61924981000158-1-000087/2025", # IPEM-SP - Infra rede e cabeamento
    "96291141000180-1-007512/2026", # SAP-SP - Cabeamento estruturado
    "48031918000124-1-003805/2025", # UNESP - Instalação de ponto de rede lógica
    "00533003000190-1-000003/2024"  # SAMA Mauá - Fibra óptica e rede cabeada
]

detailed_leads = []

for cid in selected_ids:
    url = f"https://pncp.gov.br/api/search/?q={cid}&tipos_documento=edital"
    data = obs.fetch_json(url)
    items = data.get("items", []) if isinstance(data, dict) else []
    if not items:
        # Tenta buscar detalhe direto
        print(f"Não achou item para {cid}")
        continue
    it = items[0]
    
    orgao_cnpj = it.get("orgao_cnpj")
    ano = it.get("ano")
    seq = it.get("numero_sequencial")
    pncp_url = f"https://pncp.gov.br/app/editais/{orgao_cnpj}/{ano}/{seq}"
    
    detailed_leads.append({
        "id": cid,
        "numero_edital": it.get("numero"),
        "ano": ano,
        "orgao_nome": it.get("orgao_nome"),
        "unidade_nome": it.get("unidade_nome"),
        "municipio": it.get("municipio_nome"),
        "uf": it.get("uf"),
        "modalidade": it.get("modalidade_licitacao_nome"),
        "criterio_julgamento": it.get("criterio_julgamento_nome") or "Menor Preço",
        "modo_disputa": it.get("modo_disputa_nome") or "Aberto",
        "amparo_legal": it.get("amparo_legal_nome") or "Lei 14.133/2021",
        "valor_total_estimado": it.get("valor_total_estimado"),
        "objeto": it.get("description"),
        "informacao_complementar": it.get("informacao_complementar"),
        "data_publicacao": it.get("data_publicacao_pncp"),
        "data_inicio_propostas": it.get("data_inicio_recebimento_propostas"),
        "data_fim_propostas": it.get("data_fim_recebimento_propostas"),
        "pncp_url": pncp_url,
        "link_sistema_origem": it.get("link_sistema_origem")
    })

print(f"Sucesso ao extrair {len(detailed_leads)} leads detalhados.")
with open("backend/scratch/selected_10_leads.json", "w", encoding="utf-8") as f:
    json.dump(detailed_leads, f, indent=2, ensure_ascii=False)
