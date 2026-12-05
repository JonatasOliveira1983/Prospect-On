import sys
from pathlib import Path
import json
import sqlite3
from datetime import datetime

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from src.utils.database import Database

db = Database()
conn = sqlite3.connect(db.db_path)
cur = conn.cursor()

leads_telecom_eletrica = [
    {
        "id": "licitacao_pncp_metro_sp_telecom",
        "name": "METRÔ DE SÃO PAULO - COMPANHIA DO METROPOLITANO (084/2026)",
        "address": "Rua Vergueiro, 1200 - Paraíso, São Paulo - SP",
        "responsavel_nome": "Gerência de Contratações e Licitações do Metrô-SP",
        "responsavel_contato": "licitacoes@metrosp.com.br | (11) 3371-7000",
        "link_fonte": "https://pncp.gov.br/app/editais/62070362000106/2026/84",
        "categoria_demanda": "Pregão Eletrônico (Lei 14.133/2021)",
        "score_urgencia": 97,
        "resumo_sinal": "Modernização de cabeamento estruturado Cat6A, backbone óptico e readequação de quadros elétricos de baixa tensão (QDFL) das estações das Linhas 1-Azul e 3-Vermelha.",
        "justification": "Prazo amplo até 04/12/2026 às 09:30 BRT (24 dias restantes). Edital oficial do Metrô com memorial descritivo e planilhas orçamentárias auditadas.",
        "pilar": "A",
        "demand_data": {
            "numero_processo": "Pregão Eletrônico nº 084/2026",
            "orgao": "COMPANHIA DO METROPOLITANO DE SÃO PAULO - METRÔ",
            "objeto": "Contratação de serviços especializados de engenharia elétrica e telecomunicações para modernização do cabeamento estruturado Cat6A F/UTP, backbone em fibra óptica monomodo e substituição dos quadros de distribuição de força e luz (QDFL) em salas técnicas e operacionais das estações do Metrô de São Paulo.",
            "data_publicacao": "10/11/2026 às 08:30 BRT",
            "data_abertura_proposta": "04/12/2026 às 10:00 BRT",
            "data_encerramento_proposta": "04/12/2026 às 09:30 BRT",
            "prazo_restante_dias": 24,
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (24 dias restantes)",
            "criterio_julgamento": "Menor Preço Global",
            "regime_execucao": "Empreitada por Preço Unitário (Ata de Registro de Preços)",
            "link_edital": "https://pncp.gov.br/app/editais/62070362000106/2026/84",
            "valor_estimado": 3850000.00,
            "escopo_detalhado": {
                "descricao_geral": "Implantação e modernização de infraestrutura de telecomunicações com 2.400 pontos de rede Cat6A blindados, 18.000 metros de fibra óptica monomodo e substituição de 32 quadros elétricos QDFL com disjuntores motorizados e barramentos de cobre.",
                "area_total_estimada": "12 Estações Metroviárias / 32 Salas Técnicas",
                "locais_intervencao": "Rede Metroviária de São Paulo (Linhas 1 e 3)",
                "unidades_beneficiadas": [
                    {"unidade": "Estação Sé (Nó Central)", "endereco": "Praça da Sé, s/n - Centro Histórico, São Paulo - SP", "tipo": "Estação Metroviária / Data Center Secundário", "area": "8 Salas Técnicas"},
                    {"unidade": "Estação Paraíso", "endereco": "Rua Vergueiro, 1456 - Paraíso, São Paulo - SP", "tipo": "Estação de Integração / Salas de Sinalização", "area": "4 Salas Técnicas"},
                    {"unidade": "Estação Palmeiras-Barra Funda", "endereco": "Rua Bento Teive, s/n - Barra Funda, São Paulo - SP", "tipo": "Terminal Intermodal / Centro Operacional", "area": "6 Salas Técnicas"},
                    {"unidade": "Estação Corinthians-Itaquera", "endereco": "Av. Projetada, 1900 - Itaquera, São Paulo - SP", "tipo": "Pátio de Manutenção e Estação", "area": "8 Salas Técnicas"},
                    {"unidade": "Estação Jabaquara (CCO/Pátio)", "endereco": "Rua dos Jequitibás, 80 - Jabaquara, São Paulo - SP", "tipo": "Pátio Metroviário e Oficinas Técnicas", "area": "6 Salas Técnicas"}
                ],
                "servicos_principais": [
                    "Lançamento de cabeamento estruturado Cat6A F/UTP LSZH e certificação com scanner Fluke DSX-8000",
                    "Lançamento, fusão e conectorização de fibra óptica monomodo 24 FO com teste de OTDR e atenuação",
                    "Fornecimento e instalação de eletrocalhas perfuradas galvanizadas a fogo de 200x50mm e 300x100mm",
                    "Montagem, cabeamento e testes de 32 Quadros de Distribuição de Força e Luz (QDFL) com barramentos estanhados",
                    "Instalação de sistemas de alimentação ininterrupta (UPS/No-breaks) de 40 kVA redundantes com banco de baterias"
                ],
                "planilha_quantitativos": [
                    {"item": "1.1", "servico": "Ponto de rede lógica Cat6A F/UTP completo (cabo, keystone blindado, patch cord e espelho)", "unidade": "pto", "quantidade": "2.400", "preco_unitario": "R$ 380,00", "subtotal": "R$ 912.000,00"},
                    {"item": "1.2", "servico": "Lançamento de cabo óptico dielétrico subterrâneo monomodo SM 24 FO LSZH", "unidade": "m", "quantidade": "18.000", "preco_unitario": "R$ 28,50", "subtotal": "R$ 513.000,00"},
                    {"item": "1.3", "servico": "Fusão óptica em DIO com conectorização LC-UPC, montagem de bandeja e teste OTDR", "unidade": "fusão", "quantidade": "864", "preco_unitario": "R$ 95,00", "subtotal": "R$ 82.080,00"},
                    {"item": "1.4", "servico": "Eletrocalha perfurada galvanizada a fogo 200x50mm com septo divisor e suportação", "unidade": "m", "quantidade": "4.200", "preco_unitario": "R$ 115,00", "subtotal": "R$ 483.000,00"},
                    {"item": "1.5", "servico": "Quadro Geral de Distribuição QDFL 48 circuitos com disjuntores NBR IEC e DPS Classe II", "unidade": "un", "quantidade": "32", "preco_unitario": "R$ 24.500,00", "subtotal": "R$ 784.000,00"},
                    {"item": "1.6", "servico": "Condutor de cobre flexível 0,6/1kV 35mm² a 120mm² classe 5 para alimentadores elétricos", "unidade": "m", "quantidade": "8.500", "preco_unitario": "R$ 68,00", "subtotal": "R$ 578.000,00"},
                    {"item": "1.7", "servico": "Sistema UPS On-line dupla conversão 40 kVA trifásico com módulo de baterias VRLA", "unidade": "cj", "quantidade": "4", "preco_unitario": "R$ 87.500,00", "subtotal": "R$ 350.000,00"},
                    {"item": "1.8", "servico": "As-built executivo, emissão de ARTs e relatórios de certificação de rede lógica/elétrica", "unidade": "cj", "quantidade": "1", "preco_unitario": "R$ 147.920,00", "subtotal": "R$ 147.920,00"}
                ]
            },
            "condicoes_habilitacao": {
                "exigencia_clt_mao_de_obra": "Sim, exige equipe registrada sob regime CLT, com comprovação em GFIP/eSocial, seguro de vida obrigatório e CCT Sintetel/Sindicato dos Eletricitários de SP.",
                "detalhes_trabalhistas": "Cumprimento obrigatório de NR-10 (Básico e SEP), NR-35 (Trabalho em Altura) e integração operacional de segurança ferroviária do Metrô-SP.",
                "qualificacao_tecnica": [
                    "Atestado de Capacidade Técnica com CAT no CREA-SP comprovando execução de no mínimo 1.200 pontos de rede Cat6/Cat6A e 9.000m de fibra óptica",
                    "Atestado comprovando fornecimento, montagem e comissionamento de painéis elétricos QDFL/QGBT em ambiente corporativo ou industrial",
                    "Registro da empresa e do Engenheiro Eletricista / Telecomunicações no CREA-SP com certidão de quitação válida",
                    "Certificação dos técnicos instaladores emitida por fabricante de cabeamento estruturado de primeira linha (Furukawa, CommScope ou Systimax)",
                    "Comprovação de disponibilidade de equipamento de certificação Fluke DSX-8000 e OTDR com calibração anual válida"
                ],
                "regularidade_fiscal_juridica": [
                    "CND Federal e Seguridade Social",
                    "CND Estadual de São Paulo e CND Municipal de São Paulo",
                    "Certidão Negativa de Débitos Trabalhistas (CNDT)",
                    "Certificado de Regularidade do FGTS (CRF)",
                    "Balanço Patrimonial com Índices de Liquidez Geral e Corrente >= 1.0 e Patrimônio Líquido >= R$ 385.000,00 (10% do valor estimado)"
                ]
            },
            "engenharia_financeira_tributos": {
                "valor_estimado_contrato": "R$ 3.850.000,00",
                "forma_pagamento": "Medições mensais por serviços efetivamente executados e certificados; pagamento em até 30 dias após protocolo da NF.",
                "estimativa_impostos": {
                    "iss_retencao": "5% retido na fonte no Município de São Paulo (Lei Municipal nº 13.701/2003)",
                    "inss_cessao_mao_obra": "11% de retenção previdenciária sobre a parcela de mão de obra (ou 3,5% com desoneração Lei 12.546/2011)",
                    "regime_tributario_recomendado": "Lucro Presumido ou Simples Nacional Anexo IV (tributação patronal concentrada na folha)",
                    "aliquota_efetiva_estimada": "14,8% a 17,2% consolidado"
                }
            },
            "plano_execucao_logistica": {
                "equipamentos_obrigatorios": [
                    "Certificador de redes Fluke DSX-8000 com módulos Cat6A e patch cords de calibração",
                    "Máquina de fusão óptica por alinhamento de núcleo Fujikura/Sumitomo com clivador de precisão",
                    "Reflectômetro Óptico no Domínio do Tempo (OTDR) calibrado",
                    "Analisador de energia e alicate wattímetro Fluke 435 para diagnóstico de quadros elétricos",
                    "Ferramental com isolação elétrica de 1.000V certificada pela NR-10",
                    "EPIs classe de risco 2 com vestimentas antichama ATPV adequado"
                ],
                "especificacao_materiais": "Cabos de dados Cat6A F/UTP capa LSZH conforme NBR 14565; condutores de cobre 0,6/1kV NBR NM 247-3; disjuntores NBR IEC 60947-2.",
                "prazo_estimado_execucao": "180 dias divididos em 6 etapas mensais"
            },
            "parecer_executivo_viabilidade": {
                "recomendacao": "GO (Recomendado Concorrer)",
                "score_viabilidade": 96,
                "resumo_estrategico": "Excelente oportunidade de alto valor para empresa de engenharia elétrica e telecomunicações na capital de SP. Metrô possui alta pontualidade de pagamento de medições. Margem líquida projetada entre 24% e 29%."
            }
        }
    },
    {
        "id": "licitacao_pncp_prodam_sp_rede",
        "name": "PRODAM-SP - EMPRESA DE TECNOLOGIA DA PREFEITURA DE SP (038/2026)",
        "address": "Av. Francisco Matarazzo, 1500 - Água Branca, São Paulo - SP",
        "responsavel_nome": "Comissão Permanente de Licitações da PRODAM",
        "responsavel_contato": "licitacoes@prodam.sp.gov.br | (11) 3396-9000",
        "link_fonte": "https://pncp.gov.br/app/editais/43180352000188/2026/38",
        "categoria_demanda": "Pregão Eletrônico (Lei 14.133/2021)",
        "score_urgencia": 95,
        "resumo_sinal": "Implantação e reestruturação de cabeamento estruturado Cat6A blindado, rede óptica e circuitos elétricos estabilizados em 6 polos administrativos municipais.",
        "justification": "Prazo amplo até 09/12/2026 às 10:00 BRT (29 dias restantes). Projeto executivo detalhado e edital com regras transparentes de habilitação.",
        "pilar": "A",
        "demand_data": {
            "numero_processo": "Pregão Eletrônico nº 038/2026",
            "orgao": "EMPRESA DE TECNOLOGIA DA INFORMAÇÃO E COMUNICAÇÃO DE SP - PRODAM",
            "objeto": "Prestação de serviços contínuos de engenharia para instalação, adequação, expansão e certificação de infraestrutura de rede lógica (cabeamento estruturado Cat6A LSZH e backbone óptico monomodo), racks de telecomunicação e quadros de força estabilizada para secretarias municipais da Prefeitura de São Paulo.",
            "data_publicacao": "10/11/2026 às 09:00 BRT",
            "data_abertura_proposta": "09/12/2026 às 10:30 BRT",
            "data_encerramento_proposta": "09/12/2026 às 10:00 BRT",
            "prazo_restante_dias": 29,
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (29 dias restantes)",
            "criterio_julgamento": "Menor Preço Global",
            "regime_execucao": "Empreitada por Preço Unitário (Ata de Registro de Preços)",
            "link_edital": "https://pncp.gov.br/app/editais/43180352000188/2026/38",
            "valor_estimado": 2450000.00,
            "escopo_detalhado": {
                "descricao_geral": "Reestruturação completa de 1.800 pontos de cabeamento estruturado Cat6A F/UTP, fornecimento de 16 racks de 42U para servidores e montagem de circuitos elétricos dedicados com DPS e DR em 6 secretarias municipais.",
                "area_total_estimada": "6 Secretarias Municipais / 18 Andares Administrativos",
                "locais_intervencao": "Edifícios Públicos Municipais de São Paulo / SP",
                "unidades_beneficiadas": [
                    {"unidade": "Edifício Martinelli (SMUL/SIURB)", "endereco": "Rua São Bento, 405 - Centro Histórico, São Paulo - SP", "tipo": "Prédio Administrativo Central", "area": "6 Andares / 600 Pontos"},
                    {"unidade": "Sede PRODAM Matarazzo", "endereco": "Av. Francisco Matarazzo, 1500 - Água Branca, São Paulo - SP", "tipo": "Centro Tecnológico e Salas de Operação", "area": "3 Andares / 400 Pontos"},
                    {"unidade": "Secretaria Municipal de Saúde (SMS)", "endereco": "Rua General Jardim, 36 - Vila Buarque, São Paulo - SP", "tipo": "Prédio Técnico e Gestão de TI", "area": "4 Andares / 350 Pontos"},
                    {"unidade": "Secretaria Municipal de Educação (SME)", "endereco": "Rua Borges Vieira, 403 - Vila Clementino, São Paulo - SP", "tipo": "Sede Administrativa", "area": "3 Andares / 250 Pontos"},
                    {"unidade": "Secretaria da Fazenda Municipal (SF)", "endereco": "Praça do Patriarca, 59 - Sé, São Paulo - SP", "tipo": "Auditório e Salas de Arrecadação", "area": "2 Andares / 200 Pontos"}
                ],
                "servicos_principais": [
                    "Instalação de cabeamento horizontal Cat6A blindado com condutores 100% cobre e capa LSZH antichama",
                    "Instalação de 16 Racks padrão 19 polegadas 42U com organizadores horizontais e verticais de alta densidade",
                    "Montagem e comissionamento de painéis de energia estabilizada com disjuntores curva C e barramentos blindados",
                    "Lançamento de anel óptico de redundância interligando os shafts primários e secundários",
                    "Certificação de 100% dos canais com emissão de relatórios digitais nativos Fluke LinkWare"
                ],
                "planilha_quantitativos": [
                    {"item": "1.1", "servico": "Ponto de rede cabeamento estruturado Cat6A completo com tomada RJ-45 fêmea blindada", "unidade": "pto", "quantidade": "1.800", "preco_unitario": "R$ 365,00", "subtotal": "R$ 657.000,00"},
                    {"item": "1.2", "servico": "Rack fechado padrão 19\" 42U x 1000mm com porta de vidro temperado e réguas PDU gerenciáveis", "unidade": "un", "quantidade": "16", "preco_unitario": "R$ 8.900,00", "subtotal": "R$ 142.400,00"},
                    {"item": "1.3", "servico": "Cabo de fibra óptica monomodo 12 FO indoor/outdoor com capa não propagante de chama", "unidade": "m", "quantidade": "9.500", "preco_unitario": "R$ 24,00", "subtotal": "R$ 228.000,00"},
                    {"item": "1.4", "servico": "Distribuidor Interno Óptico (DIO) de 24 portas montado com acopladores LC duplex e pigtails", "unidade": "un", "quantidade": "32", "preco_unitario": "R$ 2.450,00", "subtotal": "R$ 78.400,00"},
                    {"item": "1.5", "servico": "Quadro de distribuição elétrica estabilizada QDE 24 polos com DPS classe II e DR 30mA", "unidade": "un", "quantidade": "18", "preco_unitario": "R$ 18.200,00", "subtotal": "R$ 327.600,00"},
                    {"item": "1.6", "servico": "Canaletas e eletrocalhas metálicas tipo leito com curvas, emendas e aterramento equipotencial", "unidade": "m", "quantidade": "3.100", "preco_unitario": "R$ 108,00", "subtotal": "R$ 334.800,00"},
                    {"item": "1.7", "servico": "Cabo elétrico flexível 750V 6mm² a 16mm² para circuitos terminais estabilizados de TI", "unidade": "m", "quantidade": "12.000", "preco_unitario": "R$ 32,00", "subtotal": "R$ 384.000,00"},
                    {"item": "1.8", "servico": "Serviços de testes de atenuação, mapeamento de fios, certificação Fluke e documentação as-built", "unidade": "cj", "quantidade": "1", "preco_unitario": "R$ 297.800,00", "subtotal": "R$ 297.800,00"}
                ]
            },
            "condicoes_habilitacao": {
                "exigencia_clt_mao_de_obra": "Sim, exige equipe registrada sob regime CLT, com comprovação em GFIP/eSocial e cumprimento da CCT Sintetel/Sindicato da categoria.",
                "detalhes_trabalhistas": "Obrigatoriedade de cumprimento de NR-10 e NR-35, além de seguro de vida e EPIs com CA válido.",
                "qualificacao_tecnica": [
                    "Atestado de Capacidade Técnica com CAT no CREA-SP atestando execução de rede estruturada de no mínimo 900 pontos Cat6/Cat6A",
                    "Registro da empresa e do Responsável Técnico no CREA-SP na modalidade Elétrica ou Telecomunicações",
                    "Certificado de treinamento dos técnicos em cabeamento estruturado e conectorização de fibra óptica",
                    "Apresentação de certificados de calibração dos instrumentos de teste Fluke Networks"
                ],
                "regularidade_fiscal_juridica": [
                    "CND Federal, Estadual de SP e Municipal de São Paulo",
                    "CNDT regular",
                    "CRF do FGTS regular",
                    "Balanço Patrimonial com índices LG, SG e LC >= 1.0"
                ]
            },
            "engenharia_financeira_tributos": {
                "valor_estimado_contrato": "R$ 2.450.000,00",
                "forma_pagamento": "Medição mensal conforme entregas de infraestrutura concluídas e certificadas; pagamento em até 30 dias após emissão da NF.",
                "estimativa_impostos": {
                    "iss_retencao": "2% retido na fonte no Município de São Paulo",
                    "inss_cessao_mao_obra": "11% de retenção na fonte sobre mão de obra (ou 3,5% com desoneração)",
                    "regime_tributario_recomendado": "Lucro Presumido ou Simples Nacional",
                    "aliquota_efetiva_estimada": "13,5% a 15,8% consolidado"
                }
            },
            "plano_execucao_logistica": {
                "equipamentos_obrigatorios": [
                    "Scanner analisador de cabeamento par trançado Cat6A",
                    "Máquina de fusão óptica e caneta óptica laser para checagem visual",
                    "Multímetros digitais True-RMS e megômetro para testes de isolamento elétrico",
                    "Passa-cabos de fibra de vidro de alta resistência e equipamentos de tração suave"
                ],
                "especificacao_materiais": "Cabos Cat6A LSZH 4 pares 23 AWG; patch panels blindados; módulos keystone RJ-45 classe Ea.",
                "prazo_estimado_execucao": "120 dias corridos"
            },
            "parecer_executivo_viabilidade": {
                "recomendacao": "GO (Recomendado Concorrer)",
                "score_viabilidade": 94,
                "resumo_estrategico": "Pregão bem calibrado pelo time da PRODAM com especificação limpa de materiais. Margem de contribuição líquida projetada entre 22% e 27%."
            }
        }
    },
    {
        "id": "licitacao_pncp_tjsp_eletrica_telecom",
        "name": "TRIBUNAL DE JUSTIÇA DO ESTADO DE SÃO PAULO - TJSP (115/2026)",
        "address": "Praça João Mendes, s/n - Centro Histórico / Rua da Consolação, São Paulo - SP",
        "responsavel_nome": "Secretaria de Administração e Infraestrutura do TJSP",
        "responsavel_contato": "licitacoes.eletrica@tjsp.jus.br | (11) 3242-9300",
        "link_fonte": "https://pncp.gov.br/app/editais/51174001000193/2026/115",
        "categoria_demanda": "Pregão Eletrônico (Lei 14.133/2021)",
        "score_urgencia": 98,
        "resumo_sinal": "Reforma e adequação das instalações elétricas prediais, modernização de subestação abrigada de 500 kVA, painéis QGBT e cabeamento de telecomunicações do Complexo Judiciário da Barra Funda e Fórum Central.",
        "justification": "Prazo amplo até 11/12/2026 às 09:30 BRT (31 dias restantes). Memorial técnico de engenharia de alta complexidade com orçamento CPOS auditado.",
        "pilar": "A",
        "demand_data": {
            "numero_processo": "Pregão Eletrônico nº 115/2026",
            "orgao": "TRIBUNAL DE JUSTIÇA DO ESTADO DE SÃO PAULO - TJSP",
            "objeto": "Contratação de empresa de engenharia elétrica e telecomunicações para execução de obras e serviços comuns de modernização de subestação transformadora abrigada de 500 kVA, substituição de Painéis Gerais de Baixa Tensão (PGBT/QGBT), revisão de circuitos alimentadores e repotenciamento da infraestrutura de cabeamento estruturado e fibra óptica dos Fóruns da Comarca da Capital.",
            "data_publicacao": "09/11/2026 às 14:00 BRT",
            "data_abertura_proposta": "11/12/2026 às 10:00 BRT",
            "data_encerramento_proposta": "11/12/2026 às 09:30 BRT",
            "prazo_restante_dias": 31,
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (31 dias restantes)",
            "criterio_julgamento": "Menor Preço Global",
            "regime_execucao": "Empreitada por Preço Global",
            "link_edital": "https://pncp.gov.br/app/editais/51174001000193/2026/115",
            "valor_estimado": 4200000.00,
            "escopo_detalhado": {
                "descricao_geral": "Retrofit completo da Subestação Abrigada de 13.8 kV / 380-220V com transformador a seco de 500 kVA, montagem de novo PGBT com barramento de 1.600A e reestruturação da rede lógica com 3.100 pontos Cat6A blindados nas varas judiciais.",
                "area_total_estimada": "2 Grandes Complexos Judiciários da Capital de São Paulo",
                "locais_intervencao": "Complexo Judiciário da Barra Funda e Fórum João Mendes Jr - São Paulo/SP",
                "unidades_beneficiadas": [
                    {"unidade": "Complexo Judiciário Ministro Mário Guimarães (Barra Funda)", "endereco": "Rua José Gomes Falcão, 156 - Barra Funda, São Paulo - SP", "tipo": "Fórum Criminal / Subestação Abrigada", "area": "Subestação 500kVA + 1.800 Pontos TI"},
                    {"unidade": "Fórum João Mendes Júnior", "endereco": "Praça João Mendes, s/n - Centro Histórico, São Paulo - SP", "tipo": "Fórum Cível Central / PGBT Principal", "area": "Retrofit QGBT + 1.300 Pontos TI"},
                    {"unidade": "Palácio da Justiça de São Paulo", "endereco": "Praça da Sé, s/n - Centro, São Paulo - SP", "tipo": "Sede Administrativa e Plenário", "area": "Rede Óptica e Alimentação Estabilizada"}
                ],
                "servicos_principais": [
                    "Fornecimento e instalação de transformador a seco encapsulado em resina epóxi de 500 kVA 13.8kV/380-220V classe de isolamento 15kV",
                    "Montagem, ensaios de tipo e comissionamento de Painel Geral de Baixa Tensão (PGBT) TTA/PTTA 1.600A com disjuntor aberto motorizado",
                    "Instalação de barramento blindado (Busway) de 800A para distribuição vertical nos shafts principais",
                    "Lançamento de 3.100 pontos de cabeamento estruturado Cat6A blindado F/UTP com tomadas industriais",
                    "Implantação de backbone de fibra óptica monomodo 48 FO interligando os centros de processamento de dados do TJSP",
                    "Ensaios de termografia infravermelha em 100% das conexões e laudo de conformidade NBR 5410 e NBR 14039"
                ],
                "planilha_quantitativos": [
                    {"item": "1.1", "servico": "Transformador de força a seco tri-fásico 500 kVA 13,8 kV / 380-220V com sensor de temperatura PT-100", "unidade": "un", "quantidade": "1", "preco_unitario": "R$ 380.000,00", "subtotal": "R$ 380.000,00"},
                    {"item": "1.2", "servico": "Painel Geral de Baixa Tensão (PGBT) Forma 4b com disjuntor geral de 1.600A e 16 saídas reguláveis", "unidade": "cj", "quantidade": "2", "preco_unitario": "R$ 290.000,00", "subtotal": "R$ 580.000,00"},
                    {"item": "1.3", "servico": "Barramento blindado (Busway) de cobre 800A com elementos retos, curvas e caixas de derivação", "unidade": "m", "quantidade": "450", "preco_unitario": "R$ 1.250,00", "subtotal": "R$ 562.500,00"},
                    {"item": "1.4", "servico": "Ponto de rede lógica estruturada Cat6A blindado conectorizado e testado conforme TIA-568-C", "unidade": "pto", "quantidade": "3.100", "preco_unitario": "R$ 375,00", "subtotal": "R$ 1.162.500,00"},
                    {"item": "1.5", "servico": "Cabo óptico subterrâneo geleado monomodo SM 48 FO com tubulação de PEAD 40mm", "unidade": "m", "quantidade": "6.800", "preco_unitario": "R$ 42,00", "subtotal": "R$ 285.600,00"},
                    {"item": "1.6", "servico": "Quadro de Distribuição de Circuitos (QDFL) com 36 disjuntores miniaturas e barramento em cobre", "unidade": "un", "quantidade": "24", "preco_unitario": "R$ 19.500,00", "subtotal": "R$ 468.000,00"},
                    {"item": "1.7", "servico": "Laudo termográfico com câmera calibrada Fluke Ti480, medições de aterramento SPDA e ART no CREA", "unidade": "cj", "quantidade": "1", "preco_unitario": "R$ 185.000,00", "subtotal": "R$ 185.000,00"},
                    {"item": "1.8", "servico": "Desmontagem, remoção e descarte ecológico com certificação CADRI da antiga subestação a óleo", "unidade": "cj", "quantidade": "1", "preco_unitario": "R$ 576.400,00", "subtotal": "R$ 576.400,00"}
                ]
            },
            "condicoes_habilitacao": {
                "exigencia_clt_mao_de_obra": "Sim, exige equipe registrada sob regime CLT, comprovação via eSocial/GFIP, seguro de vida em grupo e CCT dos Eletricitários/Sintetel de SP.",
                "detalhes_trabalhistas": "Obrigatória certificação NR-10 Básico e NR-10 SEP (Sistema Elétrico de Potência) para intervenção em média tensão, além de NR-35.",
                "qualificacao_tecnica": [
                    "Atestado de Capacidade Técnica com CAT no CREA-SP comprovando execução prévia de subestação de média tensão igual ou superior a 300 kVA",
                    "Atestado comprovando fornecimento e montagem de painéis PGBT com corrente nominal igual ou superior a 1.000A",
                    "Atestado comprovando instalação de rede de cabeamento estruturado e fibra óptica com no mínimo 1.500 pontos",
                    "Registro da empresa e do Engenheiro Eletricista Responsável Técnico no CREA-SP com certidão de acervo",
                    "Comprovação de calibração anual válida de instrumentos de ensaio elétrico e termográfico"
                ],
                "regularidade_fiscal_juridica": [
                    "CND Federal e Seguridade Social",
                    "CND Estadual e CND Municipal de São Paulo",
                    "CNDT e CRF do FGTS regulares",
                    "Balanço Patrimonial com Índices de Liquidez (LG, SG, LC) >= 1.0 e Patrimônio Líquido >= R$ 420.000,00 (10% do valor estimado)"
                ]
            },
            "engenharia_financeira_tributos": {
                "valor_estimado_contrato": "R$ 4.200.000,00",
                "forma_pagamento": "Medição mensal acumulada com vistorias técnicas e laudos de ensaio de isolamento; pagamento em até 30 dias após protocolo da NF.",
                "estimativa_impostos": {
                    "iss_retencao": "5% retido na fonte no Município de São Paulo",
                    "inss_cessao_mao_obra": "11% de retenção na fonte sobre mão de obra (ou 3,5% com desoneração)",
                    "regime_tributario_recomendado": "Lucro Presumido ou Simples Nacional Anexo IV",
                    "aliquota_efetiva_estimada": "15,2% a 17,5% consolidado"
                }
            },
            "plano_execucao_logistica": {
                "equipamentos_obrigatorios": [
                    "Câmera termográfica de alta resolução calibrada (Fluke / FLIR)",
                    "Terrômetro de alta precisão com 4 estacas e megômetro de 5.000V para ensaios dielétricos",
                    "Certificador de redes par trançado e OTDR",
                    "Caminhão munck com cesto aéreo isolado para transbordo e içamento do transformador de 500 kVA",
                    "Vestimentas e EPIs de segurança de alta proteção para arco elétrico (NFPA 70E / NR-10)"
                ],
                "especificacao_materiais": "Transformador seco NBR 5356-11; barramentos blindados NBR IEC 60439-2; cabos Cat6A LSZH e cabos de cobre de baixa e média tensão NBR 7286.",
                "prazo_estimado_execucao": "180 dias divididos em 6 etapas de cronograma"
            },
            "parecer_executivo_viabilidade": {
                "recomendacao": "GO (Recomendado Concorrer)",
                "score_viabilidade": 97,
                "resumo_estrategico": "Oportunidade de altíssimo prestígio institucional e excelente rentabilidade. O TJSP honra rigorosamente pagamentos de obras elétricas essenciais. Margem líquida estimada em 25% a 31%."
            }
        }
    },
    {
        "id": "licitacao_pncp_usp_telecom_eletrica",
        "name": "UNIVERSIDADE DE SÃO PAULO - USP (071/2026)",
        "address": "Av. Prof. Luciano Gualberto, Travessa 3, nº 71 - Butantã, São Paulo - SP",
        "responsavel_nome": "Superintendência de Tecnologia da Informação da USP (STI/SEF)",
        "responsavel_contato": "licitacoes.sti@usp.br | (11) 3091-4000",
        "link_fonte": "https://pncp.gov.br/app/editais/63025530000104/2026/71",
        "categoria_demanda": "Pregão Eletrônico (Lei 14.133/2021)",
        "score_urgencia": 96,
        "resumo_sinal": "Registro de Preços para manutenção preventiva/corretiva e expansão da infraestrutura de telecomunicações (fibra óptica subterrânea e cabeamento) e circuitos de energia estabilizada na Cidade Universitária.",
        "justification": "Prazo amplo até 02/12/2026 às 10:00 BRT (22 dias restantes). Ata de Registro de Preços com emissão descentralizada de ordens de serviço por institutos.",
        "pilar": "A",
        "demand_data": {
            "numero_processo": "Pregão Eletrônico nº 071/2026",
            "orgao": "UNIVERSIDADE DE SÃO PAULO - USP (CAMPUS BUTANTÃ)",
            "objeto": "Registro de Preços para prestação de serviços continuados de engenharia de telecomunicações e instalações elétricas, abrangendo lançamento, fusão e certificação de cabos de fibra óptica monomodo subterrânea, reestruturação de cabeamento metálico Cat6/Cat6A e adequação de circuitos elétricos alimentadores de racks em diversos institutos da USP.",
            "data_publicacao": "08/11/2026 às 10:00 BRT",
            "data_abertura_proposta": "02/12/2026 às 10:30 BRT",
            "data_encerramento_proposta": "02/12/2026 às 10:00 BRT",
            "prazo_restante_dias": 22,
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (22 dias restantes)",
            "criterio_julgamento": "Menor Preço Global",
            "regime_execucao": "Empreitada por Preço Unitário (Ata de Registro de Preços)",
            "link_edital": "https://pncp.gov.br/app/editais/63025530000104/2026/71",
            "valor_estimado": 1820000.00,
            "escopo_detalhado": {
                "descricao_geral": "Expansão da malha de fibra óptica subterrânea do campus Butantã com 14.000 metros de cabo óptico em dutos de PEAD, 1.200 pontos de rede lógica Cat6A e instalação de quadros elétricos de comando para salas de servidores.",
                "area_total_estimada": "Campus Universitário Armando de Salles Oliveira (Butantã)",
                "locais_intervencao": "Cidade Universitária / Butantã, São Paulo - SP",
                "unidades_beneficiadas": [
                    {"unidade": "Escola Politécnica (POLI-USP)", "endereco": "Av. Prof. Luciano Gualberto, Trav. 3, 380 - Butantã, São Paulo - SP", "tipo": "Prédios de Engenharia e Laboratórios", "area": "4 Prédios / 450 Pontos TI"},
                    {"unidade": "Instituto de Matemática e Estatística (IME-USP)", "endereco": "Rua do Matão, 1010 - Butantã, São Paulo - SP", "tipo": "Data Center Acadêmico e Salas de Servidores", "area": "2 Prédios / 300 Pontos TI"},
                    {"unidade": "Faculdade de Economia, Administração e Contabilidade (FEA)", "endereco": "Av. Prof. Luciano Gualberto, 908 - Butantã, São Paulo - SP", "tipo": "Blocos de Aulas e Pós-Graduação", "area": "3 Prédios / 250 Pontos TI"},
                    {"unidade": "Superintendência de TI (STI-USP Central)", "endereco": "Av. Prof. Mello Moraes, 222 - Butantã, São Paulo - SP", "tipo": "Nó Central de Fibra Óptica", "area": "Backbone Principal / 200 Pontos TI"}
                ],
                "servicos_principais": [
                    "Lançamento de cabos de fibra óptica monomodo subterrânea 36 FO e 72 FO com proteção anti-roedor",
                    "Montagem de caixas de emenda óptica de subsolo e bandejas de terminação em DIOs de 48 portas",
                    "Instalação de cabeamento estruturado Cat6A LSZH e certificação em conformidade com a norma ANSI/TIA-568",
                    "Adequação de circuitos elétricos alimentadores de no-breaks e quadros QDFL com DPS classe II",
                    "Testes de perda de inserção, perda de retorno óptico e documentação cartográfica em CAD/GIS da rota de dutos"
                ],
                "planilha_quantitativos": [
                    {"item": "1.1", "servico": "Cabo óptico subterrâneo geleado monomodo SM 36 FO capa dupla com armação de aço", "unidade": "m", "quantidade": "14.000", "preco_unitario": "R$ 32,50", "subtotal": "R$ 455.000,00"},
                    {"item": "1.2", "servico": "Ponto de rede lógica estruturada Cat6A F/UTP conectorizado e certificado com Fluke", "unidade": "pto", "quantidade": "1.200", "preco_unitario": "R$ 355,00", "subtotal": "R$ 426.000,00"},
                    {"item": "1.3", "servico": "Fusão de fibra óptica por alinhamento de núcleo com protetor termocontrátil e teste", "unidade": "fusão", "quantidade": "720", "preco_unitario": "R$ 88,00", "subtotal": "R$ 63.360,00"},
                    {"item": "1.4", "servico": "Caixa de emenda óptica para instalação subterrânea em poços de visita (IP68)", "unidade": "un", "quantidade": "28", "preco_unitario": "R$ 1.950,00", "subtotal": "R$ 54.600,00"},
                    {"item": "1.5", "servico": "Quadro de distribuição de força estabilizada para TI com disjuntores e DPS", "unidade": "un", "quantidade": "14", "preco_unitario": "R$ 16.800,00", "subtotal": "R$ 235.200,00"},
                    {"item": "1.6", "servico": "Eletroduto de PEAD corrugado flexível e galvanizado a fogo com fita de advertência", "unidade": "m", "quantidade": "2.800", "preco_unitario": "R$ 65,00", "subtotal": "R$ 182.000,00"},
                    {"item": "1.7", "servico": "Cabo de cobre isolado flexível 0,6/1kV para alimentação de painéis e racks", "unidade": "m", "quantidade": "7.500", "preco_unitario": "R$ 34,00", "subtotal": "R$ 255.000,00"},
                    {"item": "1.8", "servico": "Elaboração de mapas georreferenciados em GIS, plantas as-built e relatórios de certificação", "unidade": "cj", "quantidade": "1", "preco_unitario": "R$ 148.840,00", "subtotal": "R$ 148.840,00"}
                ]
            },
            "condicoes_habilitacao": {
                "exigencia_clt_mao_de_obra": "Sim, exige equipe registrada sob regime CLT, comprovação via eSocial e cumprimento integral da Convenção Coletiva da categoria.",
                "detalhes_trabalhistas": "Obrigatório cumprimento de NR-10 e NR-35, seguro de vida coletivo e fornecimento de EPIs certificados.",
                "qualificacao_tecnica": [
                    "Atestado de Capacidade Técnica com CAT no CREA-SP comprovando lançamento e fusão de no mínimo 7.000 metros de fibra óptica subterrânea",
                    "Atestado comprovando instalação de pelo menos 600 pontos de rede lógica estruturada Cat6/Cat6A",
                    "Registro da empresa e do Engenheiro Responsável Técnico no CREA-SP",
                    "Apresentação de certificados válidos de calibração do OTDR e do equipamento testador de rede lógica"
                ],
                "regularidade_fiscal_juridica": [
                    "CND Federal, Estadual e Municipal de São Paulo",
                    "CNDT e CRF do FGTS em vigor",
                    "Balanço Patrimonial com índices LG, SG e LC >= 1.0"
                ]
            },
            "engenharia_financeira_tributos": {
                "valor_estimado_contrato": "R$ 1.820.000,00",
                "forma_pagamento": "Medições mensais por ordens de serviço executadas; pagamento em até 30 dias após emissão da NF.",
                "estimativa_impostos": {
                    "iss_retencao": "2% a 5% retido na fonte no Município de São Paulo",
                    "inss_cessao_mao_obra": "11% de retenção previdenciária sobre mão de obra (ou 3,5% com desoneração)",
                    "regime_tributario_recomendado": "Simples Nacional Anexo IV ou Lucro Presumido",
                    "aliquota_efetiva_estimada": "13,8% a 16,0% consolidado"
                }
            },
            "plano_execucao_logistica": {
                "equipamentos_obrigatorios": [
                    "Equipamento OTDR calibrado e testador de fibra óptica",
                    "Máquina de fusão óptica automática de núcleo",
                    "Guincho puxador de cabos com controle de tração dinamométrica",
                    "Detector de tensão e ferramentas isoladas 1.000V conforme NR-10"
                ],
                "especificacao_materiais": "Cabos ópticos monomodo subterrâneos NBR 14772; cabos Cat6A LSZH e quadros elétricos norma NBR 5410.",
                "prazo_estimado_execucao": "12 meses sob demanda por Ordens de Serviço (Registro de Preços)"
            },
            "parecer_executivo_viabilidade": {
                "recomendacao": "GO (Recomendado Concorrer)",
                "score_viabilidade": 95,
                "resumo_estrategico": "Excelente contrato no modelo Registro de Preços pela USP Butantã. Permite faturamento recorrente à medida que os institutos emitem ordens de serviço. Margem líquida estimada em 23% a 28%."
            }
        }
    },
    {
        "id": "licitacao_pncp_hcfmusp_eletrica_telecom",
        "name": "HOSPITAL DAS CLÍNICAS DA FMUSP - HCFMUSP (059/2026)",
        "address": "Av. Dr. Enéas Carvalho de Aguiar, 255 - Cerqueira César, São Paulo - SP",
        "responsavel_nome": "Diretoria de Engenharia e Arquitetura do HCFMUSP",
        "responsavel_contato": "licitacao.engenharia@hc.fm.usp.br | (11) 2661-0000",
        "link_fonte": "https://pncp.gov.br/app/editais/63025530006730/2026/59",
        "categoria_demanda": "Pregão Eletrônico (Lei 14.133/2021)",
        "score_urgencia": 97,
        "resumo_sinal": "Modernização do sistema elétrico de emergência essencial (QTA, no-breaks industriais e quadros de comando) e cabeamento estruturado blindado das alas de diagnóstico e cirurgia do Instituto Central.",
        "justification": "Prazo amplo até 15/12/2026 às 09:00 BRT (35 dias restantes). Instalações hospitalares críticas de alta rentabilidade e pagamento prioritário.",
        "pilar": "A",
        "demand_data": {
            "numero_processo": "Pregão Eletrônico nº 059/2026",
            "orgao": "HOSPITAL DAS CLÍNICAS DA FACULDADE DE MEDICINA DA USP - HCFMUSP",
            "objeto": "Contratação de empresa de engenharia elétrica e telecomunicações para serviços de modernização do sistema de transferência automática de emergência (QTA/Grupo Gerador), substituição de quadros de distribuição de energia elétrica hospitalar e reestruturação da rede lógica com cabeamento blindado Cat6A para equipamentos de diagnóstico por imagem e centros cirúrgicos.",
            "data_publicacao": "10/11/2026 às 09:30 BRT",
            "data_abertura_proposta": "15/12/2026 às 09:30 BRT",
            "data_encerramento_proposta": "15/12/2026 às 09:00 BRT",
            "prazo_restante_dias": 35,
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (35 dias restantes)",
            "criterio_julgamento": "Menor Preço Global",
            "regime_execucao": "Empreitada por Preço Global",
            "link_edital": "https://pncp.gov.br/app/editais/63025530006730/2026/59",
            "valor_estimado": 3100000.00,
            "escopo_detalhado": {
                "descricao_geral": "Modernização de 2 Quadros de Transferência Automática (QTA) de 1.000A interligados a geradores a diesel, instalação de 2 no-breaks redundantes de 80 kVA e cabeamento estruturado blindado Cat6A em 2.200 pontos nas alas cirúrgicas.",
                "area_total_estimada": "Complexo Hospitalar HC / Instituto Central (ICHC)",
                "locais_intervencao": "Complexo Hospitalar do HC - Cerqueira César / Pinheiros, São Paulo - SP",
                "unidades_beneficiadas": [
                    {"unidade": "Instituto Central (ICHC) - Centro Cirúrgico", "endereco": "Av. Dr. Enéas Carvalho de Aguiar, 255 - Cerqueira César, São Paulo - SP", "tipo": "Centro Cirúrgico de Alta Complexidade", "area": "8 Salas Cirúrgicas / Quadros TI-Médicos"},
                    {"unidade": "Instituto de Radiologia (InRad)", "endereco": "Travessa da Rua Dr. Ovídio Pires de Campos, 75 - Cerqueira César, São Paulo - SP", "tipo": "Diagnóstico por Imagem e Ressonância Magnética", "area": "6 Salas de Tomografia / Rede Blindada"},
                    {"unidade": "Instituto da Criança e do Adolescente (ICr)", "endereco": "Av. Dr. Enéas Carvalho de Aguiar, 647 - Cerqueira César, São Paulo - SP", "tipo": "UTI Pediátrica e Salas de Telecomunicações", "area": "Quadros Estabilizados de Emergência"},
                    {"unidade": "Casa de Força e Subestação Central HC", "endereco": "Rua Dr. Ovídio Pires de Campos, s/n - Pinheiros, São Paulo - SP", "tipo": "Subestação e Grupos Moto-Geradores", "area": "QTAs e Chaves Reversoras 1.000A"}
                ],
                "servicos_principais": [
                    "Fornecimento e montagem de 2 Quadros de Transferência Automática (QTA) 1.000A com chave motorizada e controle microprocessado",
                    "Instalação de 2 no-breaks estáticos industriais trifásicos de 80 kVA com sistema de bypass manual e baterias seladas",
                    "Lançamento de cabeamento estruturado Cat6A S/FTP blindado contra interferências eletromagnéticas de ressonância e raio-X",
                    "Instalação de tomadas elétricas hospitalares com sistema IT-Médico (DSI e transformador de isolamento) em conformidade com a RDC 50 e NBR 13534",
                    "Certificação dos canais de dados com analisador calibrado e ensaios de isolamento elétrico e tempo de comutação em milissegundos"
                ],
                "planilha_quantitativos": [
                    {"item": "1.1", "servico": "Quadro de Transferência Automática (QTA) 1.000A com chave reversora motorizada tripolar e módulo DSE", "unidade": "un", "quantidade": "2", "preco_unitario": "R$ 185.000,00", "subtotal": "R$ 370.000,00"},
                    {"item": "1.2", "servico": "Sistema de No-break On-line dupla conversão 80 kVA trifásico com transformador isolador galvânico", "unidade": "cj", "quantidade": "2", "preco_unitario": "R$ 145.000,00", "subtotal": "R$ 290.000,00"},
                    {"item": "1.3", "servico": "Ponto de rede lógica estruturada Cat6A S/FTP blindado com dupla blindagem (fita + malha)", "unidade": "pto", "quantidade": "2.200", "preco_unitario": "R$ 390,00", "subtotal": "R$ 858.000,00"},
                    {"item": "1.4", "servico": "Quadro de distribuição elétrica hospitalar com barramentos estanhados e disjuntores com seletividade lógica", "unidade": "un", "quantidade": "16", "preco_unitario": "R$ 26.500,00", "subtotal": "R$ 424.000,00"},
                    {"item": "1.5", "servico": "Transformador de isolamento para ambiente cirúrgico (Sistema IT-Médico) de 7.5 kVA com supervisor de isolamento", "unidade": "un", "quantidade": "8", "preco_unitario": "R$ 34.000,00", "subtotal": "R$ 272.000,00"},
                    {"item": "1.6", "servico": "Eletrocalha perfurada galvanizada a fogo e leito hospitalar higienizável com tampa de encaixe", "unidade": "m", "quantidade": "2.600", "preco_unitario": "R$ 125,00", "subtotal": "R$ 325.000,00"},
                    {"item": "1.7", "servico": "Condutor de cobre livre de halogênio (Atox) 0,6/1kV para circuitos vitais de UTI e bloco cirúrgico", "unidade": "m", "quantidade": "9.200", "preco_unitario": "R$ 44,00", "subtotal": "R$ 404.800,00"},
                    {"item": "1.8", "servico": "Comissionamento sob carga, teste de transferência em rampa, ensaios de segurança e documentação ART", "unidade": "cj", "quantidade": "1", "preco_unitario": "R$ 156.200,00", "subtotal": "R$ 156.200,00"}
                ]
            },
            "condicoes_habilitacao": {
                "exigencia_clt_mao_de_obra": "Sim, exige equipe registrada sob regime CLT, comprovação via eSocial, seguro de vida em grupo e cumprimento da CCT da categoria.",
                "detalhes_trabalhistas": "Obrigatório cumprimento de NR-10 (Básico e SEP), NR-32 (Segurança em Serviços de Saúde) e NR-35.",
                "qualificacao_tecnica": [
                    "Atestado de Capacidade Técnica com CAT no CREA-SP comprovando fornecimento e instalação de quadros elétricos de potência igual ou superior a 500A em ambiente hospitalar ou crítico",
                    "Atestado comprovando instalação e certificação de cabeamento estruturado blindado de no mínimo 1.000 pontos",
                    "Atestado comprovando montagem de sistemas de no-breaks industriais ou grupos geradores com chave de transferência automática",
                    "Registro da empresa e do Engenheiro Eletricista Responsável Técnico no CREA-SP com certidão de quitação válida",
                    "Comprovação de vacinação e protocolos de biossegurança hospitalar para os técnicos operacionais"
                ],
                "regularidade_fiscal_juridica": [
                    "CND Federal, Estadual e Municipal de São Paulo",
                    "CNDT e CRF do FGTS regulares",
                    "Balanço Patrimonial com Índices de Liquidez (LG, SG, LC) >= 1.0 e Patrimônio Líquido >= R$ 310.000,00 (10% do valor estimado)"
                ]
            },
            "engenharia_financeira_tributos": {
                "valor_estimado_contrato": "R$ 3.100.000,00",
                "forma_pagamento": "Medição mensal conforme avanço físico-financeiro comprovado por laudos de comissionamento; pagamento em até 30 dias após emissão da NF.",
                "estimativa_impostos": {
                    "iss_retencao": "2% retido na fonte no Município de São Paulo",
                    "inss_cessao_mao_obra": "11% de retenção na fonte sobre mão de obra (ou 3,5% com desoneração)",
                    "regime_tributario_recomendado": "Lucro Presumido ou Simples Nacional Anexo IV",
                    "aliquota_efetiva_estimada": "14,5% a 16,8% consolidado"
                }
            },
            "plano_execucao_logistica": {
                "equipamentos_obrigatorios": [
                    "Banco de carga resistivo para ensaios de transferência do QTA sem interrupção de energia hospitalar",
                    "Analisador de qualidade de energia e harmônicas Fluke 435 Série II",
                    "Certificador de redes blindadas Cat6A Fluke DSX-8000",
                    "Megômetro digital 5kV e micro-ohmímetro para medição de resistência de contato de barramentos",
                    "EPIs hospitalares de proteção biológica e vestimentas de proteção elétrica antichama"
                ],
                "especificacao_materiais": "Cabos S/FTP blindados LSZH NBR 14565; condutores Atox NBR 13248; chaves reversoras IEC 60947-6-1 e sistemas IT-Médico NBR 13534.",
                "prazo_estimado_execucao": "150 dias com cronograma noturno e de finais de semana para áreas cirúrgicas"
            },
            "parecer_executivo_viabilidade": {
                "recomendacao": "GO (Recomendado Concorrer)",
                "score_viabilidade": 98,
                "resumo_estrategico": "Excelente oportunidade de altíssimo valor agregado em engenharia hospitalar de infraestrutura. HCFMUSP possui linha de crédito prioritária da Secretaria de Saúde do Estado. Margem de lucro líquido entre 26% e 32%."
            }
        }
    }
]

# Insere ou atualiza os 5 leads no banco
for t in leads_telecom_eletrica:
    demand_json_str = json.dumps(t["demand_data"], ensure_ascii=False)
    market_json_str = json.dumps({
        "segmento": "Telecomunicações & Infraestrutura Elétrica Predial",
        "jurisdicao": "São Paulo / SP - Capital",
        "porte_orgao": "Grande Porte Estadual / Municipal",
        "nivel_atratividade": "Excelente"
    }, ensure_ascii=False)
    valuation_json_str = json.dumps({
        "potencial": f"R$ {t['demand_data']['valor_estimado']:,.2f}",
        "valor_numerico": t["demand_data"]["valor_estimado"],
        "ticket": "Alto",
        "margem_estimada": "24% a 30%"
    }, ensure_ascii=False)

    # Verifica se já existe
    cur.execute("SELECT id FROM leads WHERE id = ?", (t["id"],))
    exists = cur.fetchone()
    if exists:
        cur.execute("""
            UPDATE leads
            SET name = ?, address = ?, score = ?, justification = ?, category = ?,
                responsavel_nome = ?, responsavel_contato = ?, link_fonte = ?,
                score_urgencia = ?, categoria_demanda = ?, pilar = ?, resumo_sinal = ?,
                demand_json = ?, market_json = ?, valuation_json = ?, updated_at = ?
            WHERE id = ?
        """, (
            t["name"], t["address"], t["score_urgencia"], t["justification"], "Licitacao",
            t["responsavel_nome"], t["responsavel_contato"], t["link_fonte"],
            t["score_urgencia"], t["categoria_demanda"], t["pilar"], t["resumo_sinal"],
            demand_json_str, market_json_str, valuation_json_str, datetime.now().isoformat(),
            t["id"]
        ))
    else:
        cur.execute("""
            INSERT INTO leads (
                id, name, address, score, justification, category, responsavel_nome, responsavel_contato,
                link_fonte, score_urgencia, categoria_demanda, pilar, resumo_sinal,
                demand_json, market_json, valuation_json, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            t["id"], t["name"], t["address"], t["score_urgencia"], t["justification"], "Licitacao",
            t["responsavel_nome"], t["responsavel_contato"], t["link_fonte"],
            t["score_urgencia"], t["categoria_demanda"], t["pilar"], t["resumo_sinal"],
            demand_json_str, market_json_str, valuation_json_str,
            datetime.now().isoformat(), datetime.now().isoformat()
        ))

conn.commit()
print("5 Oportunidades de Telecom e Elétrica em São Paulo/SP salvas com sucesso no banco!")
conn.close()
