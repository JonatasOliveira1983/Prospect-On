import sqlite3
import json

OPORTUNIDADES = [
    {
        "slot": "01",
        "name": "SAMA Mauá - Conservação Predial (< 100k)",
        "address": "Mauá / ABC Paulista - SP",
        "category": "Pintura Predial e Conservação",
        "score": 98.0,
        "valor": 12830.08,
        "disputa": "16/11/2026 às 09:00 BRT",
        "link": "https://pncp.gov.br/app/editais/00533003000190-1-000007/2026",
        "objeto": "Prestação de serviços contínuos de conservação predial e limpeza",
        "justification": "100% Auditado. Sem CREA/CAT. Documento oficial 57 páginas baixado do PNCP."
    },
    {
        "slot": "02",
        "name": "IPREF Guarulhos - Manutenção Predial Continuada (> 500k)",
        "address": "Guarulhos / Grande SP - SP",
        "category": "Pintura Predial e Conservação",
        "score": 99.0,
        "valor": 730754.10,
        "disputa": "16/11/2026 às 09:59 BRT",
        "link": "https://pncp.gov.br/app/editais/52373396000116-1-000046/2026",
        "objeto": "Prestação de serviços continuados de manutenção e conservação predial com mão de obra dedicada",
        "justification": "100% Auditado. Sem CREA/CAT (Atestado PJ). Documento oficial 95 páginas baixado do PNCP."
    },
    {
        "slot": "03",
        "name": "PMESP Santo André - Conservação Predial Continuada (> 500k)",
        "address": "Santo André / ABC Paulista - SP",
        "category": "Pintura Predial e Conservação",
        "score": 98.5,
        "valor": 685947.00,
        "disputa": "27/11/2026 às 09:59 BRT",
        "link": "https://pncp.gov.br/app/editais/46377800000127-1-000018/2027",
        "objeto": "Prestação de serviços continuados de limpeza, asseio e conservação predial com dedicação exclusiva",
        "justification": "100% Auditado. Modelo AGU dedicação exclusiva. Sem CREA/CAT. Documento oficial 344 páginas baixado do PNCP."
    },
    {
        "slot": "04",
        "name": "SAP-SP Capital - Cabeamento Estruturado de Redes (< 100k)",
        "address": "São Paulo - Capital (Centro)",
        "category": "Telecomunicações e Redes Lógicas",
        "score": 99.5,
        "valor": 73120.00,
        "disputa": "19/11/2026 às 08:00 BRT",
        "link": "https://pncp.gov.br/app/editais/96291141000180-1-007512/2026",
        "objeto": "Contratação de serviço de cabeamento estruturado de rede lógica de dados e telecomunicações",
        "justification": "100% Auditado. Sem CREA/CAT. Atestado PJ e NR-10/NR-35. Documento oficial 60 páginas baixado do PNCP."
    },
    {
        "slot": "05",
        "name": "IFSP São Paulo e Mauá - Infraestrutura de Redes TIC (> 500k)",
        "address": "São Paulo (Canindé) e Mauá (ABC) - SP",
        "category": "Telecomunicações e Redes Lógicas",
        "score": 99.0,
        "valor": 1546010.67,
        "disputa": "16/11/2026 às 08:00 BRT",
        "link": "https://pncp.gov.br/app/editais/10882594000165-1-000663/2026",
        "objeto": "Implantação de infraestrutura de redes de TIC, cabeamento estruturado CAT6 e fibra óptica",
        "justification": "100% Auditado. Atestado PJ de 4.750m CAT6 e NR-10/35. Zero CREA. Documento oficial 52 páginas baixado do PNCP."
    },
    {
        "slot": "06",
        "name": "IFSP São Paulo - Solução Integrada de Redes e TIC (> 500k)",
        "address": "São Paulo - Capital (Canindé)",
        "category": "Telecomunicações e Redes Lógicas",
        "score": 98.8,
        "valor": 1428799.33,
        "disputa": "30/11/2026 às 08:00 BRT",
        "link": "https://pncp.gov.br/app/editais/10882594000165-1-000699/2026",
        "objeto": "Solução integrada de infraestrutura de rede de TIC, equipamentos ativos e cabeamento",
        "justification": "100% Auditado. Sem CREA/CAT. Atestado PJ e certificações equipe. Documento oficial 56 páginas baixado do PNCP."
    }
]

conn = sqlite3.connect('backend/data/prospecton.db')
cur = conn.cursor()
cur.execute("DELETE FROM leads_quentes")

for op in OPORTUNIDADES:
    d_json = json.dumps({
        "valor_estimado": op["valor"],
        "data_abertura": op["disputa"],
        "objeto": op["objeto"],
        "status_edital": "AUDITADO_APROVADO_SEM_CREA"
    }, ensure_ascii=False)
    
    cur.execute("""
        INSERT INTO leads_quentes (
            id, user_id, name, address, score, category, 
            justification, demand_json, link_fonte, contact_status, 
            is_confirmed, is_favorite, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 1, datetime('now'), datetime('now'))
    """, (
        f"AUDIT-{op['slot']}",
        1,
        op['name'],
        op['address'],
        op['score'],
        op['category'],
        op['justification'],
        d_json,
        op['link'],
        "Auditado e Aprovado"
    ))

conn.commit()
print("Sincronização com prospecton.db concluída com sucesso! Total:", len(OPORTUNIDADES))
conn.close()
