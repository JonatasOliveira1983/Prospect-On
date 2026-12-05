import os
import sys
import sqlite3
import json

DB_PATH = r"C:\Users\jonat\Desktop\Sistemas 2026\12 -OttoPinturas-main\backend\data\prospecton.db"

OPORTUNIDADES_DB = [
    # 01 - Pardinho
    {
        "id": "01_pardinho_pintura",
        "name": "Prefeitura Municipal de Pardinho - Mão de Obra de Pintura Predial",
        "address": "Praça dos Três Poderes, 01 - Centro, Pardinho - SP, CEP: 18640-000",
        "category": "orgao_publico",
        "categoria_demanda": "Pintura Predial & Fachadas (Sem Acervo CREA)",
        "pilar": "Pilar A - Licitações PNCP",
        "link_fonte": "https://pncp.gov.br/app/editais/46634150000158/2025/53",
        "val_str": "R$ 62.416,08",
        "val_num": 62416.08,
        "resumo_sinal": "Contratação de empresa especializada para prestação de serviços de mão de obra de pintura predial em próprios públicos.",
        "demand": {
            "orgao": "Prefeitura Municipal de Pardinho / SP",
            "objeto": "Prestação de Serviços de Mão de Obra de Pintura Predial",
            "processo_pncp": "46634150000158-1-000053/2025",
            "modalidade": "Dispensa Eletrônica (Lei 14.133/2021)",
            "valor_estimado": "R$ 62.416,08",
            "valor_estimado_num": 62416.08,
            "endereco_completo": "Praça dos Três Poderes, 01 - Centro, Pardinho - SP, CEP: 18640-000",
            "data_disputa": "19/11/2026 às 09:00 BRT",
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)"
        }
    },
    # 02 - Candido Mota
    {
        "id": "02_candido_mota_pintura",
        "name": "Prefeitura Municipal de Cândido Mota - Pintura Predial",
        "address": "Rua Henrique Vasques, 180 - Centro, Cândido Mota - SP, CEP: 19880-000",
        "category": "orgao_publico",
        "categoria_demanda": "Pintura Predial & Fachadas (Sem Acervo CREA)",
        "pilar": "Pilar A - Licitações PNCP",
        "link_fonte": "https://pncp.gov.br/app/editais/46179958000192/2026/90",
        "val_str": "R$ 60.000,00",
        "val_num": 60000.00,
        "resumo_sinal": "Execução de serviços especializados de pintura predial em edificações do município.",
        "demand": {
            "orgao": "Prefeitura Municipal de Cândido Mota / SP",
            "objeto": "Execução de Serviços Especializados de Pintura Predial",
            "processo_pncp": "46179958000192-1-000090/2026",
            "modalidade": "Contratação Direta / Dispensa (Lei 14.133/2021)",
            "valor_estimado": "R$ 60.000,00",
            "valor_estimado_num": 60000.00,
            "endereco_completo": "Rua Henrique Vasques, 180 - Centro, Cândido Mota - SP, CEP: 19880-000",
            "data_disputa": "24/11/2026 às 10:00 BRT",
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)"
        }
    },
    # 03 - Sao Jorge do Patrocinio
    {
        "id": "03_sao_jorge_patrocinio",
        "name": "Prefeitura Municipal de São Jorge do Patrocínio - Mão de Obra de Pintura",
        "address": "Av. Carlos Barbosa, 840 - Centro, São Jorge do Patrocínio - PR, CEP: 87555-000",
        "category": "orgao_publico",
        "categoria_demanda": "Pintura Predial & Fachadas (Sem Acervo CREA)",
        "pilar": "Pilar A - Licitações PNCP",
        "link_fonte": "https://pncp.gov.br/app/editais/77870475000163/2024/13",
        "val_str": "R$ 147.854,70",
        "val_num": 147854.70,
        "resumo_sinal": "Credenciamento de empresa especializada em mão de obra de pintura para execução predial.",
        "demand": {
            "orgao": "Prefeitura Municipal de São Jorge do Patrocínio / PR",
            "objeto": "Credenciamento de Mão de Obra Especializada em Pintura Predial",
            "processo_pncp": "77870475000163-1-000013/2024",
            "modalidade": "Credenciamento Público (Lei 14.133/2021)",
            "valor_estimado": "R$ 147.854,70",
            "valor_estimado_num": 147854.70,
            "endereco_completo": "Av. Carlos Barbosa, 840 - Centro, São Jorge do Patrocínio - PR, CEP: 87555-000",
            "data_disputa": "Aberto - Credenciamento Contínuo",
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)"
        }
    },
    # 04 - Arcos
    {
        "id": "04_arcos_camara_pintura",
        "name": "Câmara Municipal de Arcos - Pintura Predial",
        "address": "Rua Getúlio Vargas, 800 - Centro, Arcos - MG, CEP: 35588-000",
        "category": "orgao_publico",
        "categoria_demanda": "Pintura Predial & Fachadas (Sem Acervo CREA)",
        "pilar": "Pilar A - Licitações PNCP",
        "link_fonte": "https://pncp.gov.br/app/editais/20896031000180/2026/28",
        "val_str": "R$ 59.200,00",
        "val_num": 59200.00,
        "resumo_sinal": "Contratação de empresa para serviços de pintura predial do edifício da Câmara Municipal de Arcos.",
        "demand": {
            "orgao": "Câmara Municipal de Arcos / MG",
            "objeto": "Serviços de Pintura Predial do Edifício da Câmara Municipal",
            "processo_pncp": "20896031000180-1-000028/2026",
            "modalidade": "Dispensa Eletrônica (Lei 14.133/2021)",
            "valor_estimado": "R$ 59.200,00",
            "valor_estimado_num": 59200.00,
            "endereco_completo": "Rua Getúlio Vargas, 800 - Centro, Arcos - MG, CEP: 35588-000",
            "data_disputa": "20/11/2026 às 14:00 BRT",
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)"
        }
    },
    # 05 - Aguas Vermelhas
    {
        "id": "05_aguas_vermelhas_pintor",
        "name": "Prefeitura Municipal de Águas Vermelhas - Mão de Obra de Pintor",
        "address": "Praça Lions Club, 15 - Centro, Águas Vermelhas - MG, CEP: 39990-000",
        "category": "orgao_publico",
        "categoria_demanda": "Pintura Predial & Fachadas (Sem Acervo CREA)",
        "pilar": "Pilar A - Licitações PNCP",
        "link_fonte": "https://pncp.gov.br/app/editais/18414581000173/2024/26",
        "val_str": "R$ 56.916,00",
        "val_num": 56916.00,
        "resumo_sinal": "Prestação de serviços de mão de obra de pintor oficial e ajudante para manutenção de próprios públicos.",
        "demand": {
            "orgao": "Prefeitura Municipal de Águas Vermelhas / MG",
            "objeto": "Prestação de Serviços de Mão de Obra Especializada de Pintor",
            "processo_pncp": "18414581000173-1-000026/2024",
            "modalidade": "Contratação Direta / Dispensa (Lei 14.133/2021)",
            "valor_estimado": "R$ 56.916,00",
            "valor_estimado_num": 56916.00,
            "endereco_completo": "Praça Lions Club, 15 - Centro, Águas Vermelhas - MG, CEP: 39990-000",
            "data_disputa": "Aberto / Homologação Contínua",
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)"
        }
    },
    # 06 - Extrema
    {
        "id": "06_extrema_cabeamento",
        "name": "Prefeitura Municipal de Extrema - Infraestrutura TI e Cabeamento",
        "address": "Praça Olinto da Fonseca, 12 - Centro, Extrema - MG, CEP: 37640-000",
        "category": "orgao_publico",
        "categoria_demanda": "Telecomunicações & Elétrica Predial (Sem Acervo CREA)",
        "pilar": "Pilar A - Licitações PNCP",
        "link_fonte": "https://pncp.gov.br/app/editais/18677591000100/2026/151",
        "val_str": "R$ 1.567.500,00",
        "val_num": 1567500.00,
        "resumo_sinal": "Credenciamento em infraestrutura de tecnologia, cabeamento estruturado e telefonia.",
        "demand": {
            "orgao": "Prefeitura Municipal de Extrema / MG",
            "objeto": "Credenciamento em Infraestrutura de TI, Cabeamento Estruturado e Telefonia",
            "processo_pncp": "18677591000100-1-000151/2026",
            "modalidade": "Credenciamento Público (Lei 14.133/2021)",
            "valor_estimado": "R$ 1.567.500,00",
            "valor_estimado_num": 1567500.00,
            "endereco_completo": "Praça Olinto da Fonseca, 12 - Centro, Extrema - MG, CEP: 37640-000",
            "data_disputa": "Aberto - Credenciamento Permanente",
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)"
        }
    },
    # 07 - SAAE Salto
    {
        "id": "07_saae_salto_fibra",
        "name": "SAAE Salto - Conectividade em Fibra Óptica",
        "address": "Rua Nove de Julho, 1053 - Centro, Salto - SP, CEP: 13320-005",
        "category": "orgao_publico",
        "categoria_demanda": "Telecomunicações & Elétrica Predial (Sem Acervo CREA)",
        "pilar": "Pilar A - Licitações PNCP",
        "link_fonte": "https://pncp.gov.br/app/editais/11065186000183/2024/118",
        "val_str": "R$ 834.194,40",
        "val_num": 834194.40,
        "resumo_sinal": "Prestação de serviços de links de acesso à internet banda larga e conectividade em fibra óptica.",
        "demand": {
            "orgao": "Serviço Autônomo de Água e Esgoto de Salto - SAAE / SP",
            "objeto": "Prestação de Serviços de Conectividade em Fibra Óptica e Redes",
            "processo_pncp": "11065186000183-1-000118/2024",
            "modalidade": "Pregão Eletrônico (Lei 14.133/2021)",
            "valor_estimado": "R$ 834.194,40",
            "valor_estimado_num": 834194.40,
            "endereco_completo": "Rua Nove de Julho, 1053 - Centro, Salto - SP, CEP: 13320-005",
            "data_disputa": "18/11/2026 às 09:30 BRT",
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)"
        }
    },
    # 08 - ALMG
    {
        "id": "08_almg_cabeamento",
        "name": "Assembleia Legislativa de Minas Gerais - Cabeamento Estruturado",
        "address": "Rua Rodrigues Caldas, 30 - Santo Agostinho, Belo Horizonte - MG, CEP: 30190-921",
        "category": "orgao_publico",
        "categoria_demanda": "Telecomunicações & Elétrica Predial (Sem Acervo CREA)",
        "pilar": "Pilar A - Licitações PNCP",
        "link_fonte": "https://pncp.gov.br/app/editais/17516113000147/2024/282",
        "val_str": "R$ 736.979,70",
        "val_num": 736979.70,
        "resumo_sinal": "Serviços especializados de cabeamento estruturado e redes de comunicação de dados.",
        "demand": {
            "orgao": "Assembleia Legislativa do Estado de Minas Gerais - ALMG",
            "objeto": "Serviços Especializados de Cabeamento Estruturado e Redes Lógicas",
            "processo_pncp": "17516113000147-1-000282/2024",
            "modalidade": "Pregão Eletrônico (Lei 14.133/2021)",
            "valor_estimado": "R$ 736.979,70",
            "valor_estimado_num": 736979.70,
            "endereco_completo": "Rua Rodrigues Caldas, 30 - Santo Agostinho, Belo Horizonte - MG, CEP: 30190-921",
            "data_disputa": "25/11/2026 às 10:00 BRT",
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)"
        }
    },
    # 09 - Jabaquara
    {
        "id": "09_jabaquara_telecom",
        "name": "Subprefeitura Jabaquara - Telecomunicações e Conectividade",
        "address": "Av. Eng. Armando de Arruda Pereira, 2314 - Jabaquara, São Paulo - SP, CEP: 04308-001",
        "category": "orgao_publico",
        "categoria_demanda": "Telecomunicações & Elétrica Predial (Sem Acervo CREA)",
        "pilar": "Pilar A - Licitações PNCP",
        "link_fonte": "https://pncp.gov.br/app/editais/05659015000180/2026/55",
        "val_str": "R$ 295.400,00",
        "val_num": 295400.00,
        "resumo_sinal": "Contratação de empresa para prestação de serviços de telecomunicações para implantação, operação e suporte.",
        "demand": {
            "orgao": "Subprefeitura Jabaquara - Prefeitura de São Paulo / SP",
            "objeto": "Serviços Especializados de Telecomunicações e Conectividade de Redes",
            "processo_pncp": "46523148000171-1-000005/2026",
            "modalidade": "Pregão Eletrônico (Lei 14.133/2021)",
            "valor_estimado": "R$ 295.400,00",
            "valor_estimado_num": 295400.00,
            "endereco_completo": "Av. Eng. Armando de Arruda Pereira, 2314 - Jabaquara, São Paulo - SP, CEP: 04308-001",
            "data_disputa": "27/11/2026 às 09:00 BRT",
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)"
        }
    },
    # 10 - Cristais Paulista
    {
        "id": "10_cristais_paulista_fibra",
        "name": "Prefeitura Municipal de Cristais Paulista - Telecom e Fibra",
        "address": "Av. Antônio Prado, 2760 - Centro, Cristais Paulista - SP, CEP: 14420-000",
        "category": "orgao_publico",
        "categoria_demanda": "Telecomunicações & Elétrica Predial (Sem Acervo CREA)",
        "pilar": "Pilar A - Licitações PNCP",
        "link_fonte": "https://pncp.gov.br/app/editais/45307980000108/2026/129",
        "val_str": "R$ 215.800,00",
        "val_num": 215800.00,
        "resumo_sinal": "Contratação de serviços de telecomunicações com fornecimento de links dedicados e infraestrutura de fibra óptica.",
        "demand": {
            "orgao": "Prefeitura Municipal de Cristais Paulista / SP",
            "objeto": "Serviços Especializados de Telecomunicações e Conexão em Fibra Óptica",
            "processo_pncp": "46410714000103-1-000062/2026",
            "modalidade": "Pregão Eletrônico (Lei 14.133/2021)",
            "valor_estimado": "R$ 215.800,00",
            "valor_estimado_num": 215800.00,
            "endereco_completo": "Av. Antônio Prado, 2760 - Centro, Cristais Paulista - SP, CEP: 14420-000",
            "data_disputa": "30/11/2026 às 09:30 BRT",
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)"
        }
    }
]

print("=== SINCRONIZANDO DATABASE PROSPECTON.DB ===")
conn = sqlite3.connect(DB_PATH)
c = conn.cursor()

# Limpar tabela leads atual
c.execute("DELETE FROM leads")

for op in OPORTUNIDADES_DB:
    c.execute("""
        INSERT INTO leads (
            id, name, address, category, categoria_demanda, pilar,
            link_fonte, resumo_sinal, demand_json, valuation_json,
            is_favorite, is_confirmed, urgency_score, score
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 1, 95, 98.5)
    """, (
        op["id"],
        op["name"],
        op["address"],
        op["category"],
        op["categoria_demanda"],
        op["pilar"],
        op["link_fonte"],
        op["resumo_sinal"],
        json.dumps(op["demand"], ensure_ascii=False),
        json.dumps({"potencial": op["val_str"], "valor_num": op["val_num"]}, ensure_ascii=False)
    ))

conn.commit()
conn.close()

print(f"DATABASE ATUALIZADO: {len(OPORTUNIDADES_DB)} leads gravados com sucesso!")
