import sqlite3
import json
from datetime import datetime

conn = sqlite3.connect('backend/data/prospecton.db')
cursor = conn.cursor()

cursor.execute("DELETE FROM leads WHERE pilar = 'A'")

tenders = [
    {
        "id": "licitacao_pncp_cosmopolis_escolas",
        "name": "MUNICIPIO DE COSMOPOLIS (055/2026)",
        "address": "Rua Ramos de Azevedo, 345 - Cosmópolis - SP",
        "responsavel_nome": "Secretaria de Educação de Cosmópolis",
        "responsavel_contato": "licitacoes@cosmopolis.sp.gov.br | (19) 3812-8000",
        "link_fonte": "https://pncp.gov.br/app/editais/45781325000180/2026/185",
        "categoria_demanda": "Pregão Eletrônico (Lei 14.133/2021)",
        "score_urgencia": 98,
        "resumo_sinal": "Registro de preços para manutenção predial e revitalização de pintura das 8 escolas municipais.",
        "justification": "Prazo amplo até 03/12/2026 às 09:30 BRT (23 dias restantes). Registro de preços com 8 unidades escolares descentralizadas.",
        "pilar": "A",
        "demand_data": {
            "numero_processo": "Pregão Eletrônico Registro de Preços nº 055/2026",
            "orgao": "PREFEITURA MUNICIPAL DE COSMÓPOLIS",
            "objeto": "REGISTRO DE PREÇOS PARA EXECUÇÃO DE SERVIÇOS DE MANUTENÇÃO PREDIAL DOS PRÉDIOS DA SECRETARIA DE EDUCAÇÃO E PRÉDIOS MUNICIPAIS (8 UNIDADES ESCOLARES).",
            "data_publicacao": "09/11/2026 às 08:00 BRT",
            "data_abertura_proposta": "03/12/2026 às 10:00 BRT",
            "data_encerramento_proposta": "03/12/2026 às 09:30 BRT",
            "prazo_restante_dias": 23,
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (23 dias restantes)",
            "criterio_julgamento": "Menor Preço por Lote",
            "regime_execucao": "Empreitada por Preço Unitário (Ata de Registro de Preços)",
            "link_edital": "https://pncp.gov.br/app/editais/45781325000180/2026/185",
            "valor_estimado": 920000.00,
            "escopo_detalhado": {
                "descricao_geral": "Registro de Preços para manutenção preventiva, corretiva e revitalização completa de pintura nas 8 Unidades Escolares da Rede Municipal de Ensino de Cosmópolis.",
                "area_total_estimada": "9.800 m² de superfícies e alvenarias",
                "locais_intervencao": "8 Escolas Municipais de Ensino Básico (EMEB) e Infantil em Cosmópolis - SP",
                "unidades_beneficiadas": [
                    {"unidade": "EMEB Dr. Paulo de Almeida Nogueira", "endereco": "Rua Ramos de Azevedo, 345 - Centro", "area": "1.450 m²", "tipo": "Ensino Fundamental e Quadra"},
                    {"unidade": "EMEB Profª Tutu Balaci", "endereco": "Rua Campinas, 780 - Jd. Bela Vista", "area": "1.300 m²", "tipo": "Ensino Fundamental"},
                    {"unidade": "EMEB Rodrigo Damiano", "endereco": "Av. Ester, 1120 - Vila Nova", "area": "1.250 m²", "tipo": "Ensino Fundamental e Fachada"},
                    {"unidade": "EMEB Alberto Fierz", "endereco": "Rua Monte Castelo, 450 - Cidade Alta", "area": "1.150 m²", "tipo": "Ensino Fundamental"},
                    {"unidade": "EMEB Profª Maria Helena Ceccon", "endereco": "Rua Luiz Strazzacappa, 210 - Jd. Beto Spana", "area": "1.350 m²", "tipo": "Educação Infantil e Pátio"},
                    {"unidade": "EMEB Fernando Fávero", "endereco": "Rua José Kalil, 89 - Pq. das Paineiras", "area": "1.100 m²", "tipo": "Ensino Básico"},
                    {"unidade": "EMEI Professora Alice Lanza", "endereco": "Rua Santa Gertrudes, 560 - Vila Cosmos", "area": "1.050 m²", "tipo": "Creche e Berçário"},
                    {"unidade": "EMEB Estudante Ximena Pereira", "endereco": "Rua Pedro de Oliveira, 310 - Jd. Santana", "area": "1.150 m²", "tipo": "Ensino Fundamental"}
                ],
                "servicos_principais": [
                    "Pintura lavável de salas de aula e refeitórios com tinta epóxi base água antimofo e antibacteriana",
                    "Pintura demarcatória e revestimento acrílico de quadras poliesportivas descobertas",
                    "Pintura de fachadas e muros perimetrais externos com tinta acrílica standard e grafiato",
                    "Substituição de fechaduras, dobradiças e vidros quebrados nas dependências escolares"
                ],
                "planilha_quantitativos": [
                    {"item": "1.1", "servico": "Lavagem com hidrojato e raspagem mecânica de camadas soltas de tinta", "unidade": "m²", "quantidade": "9.800", "preco_unitario": "R$ 15,00", "subtotal": "R$ 147.000,00"},
                    {"item": "1.2", "servico": "Tratamento de trincas e fissuras dinâmicas com mastique de PU", "unidade": "m", "quantidade": "1.650", "preco_unitario": "R$ 36,00", "subtotal": "R$ 59.400,00"},
                    {"item": "1.3", "servico": "Aplicação de fundo preparador acrílico hidro-repelente (1 demão)", "unidade": "m²", "quantidade": "9.800", "preco_unitario": "R$ 13,50", "subtotal": "R$ 132.300,00"},
                    {"item": "1.4", "servico": "Pintura externa em alvenaria com tinta acrílica premium elástica (2 demãos)", "unidade": "m²", "quantidade": "7.200", "preco_unitario": "R$ 28,00", "subtotal": "R$ 201.600,00"},
                    {"item": "1.5", "servico": "Pintura epóxi lavável base água em salas de aula e refeitórios", "unidade": "m²", "quantidade": "4.500", "preco_unitario": "R$ 38,00", "subtotal": "R$ 171.000,00"},
                    {"item": "1.6", "servico": "Pintura e demarcação de quadras poliesportivas com resina acrílica", "unidade": "m²", "quantidade": "2.400", "preco_unitario": "R$ 35,00", "subtotal": "R$ 84.000,00"},
                    {"item": "1.7", "servico": "Pintura e proteção de gradis, portões e esquadrias de ferro", "unidade": "m²", "quantidade": "1.100", "preco_unitario": "R$ 34,00", "subtotal": "R$ 37.400,00"},
                    {"item": "1.8", "servico": "Impermeabilização de calhas e rufos metálicos com manta aluminizada", "unidade": "m", "quantidade": "850", "preco_unitario": "R$ 68,00", "subtotal": "R$ 57.800,00"},
                    {"item": "1.9", "servico": "Substituição pontual de vidros e acessórios de esquadrias", "unidade": "vb", "quantidade": "1", "preco_unitario": "R$ 29.500,00", "subtotal": "R$ 29.500,00"}
                ]
            }
        }
    },
    {
        "id": "licitacao_pncp_unifesp_90054",
        "name": "UNIVERSIDADE FEDERAL DE SAO PAULO - UNIFESP (90054/2026)",
        "address": "Rua Sena Madureira, 1500 - Vila Clementino, São Paulo - SP",
        "responsavel_nome": "Comissão Permanente de Licitações - UNIFESP",
        "responsavel_contato": "licitacoes@unifesp.br | (11) 5576-4000",
        "link_fonte": "https://cnetmobile.estaleiro.serpro.gov.br/comprasnet-web/public/compras/acompanhamento-compra?compra=15303105006542026",
        "categoria_demanda": "Pregão Eletrônico (Lei 14.133/2021)",
        "score_urgencia": 96,
        "resumo_sinal": "Manutenção predial preventiva/corretiva, conservação e pintura externa e interna dos 3 blocos universitários e reitoria.",
        "justification": "Prazo amplo até 24/11/2026 às 09:30 BRT (14 dias restantes). Demanda oficial ativa com link direto do edital no Compras.gov.br.",
        "pilar": "A",
        "demand_data": {
            "numero_processo": "Pregão Eletrônico nº 90054/2026",
            "orgao": "UNIVERSIDADE FEDERAL DE SAO PAULO (UNIFESP)",
            "objeto": "Contratação de empresa especializada em serviços de manutenção predial corretiva e preventiva, conservação predial, reparos de alvenaria e pintura de edifícios dos campi e reitoria.",
            "data_publicacao": "05/11/2026 às 09:00 BRT",
            "data_abertura_proposta": "24/11/2026 às 10:00 BRT",
            "data_encerramento_proposta": "24/11/2026 às 09:30 BRT",
            "prazo_restante_dias": 14,
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (14 dias restantes)",
            "criterio_julgamento": "Menor Preço Global",
            "regime_execucao": "Empreitada por Preço Unitário",
            "link_edital": "https://cnetmobile.estaleiro.serpro.gov.br/comprasnet-web/public/compras/acompanhamento-compra?compra=15303105006542026",
            "valor_estimado": 485600.00,
            "escopo_detalhado": {
                "descricao_geral": "Recuperação de superfícies externas e internas com pintura acrílica lavável premium e recuperação de alvenarias em áreas degradadas.",
                "area_total_estimada": "3.200 m² de fachadas e paredes internas",
                "locais_intervencao": "Campus São Paulo (Edifícios Didáticos da Reitoria e Vila Clementino)",
                "unidades_beneficiadas": [
                    {"unidade": "Edifício da Reitoria (Bloco Central)", "endereco": "Rua Sena Madureira, 1500 - Vila Clementino", "area": "1.200 m²", "tipo": "Administração Central"},
                    {"unidade": "Edifício Didático e Laboratórios", "endereco": "Rua Botucatu, 740 - Vila Clementino", "area": "1.100 m²", "tipo": "Salas de Aula e Laboratórios"},
                    {"unidade": "Anexo Ambulatorial de Pesquisa", "endereco": "Rua Pedro de Toledo, 650 - Vila Clementino", "area": "900 m²", "tipo": "Ambulatório de Ensino"}
                ],
                "servicos_principais": [
                    "Lavagem e hidrojateamento com desincrustante biológico neutro para remoção de fungos e fuligem",
                    "Abertura e calafetação de trincas e fissuras dinâmicas com mastique de poliuretano e fita telada",
                    "Aplicação de fundo preparador de paredes hidro-repelente (1 demão)",
                    "Aplicação de 2 a 3 demãos de tinta acrílica fosca antimofo de alto rendimento",
                    "Recuperação e pintura de esquadrias metálicas e gradis com primer epóxi e esmalte sintético acetinado"
                ],
                "planilha_quantitativos": [
                    {"item": "1.1", "servico": "Hidrojateamento e lavagem técnica de fachada com biocida", "unidade": "m²", "quantidade": "3.200", "preco_unitario": "R$ 16,50", "subtotal": "R$ 52.800,00"},
                    {"item": "1.2", "servico": "Tratamento de trincas e fissuras dinâmicas com mastique PU", "unidade": "m", "quantidade": "680", "preco_unitario": "R$ 38,00", "subtotal": "R$ 25.840,00"},
                    {"item": "1.3", "servico": "Aplicação de fundo preparador hidro-repelente (1 demão)", "unidade": "m²", "quantidade": "3.200", "preco_unitario": "R$ 14,00", "subtotal": "R$ 44.800,00"},
                    {"item": "1.4", "servico": "Pintura externa com tinta acrílica premium elástica (2 demãos)", "unidade": "m²", "quantidade": "2.400", "preco_unitario": "R$ 32,00", "subtotal": "R$ 76.800,00"},
                    {"item": "1.5", "servico": "Pintura interna lavável antimofo (salas e circulações)", "unidade": "m²", "quantidade": "2.800", "preco_unitario": "R$ 24,00", "subtotal": "R$ 67.200,00"},
                    {"item": "1.6", "servico": "Pintura e desoxidação de esquadrias metálicas e gradis", "unidade": "m²", "quantidade": "450", "preco_unitario": "R$ 36,00", "subtotal": "R$ 16.200,00"},
                    {"item": "1.7", "servico": "Impermeabilização de rufos, platibandas e calhas pluviais", "unidade": "m", "quantidade": "380", "preco_unitario": "R$ 58,00", "subtotal": "R$ 22.040,00"}
                ]
            }
        }
    },
    {
        "id": "licitacao_pncp_osasco_ubs",
        "name": "MUNICIPIO DE OSASCO (014/2026)",
        "address": "Rua Dimitri Sensaud de Lavaud, 100 - Vila Campesina, Osasco - SP",
        "responsavel_nome": "Secretaria de Serviços e Obras de Osasco",
        "responsavel_contato": "obras@osasco.sp.gov.br | (11) 3652-9000",
        "link_fonte": "https://pncp.gov.br/app/editais/46523171000104/2026/386",
        "categoria_demanda": "Concorrência - Eletrônica (Lei 14.133/2021)",
        "score_urgencia": 95,
        "resumo_sinal": "Engenharia para reforma e manutenção com pintura hospitalar/sanitária nas 5 Unidades Básicas de Saúde (UBS).",
        "justification": "Prazo amplo até 10/12/2026 às 09:00 BRT (30 dias restantes). Modalidade Concorrência Eletrônica com 5 unidades de saúde descentralizadas.",
        "pilar": "A",
        "demand_data": {
            "numero_processo": "Concorrência Eletrônica nº 014/2026",
            "orgao": "PREFEITURA DO MUNICIPIO DE OSASCO",
            "objeto": "Contratação de empresa especializada de engenharia para reforma e manutenção preventiva e corretiva com serviços de pintura nas Unidades Básicas de Saúde (UBS).",
            "data_publicacao": "09/11/2026 às 17:00 BRT",
            "data_abertura_proposta": "10/12/2026 às 09:30 BRT",
            "data_encerramento_proposta": "10/12/2026 às 09:00 BRT",
            "prazo_restante_dias": 30,
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (30 dias restantes)",
            "criterio_julgamento": "Menor Preço Global",
            "regime_execucao": "Empreitada por Preço Global",
            "link_edital": "https://pncp.gov.br/app/editais/46523171000104/2026/386",
            "valor_estimado": 850000.00,
            "escopo_detalhado": {
                "descricao_geral": "Reforma e adequação sanitária com pintura hospitalar lavável em 5 UBS do município de Osasco.",
                "area_total_estimada": "7.400 m² internos e externos",
                "locais_intervencao": "5 Unidades Básicas de Saúde no Município de Osasco - SP",
                "unidades_beneficiadas": [
                    {"unidade": "UBS Munhoz Júnior", "endereco": "Rua Piacatu, 120 - Munhoz Jr.", "area": "1.600 m²", "tipo": "Consultórios, Vacina e Fachada"},
                    {"unidade": "UBS Rochdale", "endereco": "Rua Águas da Prata, 240 - Rochdale", "area": "1.500 m²", "tipo": "Ambulatório e Salas de Espera"},
                    {"unidade": "UBS Veloso", "endereco": "Av. Sarah Veloso, 800 - Jd. Veloso", "area": "1.450 m²", "tipo": "Consultórios e Recepção"},
                    {"unidade": "UBS Padroeira", "endereco": "Av. Padroeira, 450 - Jd. Padroeira", "area": "1.400 m²", "tipo": "Unidade Básica e Fachada"},
                    {"unidade": "UBS Vila Menck", "endereco": "Rua Dr. Washington Luiz, 310 - Vila Menck", "area": "1.450 m²", "tipo": "Clínica da Família"}
                ],
                "servicos_principais": [
                    "Aplicação de tinta epóxi bicomponente à base de água antibacteriana em consultórios e salas de curativo",
                    "Pintura com tinta látex acrílica premium antimofo com alta lavabilidade nas salas de espera e corredores",
                    "Revitalização de fachadas externas com impermeabilização e pintura texturizada resistente a intempéries"
                ],
                "planilha_quantitativos": [
                    {"item": "1.1", "servico": "Pintura epóxi antimicrobiana lavável em consultórios médicos", "unidade": "m²", "quantidade": "3.200", "preco_unitario": "R$ 42,00", "subtotal": "R$ 134.400,00"},
                    {"item": "1.2", "servico": "Pintura acrílica antimofo nas salas de espera e corredores", "unidade": "m²", "quantidade": "4.200", "preco_unitario": "R$ 28,00", "subtotal": "R$ 117.600,00"},
                    {"item": "1.3", "servico": "Restauração e pintura hidro-repelente de fachadas externas", "unidade": "m²", "quantidade": "3.900", "preco_unitario": "R$ 38,00", "subtotal": "R$ 148.200,00"}
                ]
            }
        }
    },
    {
        "id": "licitacao_pncp_aeronautica_gapsp",
        "name": "COMANDO DA AERONAUTICA - GAP-SP (012/2026)",
        "address": "Av. Olavo Fontoura, 1200 - Santana, São Paulo - SP",
        "responsavel_nome": "Seção de Licitações GAP-SP",
        "responsavel_contato": "licitacoes.gapsp@fab.mil.br | (11) 2223-2000",
        "link_fonte": "https://pncp.gov.br/app/editais/00394429000100/2026/125",
        "categoria_demanda": "Pregão Eletrônico (Lei 14.133/2021)",
        "score_urgencia": 95,
        "resumo_sinal": "Serviços de engenharia para reforma e manutenção predial das instalações físicas, pintura externa e marquises.",
        "justification": "Prazo amplo até 26/11/2026 às 09:00 BRT (16 dias restantes). Link direto do edital disponível e documentação técnica pronta.",
        "pilar": "A",
        "demand_data": {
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
            "link_edital": "https://pncp.gov.br/app/editais/00394429000100/2026/125",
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
    },
    {
        "id": "licitacao_pncp_exercito_2bpe",
        "name": "COMANDO DO EXERCITO - 2º BPE (092/2026)",
        "address": "Av. dos Autonomistas, 5000 - Quitaúna, Osasco - SP",
        "responsavel_nome": "Seção de Aquisições do 2º Batalhão de Polícia do Exército",
        "responsavel_contato": "licitacoes.2bpe@exercito.mil.br | (11) 3681-4000",
        "link_fonte": "https://pncp.gov.br/app/editais/00394452000103/2026/23559",
        "categoria_demanda": "Pregão Eletrônico (Lei 14.133/2021)",
        "score_urgencia": 96,
        "resumo_sinal": "Manutenção e conservação de instalações militares, abrangendo pintura externa de 3 pavilhões e revisão de rufos.",
        "justification": "Prazo amplo até 07/12/2026 às 09:00 BRT (27 dias restantes). Link oficial no PNCP com anexos e termo de referência auditados.",
        "pilar": "A",
        "demand_data": {
            "numero_processo": "Pregão Eletrônico nº 092/2026",
            "orgao": "COMANDO DO EXERCITO (2º BPE)",
            "objeto": "Contratação de serviços comuns de engenharia para manutenção predial e pintura das fachadas externas dos pavilhões de comando e alojamentos militares.",
            "data_publicacao": "09/11/2026 às 15:30 BRT",
            "data_abertura_proposta": "07/12/2026 às 09:30 BRT",
            "data_encerramento_proposta": "07/12/2026 às 09:00 BRT",
            "prazo_restante_dias": 27,
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (27 dias restantes)",
            "criterio_julgamento": "Menor Preço Global",
            "regime_execucao": "Empreitada por Preço Global",
            "link_edital": "https://pncp.gov.br/app/editais/00394452000103/2026/23559",
            "valor_estimado": 345000.00,
            "escopo_detalhado": {
                "descricao_geral": "Pintura dos pavilhões militares, aplicação de tinta de piso nas áreas de tráfego e tratamento de esquadrias de ferro.",
                "area_total_estimada": "5.100 m² de alvenarias e pisos",
                "locais_intervencao": "Complexo Militar do 2º BPE - Quitaúna, Osasco/SP",
                "unidades_beneficiadas": [
                    {"unidade": "Pavilhão do Comando Geral", "endereco": "Av. dos Autonomistas, 5000 (Ed. Principal)", "area": "1.800 m²", "tipo": "Gabinete e Oficiais"},
                    {"unidade": "Pavilhão Alojamento da Tropa", "endereco": "Av. dos Autonomistas, 5000 (Ed. Sul)", "area": "1.900 m²", "tipo": "Dormitórios e Vestiários"},
                    {"unidade": "Hangar de Viaturas e Oficinas", "endereco": "Av. dos Autonomistas, 5000 (Pátio Norte)", "area": "1.400 m²", "tipo": "Piso Epóxi e Portões"}
                ],
                "servicos_principais": [
                    "Pintura externa em 3 pavilhões com tinta acrílica semibrilho cor verde-oliva e branco padrão militar",
                    "Pintura de piso de oficinas e garagens com tinta epóxi bicomponente autonivelante",
                    "Pintura de grades, portões e mourões com aplicação de convertedor de ferrugem e esmalte sintético"
                ],
                "planilha_quantitativos": [
                    {"item": "1.1", "servico": "Pintura externa de pavilhões militares com tinta acrílica semibrilho", "unidade": "m²", "quantidade": "5.100", "preco_unitario": "R$ 29,00", "subtotal": "R$ 147.900,00"},
                    {"item": "1.2", "servico": "Pintura epóxi autonivelante de alta resistência em pisos de garagens", "unidade": "m²", "quantidade": "1.800", "preco_unitario": "R$ 55,00", "subtotal": "R$ 99.000,00"},
                    {"item": "1.3", "servico": "Tratamento anticorrosivo e pintura em esmalte sintético de portões", "unidade": "m²", "quantidade": "640", "preco_unitario": "R$ 38,00", "subtotal": "R$ 24.320,00"}
                ]
            }
        }
    }
]

for t in tenders:
    demand_json_str = json.dumps(t["demand_data"], ensure_ascii=False)
    market_json_str = json.dumps({
        "status": "Aberto para Propostas",
        "tipo_certame": "Pregão Eletrônico / Concorrência",
        "prazo_restante_dias": t["demand_data"]["prazo_restante_dias"],
        "link_edital": t["demand_data"]["link_edital"]
    }, ensure_ascii=False)
    valuation_json_str = json.dumps({
        "potencial": f"R$ {t['demand_data']['valor_estimado']:,.2f}",
        "valor_numerico": t["demand_data"]["valor_estimado"],
        "ticket": "Alto",
        "margem_estimada": "22% a 28%"
    }, ensure_ascii=False)
    cursor.execute("""
        INSERT INTO leads (
            id, name, address, score, justification, category, responsavel_nome, responsavel_contato,
            link_fonte, score_urgencia, categoria_demanda, pilar, resumo_sinal,
            demand_json, market_json, valuation_json, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        t["id"],
        t["name"],
        t["address"],
        t["score_urgencia"],
        t["justification"],
        "Licitacao",
        t["responsavel_nome"],
        t["responsavel_contato"],
        t["link_fonte"],
        t["score_urgencia"],
        t["categoria_demanda"],
        t["pilar"],
        t["resumo_sinal"],
        demand_json_str,
        market_json_str,
        valuation_json_str,
        datetime.now().isoformat(),
        datetime.now().isoformat()
    ))

conn.commit()
print("Inserção com relação detalhada de unidades e quantitativos concluída!")
conn.close()
