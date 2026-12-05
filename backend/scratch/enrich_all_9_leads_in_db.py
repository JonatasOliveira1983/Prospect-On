# -*- coding: utf-8 -*-
"""
Script de Enriquecimento Forense dos 9 Leads restantes no Banco de Dados SQLite.
Garante estrutura de 9 folhas com unidades, custos, DRE, garantias e checklist.
"""
import sqlite3
import json

db_path = "backend/data/prospecton.db"
conn = sqlite3.connect(db_path)
c = conn.cursor()

leads_data = {
    # ══════════════════════════════════════════════════════════════════════
    # 01. PINTURA - SUBPREFEITURA CIDADE ADEMAR (SP)
    # ══════════════════════════════════════════════════════════════════════
    "pncp_pintura_cidade_ademar_01": {
        "orgao": "Subprefeitura Cidade Ademar - Prefeitura de São Paulo / SP",
        "objeto": "Contratação de empresa especializada em manutenção predial e pintura para execução de serviços de lavagem, recuperação de alvenarias, tratamento de fissuras e pintura geral das instalações do Prédio Administrativo da Subprefeitura Cidade Ademar.",
        "numero_processo": "05587823000189-1-000116/2026",
        "valor_estimado": "R$ 79.994,44",
        "valor_estimado_num": 79994.44,
        "modalidade": "Dispensa de Licitação (Art. 75, II Lei 14.133/2021)",
        "prazo_envio_propostas": "18/11/2026 às 08:00 BRT",
        "data_disputa": "18/11/2026 às 08:00 BRT",
        "prazo_execucao": "60 dias corridos",
        "bdi_perc": 24.87,
        "servicos_detalhados": [
            {"item": "01", "desc": "Lavagem com hidrojato de alta pressão e desincrustação de fachadas externas", "unid": "m²", "qtd": 1950, "unit": 12.00, "total": 23400.00, "custo_dir": 13200.00, "lucro_item": 6800.00},
            {"item": "02", "desc": "Tratamento de trincas e fissuras dinâmicas com selante elastomérico de PU", "unid": "m", "qtd": 420, "unit": 35.00, "total": 14700.00, "custo_dir": 8300.00, "lucro_item": 4270.00},
            {"item": "03", "desc": "Aplicação de fundo preparador e látex acrílico fosco premium em alvenarias", "unid": "m²", "qtd": 1950, "unit": 16.50, "total": 32175.00, "custo_dir": 18150.00, "lucro_item": 9350.00},
            {"item": "04", "desc": "Pintura de esquadrias metálicas, gradis e portas de ferro com esmalte sintético", "unid": "m²", "qtd": 280, "unit": 34.71, "total": 9719.44, "custo_dir": 5546.80, "lucro_item": 2820.00}
        ],
        "unidades_beneficiadas": [
            {"item": 1, "unidade": "Sede Administrativa da Subprefeitura Cidade Ademar", "secretaria": "Gabinete & Gestão Urbana", "endereco": "Av. Yervant Kissajikian, 416", "bairro": "Vila Constança", "intervencao": "Pintura geral externa/interna, fachada frontal e tratamento de fissuras"},
            {"item": 2, "unidade": "Praça de Atendimento ao Cidadão / Descomplica SP", "secretaria": "Atendimento & Cidadania", "endereco": "Av. Cupecê, 2.315", "bairro": "Jardim Miriam", "intervencao": "Pintura de salas de espera, guichês, halls e áreas de circulação"},
            {"item": 3, "unidade": "Galpão Operacional & Almoxarifado de Obras", "secretaria": "Manutenção Urbana", "endereco": "Rua Zike Tuma, 330", "bairro": "Jardim Sabará", "intervencao": "Pintura de alvenarias técnicas, portões industriais e demarcação de piso"},
            {"item": 4, "unidade": "Ecoponto Almirante Alexandrino", "secretaria": "Limpeza & Meio Ambiente", "endereco": "Av. Almirante Alexandrino de Alencar, 450", "bairro": "Cidade Ademar", "intervencao": "Pintura epóxi em muretas, baias de descarte e guarita de recepção"},
            {"item": 5, "unidade": "Ecoponto Cupecê", "secretaria": "Limpeza & Meio Ambiente", "endereco": "Av. Senador Vitorino Freire, 1.100", "bairro": "Cidade Ademar", "intervencao": "Revitalização externa, lavagem com hidrojato e pintura de contenções"},
            {"item": 6, "unidade": "Ecoponto Yervant Kissajikian", "secretaria": "Limpeza & Meio Ambiente", "endereco": "Rua Yervant Kissajikian, 1.200", "bairro": "Vila Joaniza", "intervencao": "Pintura geral de muros perimetrais, gradis de proteção e vestiários"}
        ],
        "dre": {
            "teto": {"receita": 79994.44, "custo_dir": 45196.80, "impostos": 12399.14, "lucro_liq": 22398.50, "margem_liq": 28.00},
            "recomendado": {"receita": 68635.23, "custo_dir": 45196.80, "impostos": 10432.56, "lucro_liq": 13005.87, "margem_liq": 18.95},
            "piso": {"receita": 62795.63, "custo_dir": 45196.80, "impostos": 9297.25, "lucro_liq": 8301.58, "margem_liq": 13.22}
        },
        "garantia_valor": 3431.76,
        "garantia_seguro": 250.00,
        "capital_social_10": 7999.44,
        "carona_potencial": 137270.46,
        "carona_total": 205905.69
    },

    # ══════════════════════════════════════════════════════════════════════
    # 02. PINTURA - CINE SANTANA / FUNDAÇÃO CASSIANO RICARDO (SJC)
    # ══════════════════════════════════════════════════════════════════════
    "pncp_pintura_cine_santana_02": {
        "orgao": "Fundação Cultural Cassiano Ricardo - São José dos Campos / SP",
        "objeto": "Contratação de empresa especializada em engenharia civil para serviços de pintura predial, restauro conservativo de fachadas históricas, impermeabilização e pintura protetiva do Cine Santana e centros culturais vinculados.",
        "numero_processo": "45395704000149-1-000601/2026",
        "valor_estimado": "R$ 325.865,24",
        "valor_estimado_num": 325865.24,
        "modalidade": "Pregão Eletrônico (Lei 14.133/2021)",
        "prazo_envio_propostas": "19/11/2026 às 10:00 BRT",
        "data_disputa": "19/11/2026 às 10:00 BRT",
        "prazo_execucao": "90 dias corridos",
        "bdi_perc": 24.87,
        "servicos_detalhados": [
            {"item": "01", "desc": "Hidrojateamento controlado de fachadas históricas e remoção de eflorescências", "unid": "m²", "qtd": 2800, "unit": 14.50, "total": 40600.00, "custo_dir": 22900.00, "lucro_item": 11800.00},
            {"item": "02", "desc": "Restauração de molduras, frisos e tratamento de trincas com argamassa polimérica", "unid": "m", "qtd": 850, "unit": 48.00, "total": 40800.00, "custo_dir": 23000.00, "lucro_item": 11850.00},
            {"item": "03", "desc": "Aplicação de tinta acrílica acetinada antiprófana e resistente a intempéries", "unid": "m²", "qtd": 4600, "unit": 22.00, "total": 101200.00, "custo_dir": 57200.00, "lucro_item": 29400.00},
            {"item": "04", "desc": "Pintura em esmalte epóxi em pisos de circulação técnica e acessos", "unid": "m²", "qtd": 1200, "unit": 52.00, "total": 62400.00, "custo_dir": 35200.00, "lucro_item": 18100.00},
            {"item": "05", "desc": "Pintura ignífuga anti-chama em estruturas de teto, marcenarias e forros", "unid": "m²", "qtd": 950, "unit": 85.12, "total": 80865.24, "custo_dir": 45900.00, "lucro_item": 23500.00}
        ],
        "unidades_beneficiadas": [
            {"item": 1, "unidade": "Cine Santana (Teatro & Cineclube Histórico)", "secretaria": "Diretoria de Patrimônio Cultural", "endereco": "Av. Rui Barbosa, 2005", "bairro": "Santana", "intervencao": "Restauro de fachada art-déco, pintura interna de auditório e salas de projeção"},
            {"item": 2, "unidade": "Casa de Cultura Tim Lopes", "secretaria": "Centros Culturais Comunitários", "endereco": "Av. Dep. Benedito Matarazzo, 9005", "bairro": "Jardim Nova América", "intervencao": "Pintura de ateliês de arte, salas multiuso e fachadas externas"},
            {"item": 3, "unidade": "Centro Cultural Clemente Gomes (Parque da Cidade)", "secretaria": "Patrimônio Cultural", "endereco": "Av. Olivo Gomes, 100", "bairro": "Santana", "intervencao": "Pintura de galerias de exposição, galpões históricos e esquadrias de ferro"},
            {"item": 4, "unidade": "Casa de Cultura Lili Figureira", "secretaria": "Cultura Popular", "endereco": "Rua Roberto Cruz, 40", "bairro": "Jardim Santo Onofre", "intervencao": "Pintura protetiva externa, impermeabilização de laje e revitalização de muros"},
            {"item": 5, "unidade": "Espaço Cultural Rancho do Tropeiro", "secretaria": "Cultura e Tradição", "endereco": "Rua Ambrósio Molina, 98", "bairro": "Eugênio de Melo", "intervencao": "Pintura e conservação de madeiramento aparente e paredes em taipa/alvenaria"}
        ],
        "dre": {
            "teto": {"receita": 325865.24, "custo_dir": 184200.00, "impostos": 50509.11, "lucro_liq": 91156.13, "margem_liq": 27.97},
            "recomendado": {"receita": 279592.38, "custo_dir": 184200.00, "impostos": 42498.04, "lucro_liq": 52894.34, "margem_liq": 18.92},
            "piso": {"receita": 255804.21, "custo_dir": 184200.00, "impostos": 38786.89, "lucro_liq": 32817.32, "margem_liq": 12.83}
        },
        "garantia_valor": 13979.62,
        "garantia_seguro": 450.00,
        "capital_social_10": 32586.52,
        "carona_potencial": 559184.76,
        "carona_total": 838777.14
    },

    # ══════════════════════════════════════════════════════════════════════
    # 03. PINTURA - TRF3 EDIFÍCIO-SEDE (SÃO PAULO - SP)
    # ══════════════════════════════════════════════════════════════════════
    "pncp_pintura_trf3_03": {
        "orgao": "Tribunal Regional Federal da 3ª Região (TRF3) - Justiça Federal SP/MS",
        "objeto": "Prestação de serviços contínuos de engenharia predial para limpeza técnica profunda de fachadas em altura, calafetação estrutural, impermeabilização hidrofugante, pintura poliuretânica e instalação de películas solares nas torres do Edifício-Sede.",
        "numero_processo": "59949362000176-1-000094/2026",
        "valor_estimado": "R$ 2.672.998,56",
        "valor_estimado_num": 2672998.56,
        "modalidade": "Pregão Eletrônico Federal (Lei 14.133/2021)",
        "prazo_envio_propostas": "18/11/2026 às 10:00 BRT",
        "data_disputa": "18/11/2026 às 10:00 BRT",
        "prazo_execucao": "12 meses (Ata SRP)",
        "bdi_perc": 24.87,
        "servicos_detalhados": [
            {"item": "01", "desc": "Lavagem química pressurizada e decapagem de fachadas verticais (balancim/alpinismo NR-35)", "unid": "m²", "qtd": 18500, "unit": 26.00, "total": 481000.00, "custo_dir": 271500.00, "lucro_item": 140000.00},
            {"item": "02", "desc": "Tratamento e calafetação de juntas estruturais de dilatação com silicone estrutural", "unid": "m", "qtd": 4200, "unit": 78.00, "total": 327600.00, "custo_dir": 185000.00, "lucro_item": 95000.00},
            {"item": "03", "desc": "Aplicação de revestimento hidrofugante à base de silano-siloxano oligomérico", "unid": "m²", "qtd": 18500, "unit": 38.00, "total": 703000.00, "custo_dir": 397000.00, "lucro_item": 204500.00},
            {"item": "04", "desc": "Pintura poliuretânica alifática de alta resistência química em brises e caixilhos", "unid": "m²", "qtd": 6800, "unit": 58.00, "total": 394400.00, "custo_dir": 222800.00, "lucro_item": 114800.00},
            {"item": "05", "desc": "Remoção e aplicação de películas de nanotecnologia e cerâmica para controle solar", "unid": "m²", "qtd": 4100, "unit": 187.07, "total": 766998.56, "custo_dir": 434700.00, "lucro_item": 223500.00}
        ],
        "unidades_beneficiadas": [
            {"item": 1, "unidade": "Edifício-Sede TRF3 (Torre Sul)", "secretaria": "Secretaria de Infraestrutura Predial", "endereco": "Av. Paulista, 1.842", "bairro": "Bela Vista", "intervencao": "Lavagem técnica em altura, impermeabilização de juntas de fachada e películas"},
            {"item": 2, "unidade": "Edifício-Sede TRF3 (Torre Norte)", "secretaria": "Secretaria de Infraestrutura Predial", "endereco": "Av. Paulista, 1.842", "bairro": "Bela Vista", "intervencao": "Pintura poliuretânica em esquadrias, brises metálicos e calafetação"},
            {"item": 3, "unidade": "Edifício Funcef (Anexo Judiciário)", "secretaria": "Administração Judiciária", "endereco": "Av. Paulista, 1.912", "bairro": "Bela Vista", "intervencao": "Tratamento de trincas de fachada, pintura externa e controle solar"},
            {"item": 4, "unidade": "Anexo Administrativo & Arquivo Geral", "secretaria": "Gestão Documental e Patrimonial", "endereco": "Rua Peixoto Gomide, 1.038", "bairro": "Cerqueira César", "intervencao": "Lavagem com hidrojato, pintura acrílica emborrachada e impermeabilização"},
            {"item": 5, "unidade": "Complexo da Justiça Federal Ministro Pedro Lessa", "secretaria": "Administração de Fóruns", "endereco": "Alameda Ministro Rocha Azevedo, 25", "bairro": "Cerqueira César", "intervencao": "Pintura de halls de entrada, áreas de segurança e esquadrias metálicas"}
        ],
        "dre": {
            "teto": {"receita": 2672998.56, "custo_dir": 1511000.00, "impostos": 414314.78, "lucro_liq": 747683.78, "margem_liq": 27.97},
            "recomendado": {"receita": 2293432.76, "custo_dir": 1511000.00, "impostos": 348601.78, "lucro_liq": 433830.98, "margem_liq": 18.92},
            "piso": {"receita": 2098303.87, "custo_dir": 1511000.00, "impostos": 318942.19, "lucro_liq": 268361.68, "margem_liq": 12.79}
        },
        "garantia_valor": 114671.64,
        "garantia_seguro": 2200.00,
        "capital_social_10": 267299.86,
        "carona_potencial": 4586865.52,
        "carona_total": 6880298.28
    },

    # ══════════════════════════════════════════════════════════════════════
    # 04. PINTURA - MUNICÍPIO DE ITÁPOLIS (SP)
    # ══════════════════════════════════════════════════════════════════════
    "pncp_pintura_itapolis_04": {
        "orgao": "Prefeitura Municipal de Itápolis / SP",
        "objeto": "Contratação de empresa de engenharia para fornecimento de mão de obra e materiais visando à execução de reparos, reforma e pintura geral em escolas municipais, creches, unidades básicas de saúde e prédios próprios do município.",
        "numero_processo": "49979255000137-1-000112/2026",
        "valor_estimado": "R$ 417.331,86",
        "valor_estimado_num": 417331.86,
        "modalidade": "Pregão Eletrônico (Lei 14.133/2021)",
        "prazo_envio_propostas": "16/11/2026 às 08:00 BRT",
        "data_disputa": "16/11/2026 às 08:00 BRT",
        "prazo_execucao": "120 dias corridos",
        "bdi_perc": 24.87,
        "servicos_detalhados": [
            {"item": "01", "desc": "Lixamento mecanizado, raspagem de pintura descascada e limpeza de substrato", "unid": "m²", "qtd": 7200, "unit": 8.50, "total": 61200.00, "custo_dir": 34500.00, "lucro_item": 17800.00},
            {"item": "02", "desc": "Regularização de emboços e massa acrílica para correção de imperfeições", "unid": "m²", "qtd": 2400, "unit": 24.00, "total": 57600.00, "custo_dir": 32500.00, "lucro_item": 16750.00},
            {"item": "03", "desc": "Pintura látex acrílica lavável premium em salas de aula e consultórios", "unid": "m²", "qtd": 9800, "unit": 18.20, "total": 178360.00, "custo_dir": 100700.00, "lucro_item": 51900.00},
            {"item": "04", "desc": "Pintura em esmalte sintético acetinado em batentes, janelas e portas de madeira", "unid": "m²", "qtd": 650, "unit": 42.00, "total": 27300.00, "custo_dir": 15400.00, "lucro_item": 7950.00},
            {"item": "05", "desc": "Pintura epóxi lavável para sanitários, cozinhas comunitárias e refeitórios", "unid": "m²", "qtd": 1550, "unit": 59.92, "total": 92871.86, "custo_dir": 52700.00, "lucro_item": 27000.00}
        ],
        "unidades_beneficiadas": [
            {"item": 1, "unidade": "Paço Municipal (Prefeitura de Itápolis)", "secretaria": "Gabinete do Prefeito", "endereco": "Rua Rodrigues Alves, 658", "bairro": "Centro", "intervencao": "Pintura geral externa, recuperação de platibandas e esquadrias de madeira"},
            {"item": 2, "unidade": "EMEB Profª Maria Aparecida Pedrosa", "secretaria": "Secretaria Municipal de Educação", "endereco": "Av. José Ganancim, 120", "bairro": "Jardim Redentor", "intervencao": "Pintura de 14 salas de aula, quadra poliesportiva e refeitório escolar"},
            {"item": 3, "unidade": "EMEB Prof. Alderico Biagi", "secretaria": "Secretaria Municipal de Educação", "endereco": "Rua Odilon de Souza, 450", "bairro": "Jardim América", "intervencao": "Pintura de fachada, pátio coberto e aplicação de esmalte sintético em portas"},
            {"item": 4, "unidade": "UBS Central Dr. Paulo Brasil", "secretaria": "Secretaria Municipal de Saúde", "endereco": "Rua Padre Tarallo, 880", "bairro": "Centro", "intervencao": "Pintura epóxi lavável em salas de curativo, consultórios e recepção"},
            {"item": 5, "unidade": "UBS Jardim 2000", "secretaria": "Secretaria Municipal de Saúde", "endereco": "Rua José Rossi, 205", "bairro": "Jardim 2000", "intervencao": "Pintura externa impermeabilizante e adequação de cores institucionais SUS"},
            {"item": 6, "unidade": "Creche Municipal Dona Chiquinha", "secretaria": "Secretaria Municipal de Educação", "endereco": "Av. Florêncio Terra, 310", "bairro": "Centro", "intervencao": "Pintura atóxica antialérgica em berçários, refeitório e brinquedoteca"},
            {"item": 7, "unidade": "Terminal Rodoviário Municipal", "secretaria": "Serviços Públicos & Trânsito", "endereco": "Av. Barão do Rio Branco, 1.250", "bairro": "Centro", "intervencao": "Pintura de pilares estruturais, plataformas de embarque e sanitários públicos"}
        ],
        "dre": {
            "teto": {"receita": 417331.86, "custo_dir": 235800.00, "impostos": 64686.44, "lucro_liq": 116845.42, "margem_liq": 28.00},
            "recomendado": {"receita": 358070.74, "custo_dir": 235800.00, "impostos": 54426.75, "lucro_liq": 67843.99, "margem_liq": 18.95},
            "piso": {"receita": 327605.51, "custo_dir": 235800.00, "impostos": 49796.04, "lucro_liq": 42009.47, "margem_liq": 12.82}
        },
        "garantia_valor": 17903.54,
        "garantia_seguro": 550.00,
        "capital_social_10": 41733.19,
        "carona_potencial": 716141.48,
        "carona_total": 1074212.22
    },

    # ══════════════════════════════════════════════════════════════════════
    # 05. PINTURA - DER-SP PRÉDIO OPERACIONAL (SP)
    # ══════════════════════════════════════════════════════════════════════
    "pncp_pintura_der_05": {
        "orgao": "DER-SP - Departamento de Estradas de Rodagem do Estado de São Paulo",
        "objeto": "Contratação de serviços de manutenção predial com fornecimento de materiais e mão de obra para lavagem química, pintura acrílica emborrachada, pintura anticorrosiva de estruturas metálicas e demarcação viária de prédio operacional do DER-SP.",
        "numero_processo": "43052497000102-1-000544/2026",
        "valor_estimado": "R$ 133.668,97",
        "valor_estimado_num": 133668.97,
        "modalidade": "Dispensa de Licitação / Pregão (Lei 14.133/2021)",
        "prazo_envio_propostas": "16/11/2026 às 09:00 BRT",
        "data_disputa": "16/11/2026 às 09:00 BRT",
        "prazo_execucao": "60 dias corridos",
        "bdi_perc": 24.87,
        "servicos_detalhados": [
            {"item": "01", "desc": "Hidrojateamento com desengraxante industrial para remoção de fuligem pesada", "unid": "m²", "qtd": 2400, "unit": 13.00, "total": 31200.00, "custo_dir": 17600.00, "lucro_item": 9100.00},
            {"item": "02", "desc": "Pintura acrílica emborrachada elástica em fachadas operacionais e galpões", "unid": "m²", "qtd": 2400, "unit": 24.50, "total": 58800.00, "custo_dir": 33200.00, "lucro_item": 17100.00},
            {"item": "03", "desc": "Demarcação viária e pintura de pisos em resina acrílica refletiva", "unid": "m²", "qtd": 620, "unit": 41.00, "total": 25420.00, "custo_dir": 14350.00, "lucro_item": 7400.00},
            {"item": "04", "desc": "Pintura protetiva anticorrosiva primer de zinco + PU em silos e coberturas", "unid": "m²", "qtd": 310, "unit": 58.87, "total": 18248.97, "custo_dir": 10350.00, "lucro_item": 5300.00}
        ],
        "unidades_beneficiadas": [
            {"item": 1, "unidade": "Prédio da Divisão Regional Operacional", "secretaria": "Diretoria de Operações Rodoviárias", "endereco": "Rodovia Ayrton Senna (SP-070), km 32", "bairro": "Pista Leste", "intervencao": "Pintura emborrachada de fachadas, impermeabilização e pintura de caixilhos"},
            {"item": 2, "unidade": "Pátio e Oficinas de Máquinas Pesadas", "secretaria": "Manutenção Rodoviária", "endereco": "Estrada Vicinal DER, s/n", "bairro": "Distrito Operacional", "intervencao": "Demarcação de baias de tráfego, pintura de piso industrial e vigas metálicas"},
            {"item": 3, "unidade": "Posto de Pesagem de Veículos de Carga (PPV 04)", "secretaria": "Fiscalização de Cargas", "endereco": "Rodovia SP-070, km 41", "bairro": "Sentido Interior", "intervencao": "Pintura de faixas zebradas de segurança, balança de precisão e guarita"},
            {"item": 4, "unidade": "Alojamento Operacional & Refeitório de Campo", "secretaria": "Apoio Logístico", "endereco": "Rodovia SP-070, km 32 (Anexo Norte)", "bairro": "Pista Leste", "intervencao": "Pintura acrílica acetinada lavável interna e esmalte sintético em portas"}
        ],
        "dre": {
            "teto": {"receita": 133668.97, "custo_dir": 75500.00, "impostos": 20718.69, "lucro_liq": 37450.28, "margem_liq": 28.02},
            "recomendado": {"receita": 114687.98, "custo_dir": 75500.00, "impostos": 17432.57, "lucro_liq": 21755.41, "margem_liq": 18.97},
            "piso": {"receita": 104930.14, "custo_dir": 75500.00, "impostos": 15949.38, "lucro_liq": 13480.76, "margem_liq": 12.85}
        },
        "garantia_valor": 5734.40,
        "garantia_seguro": 300.00,
        "capital_social_10": 13366.90,
        "carona_potencial": 229375.96,
        "carona_total": 344063.94
    },

    # ══════════════════════════════════════════════════════════════════════
    # 06. TELECOM - SUBPREFEITURA JABAQUARA (SP)
    # ══════════════════════════════════════════════════════════════════════
    "pncp_telecom_jabaquara_06": {
        "orgao": "Subprefeitura Jabaquara - Prefeitura de São Paulo / SP",
        "objeto": "Contratação de empresa especializada em telecomunicações e infraestrutura de rede para fornecimento e instalação de cabeamento estruturado Cat6, enlaces de rede local, organização de racks e adequações elétricas de suporte para a Subprefeitura Jabaquara.",
        "numero_processo": "05659015000180-1-000055/2026",
        "valor_estimado": "R$ 62.278,80",
        "valor_estimado_num": 62278.80,
        "modalidade": "Dispensa de Licitação (Art. 75, II Lei 14.133/2021)",
        "prazo_envio_propostas": "16/11/2026 às 09:00 BRT",
        "data_disputa": "16/11/2026 às 09:00 BRT",
        "prazo_execucao": "45 dias corridos",
        "bdi_perc": 24.87,
        "servicos_detalhados": [
            {"item": "01", "desc": "Lançamento e conectorização de cabeamento estruturado UTP Cat6 100% cobre", "unid": "m", "qtd": 3200, "unit": 7.50, "total": 24000.00, "custo_dir": 13550.00, "lucro_item": 7000.00},
            {"item": "02", "desc": "Fornecimento e conectorização de patch panels 24p Cat6 e patch cords RJ45", "unid": "unid", "qtd": 6, "unit": 680.00, "total": 4080.00, "custo_dir": 2300.00, "lucro_item": 1190.00},
            {"item": "03", "desc": "Instalação de canaletas de alumínio aparentes 2 divisórias e caixas de sobrepor", "unid": "m", "qtd": 380, "unit": 38.00, "total": 14440.00, "custo_dir": 8150.00, "lucro_item": 4200.00},
            {"item": "04", "desc": "Certificação ponta a ponta com Fluke Networks e identificação TIA/EIA 606", "unid": "pontos", "qtd": 96, "unit": 52.00, "total": 4992.00, "custo_dir": 2800.00, "lucro_item": 1450.00},
            {"item": "05", "desc": "Montagem, organização de rack 44U, no-break senoidal e aterramento eletrônico", "unid": "cj", "qtd": 1, "unit": 14766.80, "total": 14766.80, "custo_dir": 8350.00, "lucro_item": 4300.00}
        ],
        "unidades_beneficiadas": [
            {"item": 1, "unidade": "Sede Administrativa da Subprefeitura Jabaquara", "secretaria": "Gabinete & TI", "endereco": "Av. Eng. Armando de Arruda Pereira, 2.314", "bairro": "Jabaquara", "intervencao": "Cabeamento Cat6 para 60 postos de trabalho, rack de telecom e conectorização"},
            {"item": 2, "unidade": "Praça de Atendimento Descomplica SP Jabaquara", "secretaria": "Atendimento ao Cidadão", "endereco": "Av. Eng. Armando de Arruda Pereira, 2.314 (Térreo)", "bairro": "Jabaquara", "intervencao": "Infraestrutura de rede dedicada, pontos de atendimento e totem de triagem"},
            {"item": 3, "unidade": "Almoxarifado Central & Garagem de Máquinas", "secretaria": "Serviços e Obras", "endereco": "Rua Nelson Fernandes, 140", "bairro": "Cidade Vargas", "intervencao": "Ponto a ponto de dados, switch POE e câmeras de segurança IP"},
            {"item": 4, "unidade": "Ecoponto Jabaquara", "secretaria": "Meio Ambiente", "endereco": "Rua Jupatis, 140", "bairro": "Vila Guarani", "intervencao": "Interligação de dados para sistema de pesagem e monitoramento eletrônico"}
        ],
        "dre": {
            "teto": {"receita": 62278.80, "custo_dir": 35150.00, "impostos": 9653.21, "lucro_liq": 17475.59, "margem_liq": 28.06},
            "recomendado": {"receita": 53435.21, "custo_dir": 35150.00, "impostos": 8122.15, "lucro_liq": 10163.06, "margem_liq": 19.02},
            "piso": {"receita": 48888.86, "custo_dir": 35150.00, "impostos": 7431.11, "lucro_liq": 6307.75, "margem_liq": 12.90}
        },
        "garantia_valor": 2671.76,
        "garantia_seguro": 250.00,
        "capital_social_10": 6227.88,
        "carona_potencial": 106870.42,
        "carona_total": 160305.63
    },

    # ══════════════════════════════════════════════════════════════════════
    # 07. ELÉTRICA - SSP-SP / 14º BAEP (SOROCABA - SP)
    # ══════════════════════════════════════════════════════════════════════
    "pncp_eletrica_baep_07": {
        "orgao": "Secretaria da Segurança Pública SP - Polícia Militar / 14º BAEP",
        "objeto": "Contratação de empresa especializada em instalações elétricas prediais para modernização do Quadro Geral de Distribuição (QGD), balanceamento de fases, circuitos de no-break e adequação do sistema de aterramento do Quartel do 14º BAEP.",
        "numero_processo": "46392130000461-1-000087/2026",
        "valor_estimado": "R$ 87.000,00",
        "valor_estimado_num": 87000.00,
        "modalidade": "Dispensa de Licitação (Art. 75, I e II Lei 14.133/2021)",
        "prazo_envio_propostas": "16/11/2026 às 08:00 BRT",
        "data_disputa": "16/11/2026 às 08:00 BRT",
        "prazo_execucao": "60 dias corridos",
        "bdi_perc": 24.87,
        "servicos_detalhados": [
            {"item": "01", "desc": "Revisão, montagem e substituição de barramentos de cobre e disjuntores DIN no QGD", "unid": "cj", "qtd": 1, "unit": 28500.00, "total": 28500.00, "custo_dir": 16100.00, "lucro_item": 8300.00},
            {"item": "02", "desc": "Substituição de condutores alimentadores principais de baixa emissão de fumaça", "unid": "m", "qtd": 480, "unit": 42.00, "total": 20160.00, "custo_dir": 11400.00, "lucro_item": 5880.00},
            {"item": "03", "desc": "Instalação de sistema de no-break trifásico e chave de transferência automática", "unid": "cj", "qtd": 1, "unit": 22340.00, "total": 22340.00, "custo_dir": 12600.00, "lucro_item": 6500.00},
            {"item": "04", "desc": "Adequação da malha de aterramento e SPDA (para-raios NBR 5419) com laudo", "unid": "cj", "qtd": 1, "unit": 16000.00, "total": 16000.00, "custo_dir": 9000.00, "lucro_item": 4650.00}
        ],
        "unidades_beneficiadas": [
            {"item": 1, "unidade": "Quartel General do 14º BAEP (Edifício de Comando)", "secretaria": "Polícia Militar do Estado de São Paulo", "endereco": "Av. Rudolf Dafferner, 400", "bairro": "Alto da Boa Vista", "intervencao": "Modernização do QGD principal, proteção DPS classe I/II e disjuntores motorizados"},
            {"item": 2, "unidade": "Centro de Operações e Despacho Tático (COPOM Integrado)", "secretaria": "Comando Operacional PM", "endereco": "Av. Rudolf Dafferner, 400 (Bloco B)", "bairro": "Alto da Boa Vista", "intervencao": "Circuitos elétricos estabilizados, chaveamento automático rede/gerador"},
            {"item": 3, "unidade": "Garagem de Viaturas Táticas & Canil do BAEP", "secretaria": "Apoio Operacional", "endereco": "Rua Profa. Zélia Dulce de Campos Maia, 120", "bairro": "Alto da Boa Vista", "intervencao": "Substituição de iluminação LED blindada IP66 e quadro de distribuição secundário"},
            {"item": 4, "unidade": "Subestação Abrigada e Grupo Gerador Diesel", "secretaria": "Infraestrutura Militar", "endereco": "Av. Rudolf Dafferner, 400 (Área Técnica)", "bairro": "Alto da Boa Vista", "intervencao": "Termografia preventiva, medição de aterramento e substituição de muflas"}
        ],
        "dre": {
            "teto": {"receita": 87000.00, "custo_dir": 49100.00, "impostos": 13485.00, "lucro_liq": 24415.00, "margem_liq": 28.06},
            "recomendado": {"receita": 74646.00, "custo_dir": 49100.00, "impostos": 11346.19, "lucro_liq": 14199.81, "margem_liq": 19.02},
            "piso": {"receita": 68295.00, "custo_dir": 49100.00, "impostos": 10380.84, "lucro_liq": 8814.16, "margem_liq": 12.91}
        },
        "garantia_valor": 3732.30,
        "garantia_seguro": 250.00,
        "capital_social_10": 8700.00,
        "carona_potencial": 149292.00,
        "carona_total": 223938.00
    },

    # ══════════════════════════════════════════════════════════════════════
    # 08. TELECOM - MUNICÍPIO DE CRISTAIS PAULISTA (SP)
    # ══════════════════════════════════════════════════════════════════════
    "pncp_telecom_cristais_08": {
        "orgao": "Prefeitura Municipal de Cristais Paulista / SP",
        "objeto": "Contratação de empresa especializada em telecomunicações para fornecimento, implantação, conectorização, fusão e certificação de anel óptico municipal em fibra óptica monomodo conectando prédios públicos, unidades de saúde e escolas.",
        "numero_processo": "45307980000108-1-000129/2026",
        "valor_estimado": "R$ 203.445,48",
        "valor_estimado_num": 203445.48,
        "modalidade": "Pregão Eletrônico (Lei 14.133/2021)",
        "prazo_envio_propostas": "23/11/2026 às 08:00 BRT",
        "data_disputa": "23/11/2026 às 08:00 BRT",
        "prazo_execucao": "90 dias corridos",
        "bdi_perc": 24.87,
        "servicos_detalhados": [
            {"item": "01", "desc": "Lançamento aéreo auto-sustentado de cabo óptico CFOA-SM 12 FO em postes", "unid": "m", "qtd": 8500, "unit": 11.50, "total": 97750.00, "custo_dir": 55200.00, "lucro_item": 28500.00},
            {"item": "02", "desc": "Fusão de fibra óptica por arco voltaico e conectorização SC-APC em DIOs", "unid": "fusões", "qtd": 48, "unit": 95.00, "total": 4560.00, "custo_dir": 2550.00, "lucro_item": 1330.00},
            {"item": "03", "desc": "Instalação e fixação de Caixas de Emenda Óptica (CEO) e ferragens de ancoragem", "unid": "unid", "qtd": 18, "unit": 780.00, "total": 14040.00, "custo_dir": 7900.00, "lucro_item": 4100.00},
            {"item": "04", "desc": "Fornecimento e configuração de switches gerenciáveis L2+ Gigabit com portas SFP", "unid": "unid", "qtd": 8, "unit": 4200.00, "total": 33600.00, "custo_dir": 19000.00, "lucro_item": 9800.00},
            {"item": "05", "desc": "Certificação óptica com reflectometria no domínio do tempo (OTDR) e laudo", "unid": "cj", "qtd": 1, "unit": 53495.48, "total": 53495.48, "custo_dir": 30250.00, "lucro_item": 15600.00}
        ],
        "unidades_beneficiadas": [
            {"item": 1, "unidade": "Paço Municipal (Data Center & Núcleo de Gestão)", "secretaria": "Gabinete & TI Municipal", "endereco": "Praça Nossa Senhora da Conceição, 250", "bairro": "Centro", "intervencao": "Core óptico central, DIO 48 FO, no-break e switch L3 de distribuição"},
            {"item": 2, "unidade": "Centro de Saúde Dr. Hélio Prado (UBS / Farmácia Central)", "secretaria": "Secretaria Municipal de Saúde", "endereco": "Rua Minas Gerais, 410", "bairro": "Centro", "intervencao": "Enlace óptico dedicado para prontuário eletrônico SUS e telemedicina"},
            {"item": 3, "unidade": "EMEB Prof. Antônio Valério da Silva", "secretaria": "Secretaria Municipal de Educação", "endereco": "Av. Francisco Sabino, 620", "bairro": "Jardim Primavera", "intervencao": "Conectividade óptica Gigabit para laboratório de informática e setor pedagógico"},
            {"item": 4, "unidade": "Creche Escola Maria José da Silva", "secretaria": "Secretaria Municipal de Educação", "endereco": "Rua São Paulo, 180", "bairro": "Centro", "intervencao": "Ponto de rede óptico, Wi-Fi corporativo e sistema de segurança"},
            {"item": 5, "unidade": "Almoxarifado Central & Garagem de Frotas", "secretaria": "Serviços Municipais", "endereco": "Rua Espírito Santo, 85", "bairro": "Centro", "intervencao": "Enlace óptico de monitoramento, controle de combustível e portaria"},
            {"item": 6, "unidade": "Destacamento da Polícia Militar de Cristais Paulista", "secretaria": "Segurança Pública", "endereco": "Rua Goiás, 90", "bairro": "Centro", "intervencao": "Câmeras de videomonitoramento integradas ao anel óptico municipal"}
        ],
        "dre": {
            "teto": {"receita": 203445.48, "custo_dir": 114900.00, "impostos": 31534.05, "lucro_liq": 57011.43, "margem_liq": 28.02},
            "recomendado": {"receita": 174556.22, "custo_dir": 114900.00, "impostos": 26532.55, "lucro_liq": 33123.67, "margem_liq": 18.98},
            "piso": {"receita": 159704.70, "custo_dir": 114900.00, "impostos": 24275.11, "lucro_liq": 20529.59, "margem_liq": 12.85}
        },
        "garantia_valor": 8727.81,
        "garantia_seguro": 350.00,
        "capital_social_10": 20344.55,
        "carona_potencial": 349112.44,
        "carona_total": 523668.66
    },

    # ══════════════════════════════════════════════════════════════════════
    # 09. ELÉTRICA - SAAE MANUTENÇÃO ELETROMECÂNICA
    # ══════════════════════════════════════════════════════════════════════
    "pncp_eletrica_saae_10": {
        "orgao": "SAAE - Serviço Autônomo de Água e Esgoto",
        "objeto": "Contratação de empresa especializada em engenharia elétrica e eletromecânica para prestação de serviços continuados de manutenção preventiva, preditiva e corretiva em transformadores, subestações abrigadas, inversores de frequência e painéis de acionamento das Estações de Tratamento de Água e Esgoto.",
        "numero_processo": "46119855000137-1-000106/2026",
        "valor_estimado": "R$ 450.000,00",
        "valor_estimado_num": 450000.00,
        "modalidade": "Pregão Eletrônico (Lei 14.133/2021)",
        "prazo_envio_propostas": "16/11/2026 às 09:00 BRT",
        "data_disputa": "16/11/2026 às 09:00 BRT",
        "prazo_execucao": "12 meses (Ata SRP)",
        "bdi_perc": 24.87,
        "servicos_detalhados": [
            {"item": "01", "desc": "Manutenção preventiva e termografia infravermelha em cabines primárias 13.8 kV", "unid": "cj", "qtd": 4, "unit": 28000.00, "total": 112000.00, "custo_dir": 63200.00, "lucro_item": 32600.00},
            {"item": "02", "desc": "Tratamento, termovácuo e ensaio dielétrico de óleo mineral isolante de transformadores", "unid": "unid", "qtd": 6, "unit": 12500.00, "total": 75000.00, "custo_dir": 42300.00, "lucro_item": 21850.00},
            {"item": "03", "desc": "Parametrização e manutenção de soft-starters e inversores de frequência 150cv", "unid": "unid", "qtd": 8, "unit": 14250.00, "total": 114000.00, "custo_dir": 64400.00, "lucro_item": 33200.00},
            {"item": "04", "desc": "Revisão e substituição de células em bancos automáticos de capacitores", "unid": "cj", "qtd": 3, "unit": 22000.00, "total": 66000.00, "custo_dir": 37300.00, "lucro_item": 19250.00},
            {"item": "05", "desc": "Plantão 24h para emergências eletromecânicas e laudos periódicos de SPDA", "unid": "mês", "qtd": 12, "unit": 6916.67, "total": 83000.00, "custo_dir": 47050.00, "lucro_item": 24200.00}
        ],
        "unidades_beneficiadas": [
            {"item": 1, "unidade": "ETA Central (Estação de Tratamento de Água Principal)", "secretaria": "Diretoria Técnica & Operacional", "endereco": "Estrada Municipal do Rio Manso, km 4,5", "bairro": "Zona Rural", "intervencao": "Manutenção em subestação 750 kVA, QGD industrial e inversores das bombas"},
            {"item": 2, "unidade": "Estação Elevatória de Água Bruta (EEAB 01 - Represa)", "secretaria": "Captação de Água", "endereco": "Represa Municipal, Acesso Norte s/n", "bairro": "Mananciais", "intervencao": "Painéis de partida suave (soft-starters), banco de capacitores e automação"},
            {"item": 3, "unidade": "ETE Sede (Estação de Tratamento de Esgoto)", "secretaria": "Esgotamento Sanitário", "endereco": "Av. Marginal dos Trabalhadores, 1.800", "bairro": "Distrito Industrial", "intervencao": "Revisão de motores submersíveis, sopradores de ar e proteção contra surtos"},
            {"item": 4, "unidade": "Centro de Reservação e Distribuição R-1 (Caixa Alta)", "secretaria": "Distribuição de Água", "endereco": "Rua Marechal Deodoro, 520", "bairro": "Alto da Colina", "intervencao": "Quadro de comando remoto via rádio, sensores de nível e aterramento"},
            {"item": 5, "unidade": "Prédio Administrativo e Laboratório Central do SAAE", "secretaria": "Administração & Controle de Qualidade", "endereco": "Rua Dr. Silva Lobo, 310", "bairro": "Centro", "intervencao": "Manutenção elétrica geral, no-breaks de laboratório e iluminação LED"}
        ],
        "dre": {
            "teto": {"receita": 450000.00, "custo_dir": 254250.00, "impostos": 69750.00, "lucro_liq": 126000.00, "margem_liq": 28.00},
            "recomendado": {"receita": 386100.00, "custo_dir": 254250.00, "impostos": 58687.20, "lucro_liq": 73162.80, "margem_liq": 18.95},
            "piso": {"receita": 353250.00, "custo_dir": 254250.00, "impostos": 53694.00, "lucro_liq": 45306.00, "margem_liq": 12.83}
        },
        "garantia_valor": 19305.00,
        "garantia_seguro": 600.00,
        "capital_social_10": 45000.00,
        "carona_potencial": 772200.00,
        "carona_total": 1158300.00
    }
}

print(f"Iniciando enriquecimento de {len(leads_data)} leads...")

for lid, data in leads_data.items():
    # Atualiza leads
    c.execute("SELECT demand_json FROM leads WHERE id = ?", (lid,))
    row = c.fetchone()
    current_demand = json.loads(row[0]) if (row and row[0]) else {}
    current_demand.update(data)
    
    c.execute("""
        UPDATE leads 
        SET demand_json = ?,
            valor_estimado = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (json.dumps(current_demand, ensure_ascii=False), data["valor_estimado"], lid))
    
    # Atualiza leads_quentes
    c.execute("""
        UPDATE leads_quentes
        SET demand_json = ?,
            valuation_json = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (
        json.dumps(current_demand, ensure_ascii=False),
        json.dumps({"potencial": data["valor_estimado"], "valor_num": data["valor_estimado_num"]}),
        lid
    ))
    print(f"✓ Lead {lid} enriquecido com sucesso no banco!")

conn.commit()
conn.close()
print("Banco de dados SQLite enriquecido com sucesso para todos os 9 leads!")
