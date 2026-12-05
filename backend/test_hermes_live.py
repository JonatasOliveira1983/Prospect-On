import sys
import os
sys.path.insert(0, os.path.abspath("backend"))

import sqlite3
from src.agents.hermes_bidding_agent import HermesBiddingAgent

conn = sqlite3.connect("backend/data/prospecton.db")
c = conn.cursor()
row = c.execute("SELECT id, name, address, link_fonte, justification, category, pilar FROM leads WHERE pilar = 'A' LIMIT 1").fetchone()
lead = {
    "id": row[0],
    "name": row[1],
    "address": row[2],
    "link_fonte": row[3],
    "justification": row[4],
    "category": row[5],
    "pilar": row[6]
}

agent = HermesBiddingAgent()
res = agent.analyze_opportunity(lead)

print("--- RESULTADO HERMES + OBSCURA + DEEPSEEK ---")
print("Título:", res.get("titulo_oportunidade"))
print("Órgão:", res.get("orgao_contratante"))
print("Vigência / Prazos:", res.get("vigencia_prazos"))
print("Mão de Obra / CLT:", res.get("condicoes_habilitacao", {}).get("exigencia_clt_mao_de_obra"))
print("Impostos Estimados:", res.get("engenharia_financeira_tributos", {}).get("estimativa_impostos"))
print("Parecer Executivo:", res.get("parecer_executivo_viabilidade"))
