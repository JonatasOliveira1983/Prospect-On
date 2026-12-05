import sqlite3
import json
from datetime import datetime

from compile_production_10_folders import OPPORTUNITIES, DB_PATH

conn = sqlite3.connect(DB_PATH)
c = conn.cursor()
c.execute("DELETE FROM leads")
c.execute("DELETE FROM leads_quentes")

for opp in OPPORTUNITIES:
    demand_dict = {
        "numero_processo": opp['num_proc'],
        "orgao": opp['orgao'],
        "cidade": opp['cidade'],
        "objeto": opp['objeto'],
        "valor_estimado": opp['valor_txt'],
        "valor_estimado_num": opp['valor_num'],
        "status_prazo": opp['status_prazo'],
        "prazo_envio_propostas": opp['data_limite'],
        "data_encerramento_proposta": opp['data_limite'],
        "data_publicacao": opp['data_pub'],
        "data_abertura_proposta": opp['prazo_disputa'],
        "modalidade": opp['modalidade'],
        "plataforma": opp['plataforma'],
        "parecer": "GO (Recomendado Concorrer)",
        "score": 98.5,
        "unidade_oficial": f"{opp['orgao']} - {opp['cidade']}/{opp['uf']}",
        "area_estimada": opp['area_estimada'],
        "prazo_execucao": opp['prazo_exec'],
        "qualificacao_tecnica": [
            opp['qualificacao_tipo'],
            opp['qualificacao_regra'],
            "Certidões Negativas Federal, Estadual, Municipal e FGTS regulares"
        ],
        "servicos_detalhados": opp['itens']
    }
    
    c.execute("""
        INSERT INTO leads (
            id, name, address, score, category, categoria_demanda, pilar, is_favorite,
            resumo_sinal, link_fonte, demand_json, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        opp['id'],
        opp['name'],
        opp['endereco'],
        99.0,
        "orgao_publico",
        opp['categoria'],
        opp['pilar'],
        1,
        opp['objeto'],
        f"https://pncp.gov.br/app/editais/{opp['num_proc']}",
        json.dumps(demand_dict, ensure_ascii=False),
        datetime.now().isoformat(),
        datetime.now().isoformat()
    ))
    
    c.execute("""
        INSERT INTO leads_quentes (
            id, user_id, name, address, score, category, categoria_demanda, pilar, is_favorite,
            resumo_sinal, link_fonte, demand_json, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        opp['id'],
        "user_default",
        opp['name'],
        opp['endereco'],
        99.0,
        "orgao_publico",
        opp['categoria'],
        opp['pilar'],
        1,
        opp['objeto'],
        f"https://pncp.gov.br/app/editais/{opp['num_proc']}",
        json.dumps(demand_dict, ensure_ascii=False),
        datetime.now().isoformat(),
        datetime.now().isoformat()
    ))
    
conn.commit()
conn.close()
print("Banco SQLite perfeitamente sincronizado com as 10 oportunidades auditadas!")
