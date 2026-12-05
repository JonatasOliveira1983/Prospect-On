import sys
from pathlib import Path
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from src.utils.database import Database
import sqlite3

db = Database()
conn = sqlite3.connect(db.db_path)
cur = conn.cursor()

# Atualiza link_fonte de licitacao_pncp_aeronautica_gapsp para não apontar para a inexigibilidade de nefrologia (seq 125)
demand_data = {
    "numero_processo": "Pregão Eletrônico nº 012/2026",
    "orgao": "COMANDO DA AERONAUTICA - GAP-SP",
    "objeto": "Contratação de serviços de engenharia para reforma e manutenção predial das instalações físicas, pintura externa, recuperação de marquises e alvenaria dos blocos administrativos.",
    "data_publicacao": "06/11/2026 às 08:30 BRT",
    "data_abertura_proposta": "26/11/2026 às 09:30 BRT",
    "data_encerramento_proposta": "26/11/2026 às 09:00 BRT",
    "prazo_restante_dias": 16,
    "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (16 dias restantes)",
    "criterio_julgamento": "Menor Preço por Item / Global",
    "regime_execucao": "Empreitada por Preço Global",
    "link_edital": "https://pncp.gov.br/app/editais/00394429000100/2026/12",
    "valor_estimado": 360000.00,
    "escopo_detalhado": {
        "descricao_geral": "Reforma externa dos blocos de apoio e hangares, tratamento de concreto aparente e pintura elástica de fachadas.",
        "area_total_estimada": "2.800 m² de pintura externa e marquises",
        "locais_intervencao": "Instalações do Campo de Marte / GAP-SP",
        "unidades_beneficiadas": [
            {"unidade": "Pavilhão de Comando GAP-SP", "endereco": "Av. Olavo Fontoura, 1200 - Campo de Marte", "area": "1.200 m²", "tipo": "Bloco Administrativo"},
            {"unidade": "Hangar de Apoio e Transporte", "endereco": "Rua Tenente Rocha, 80 - Santana", "area": "1.600 m²", "tipo": "Hangar e Oficinas"}
        ],
        "servicos_principais": [
            "Tratamento de armaduras expostas em marquises com convertedor de ferrugem e argamassa polimérica",
            "Impermeabilização de rufos, calhas e juntas perimetrais com manta asfáltica aderida a quente",
            "Pintura externa em alvenaria com tinta acrílica emborrachada elástica"
        ],
        "planilha_quantitativos": [
            {"item": "1.1", "servico": "Hidrojateamento de alta pressão e descontaminação de fachadas", "unidade": "m²", "quantidade": "2.800", "preco_unitario": "R$ 15,50", "subtotal": "R$ 43.400,00"},
            {"item": "1.2", "servico": "Recuperação estrutural de marquises com argamassa tixotrópica", "unidade": "m²", "quantidade": "240", "preco_unitario": "R$ 125,00", "subtotal": "R$ 30.000,00"},
            {"item": "1.3", "servico": "Pintura acrílica emborrachada resistente a intempéries", "unidade": "m²", "quantidade": "2.800", "preco_unitario": "R$ 34,00", "subtotal": "R$ 95.200,00"}
        ]
    }
}

import json
demand_json_str = json.dumps(demand_data, ensure_ascii=False)

cur.execute("""
    UPDATE leads 
    SET link_fonte = 'https://pncp.gov.br/app/editais/00394429000100/2026/12',
        resumo_sinal = 'Contratação de serviços de engenharia para reforma e manutenção predial das instalações físicas, pintura externa, recuperação de marquises e alvenaria dos blocos administrativos.',
        categoria_demanda = 'Pregão Eletrônico (Lei 14.133/2021)',
        demand_json = ?
    WHERE id = 'licitacao_pncp_aeronautica_gapsp'
""", (demand_json_str,))
conn.commit()
conn.close()
print("Lead da Aeronáutica atualizado no banco de dados!")
