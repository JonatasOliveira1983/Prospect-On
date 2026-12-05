import sys
from pathlib import Path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from src.utils.database import Database
from src.agents.hermes_bidding_agent import HermesBiddingAgent

db = Database()
hermes = HermesBiddingAgent()

telecom_ids = [
    "licitacao_pncp_metro_sp_telecom",
    "licitacao_pncp_prodam_sp_rede",
    "licitacao_pncp_tjsp_eletrica_telecom",
    "licitacao_pncp_usp_telecom_eletrica",
    "licitacao_pncp_hcfmusp_eletrica_telecom"
]

print("=" * 80)
print("AUDITORIA FINAL DAS 5 OPORTUNIDADES — SÃO PAULO / SP — TELECOM & ELÉTRICA")
print("=" * 80)

for lid in telecom_ids:
    lead = db.get_lead_by_id(lid)
    opp = hermes.analyze_opportunity(lead)
    vp = opp.get("vigencia_prazos", {})
    ef = opp.get("engenharia_financeira_tributos", {})
    ch = opp.get("condicoes_habilitacao", {})
    esc = opp.get("escopo_detalhado_projeto", {})
    par = opp.get("parecer_executivo_viabilidade", {})
    
    print(f"\nID: {lead['id']}")
    print(f"Órgão: {lead['name']}")
    print(f"Endereço / Cidade: {lead['address']}")
    print(f"Modalidade: {vp.get('modalidade_licitacao')}")
    print(f"Valor Estimado: {ef.get('valor_estimado_contrato')}")
    print(f"Status Prazo: {vp.get('status_prazo')}")
    print(f"Prazo Envio: {vp.get('prazo_envio_propostas')}")
    print(f"Prazo Impugnação: {vp.get('prazo_impugnacao')}")
    print(f"CLT / Mão de Obra: {ch.get('exigencia_clt_mao_de_obra')[:65]}...")
    print(f"Locais / Unidades em SP: {len(esc.get('unidades_beneficiadas', []))} unidades mapeadas")
    print(f"Recomendação Hermes: {par.get('recomendacao')} (Score: {par.get('score_viabilidade')}/100)")
