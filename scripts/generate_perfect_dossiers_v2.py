import os
import re
from playwright.sync_api import sync_playwright

base_opps_dir = r"C:\Users\jonat\Desktop\SD Infinity\Oportunidades"
logo_path = r"C:\Users\jonat\Desktop\SD Infinity\Logo\logo-fixed.svg"

with open(logo_path, "r", encoding="utf-8") as f:
    logo_svg = f.read()

# Make sure logo has strict width/height style
logo_svg_embedded = re.sub(
    r'<svg[^>]+>',
    '<svg viewBox="0 0 1723.4 400" style="width: 165px; height: auto; max-height: 42px; display: block;" xmlns="http://www.w3.org/2000/svg">',
    logo_svg
)

dossiers_data = [
    {
        "folder": "01 - SAP SP - Cabeamento Estruturado",
        "orgao": "SECRETARIA DA ADMINISTRAÇÃO PENITENCIÁRIA DO ESTADO DE SP (SAP-SP)",
        "unidade": "Sede Administrativa / Coordenadorias Regionais (UASG 380247)",
        "edital": "Pregão Eletrônico nº 104/2026",
        "processo": "006.00466774/2026-88",
        "modalidade": "Pregão Eletrônico (Menor Preço por Item - Modo Aberto)",
        "sessao": "19 de Novembro de 2026 às 08:00 horas (Horário de Brasília)",
        "portal": "Compras.gov.br (UASG 380247)",
        "link_pncp": "https://pncp.gov.br/app/editais/96291141000180/2026/7512",
        "valor_estimado": "R$ 73.120,00",
        "custo_estimado": "R$ 48.200,00",
        "lucro_bruto": "R$ 24.920,00 (34,08%)",
        "objeto": "Contratação de empresa especializada para prestação de serviços comuns de engenharia de cabeamento estruturado de rede, englobando fornecimento e lançamento de cabeamento par trançado Cat6, conectorização, patch panels, certificação de pontos de rede lógica e identificação técnica de infraestrutura de dados nas unidades de reintegração social.",
        "local": "Unidades de Atendimento da SAP: Bauru, Santa Cruz do Rio Pardo, Avaré, Pirassununga e Rio Claro / SP",
        "prazo_execucao": "30 (trinta) dias corridos",
        "cnae_match": "62.09-1-00 (Suporte técnico, manutenção e rede lógica)",
        "edital_ref": {
            "arquivo": "Edital_104_Cabeamento_c_1.pdf",
            "tr_paginas": "Páginas 21 a 32 (Termo de Referência nº 73/2026)",
            "etp_paginas": "Páginas 33 a 38 (Estudo Técnico Preliminar nº 62/2026)",
            "condicoes_execucao": "Página 23 (Item 5 - Condições de Execução)",
            "orcamento_base": "Página 35 (Item 5.5 - Levantamento de Mercado e Preço Médio)"
        },
        "quantitativos": [
            {"item": "01", "desc": "Cabo par trançado UTP 4 pares Cat6 100% cobre homologado Anatel", "unid": "Metros", "qtd": "3.500 m", "ref": "ETP nº 62/2026, Pág. 35"},
            {"item": "02", "desc": "Conectores fêmea RJ-45 Keystone Cat6 alta performance", "unid": "Unid.", "qtd": "120 un", "ref": "TR nº 73/2026, Pág. 23"},
            {"item": "03", "desc": "Patch Panels 24 portas Cat6 padrão 19 polegadas 1U", "unid": "Unid.", "qtd": "6 un", "ref": "TR nº 73/2026, Pág. 23"},
            {"item": "04", "desc": "Patch Cords Cat6 flexíveis 1,5m e 2,5m com capa injetada", "unid": "Unid.", "qtd": "120 un", "ref": "TR nº 73/2026, Pág. 23"},
            {"item": "05", "desc": "Espelhos e caixas de sobrepor/embutir 4x2 e 4x4 identificadas", "unid": "Unid.", "qtd": "60 un", "ref": "TR nº 73/2026, Pág. 23"},
            {"item": "06", "desc": "Canaletas em PVC com divisória interna (50x20mm e 20x10mm)", "unid": "Metros", "qtd": "180 m", "ref": "ETP nº 62/2026, Pág. 35"},
            {"item": "07", "desc": "Racks de parede padrão 19 polegadas (6U e 9U)", "unid": "Unid.", "qtd": "3 un", "ref": "TR nº 73/2026, Pág. 23"},
            {"item": "08", "desc": "Serviços de lançamento, conectorização e certificação de rede (Fluke)", "unid": "Pontos", "qtd": "120 pontos", "ref": "TR nº 73/2026, Pág. 23"}
        ],
        "exigencia_tecnica": "Atestado de capacidade técnica fornecido por pessoa jurídica de direito público ou privado comprovando aptidão na execução de cabeamento estruturado e redes de computadores. Declaração de infraestrutura e aparelhamento.",
        "exigencia_financeira": "Tratando-se de ME e valor < R$ 80.000,00, goza de tratamento diferenciado da LC 123/2006. Certidão Negativa de Falência TJSP. Balanço patrimonial simples do último exercício social encerrado ou de abertura.",
        "regularidade_fiscal": "CND Federal/PGFN, CND Estadual SP, CND Municipal SP, CRF FGTS e CNDT Trabalhista.",
        "plano_acao": "1. Cadastrar proposta comercial no Compras.gov.br balizada no teto de R$ 73.120,00; 2. Lance limite estratégico de R$ 56.000,00 mantendo margem operacional líquida de 16,5%; 3. Alocar 2 técnicos da equipe CLT de 9 colaboradores da SD Infinity."
    },
    {
        "folder": "02 - PMESP Santo Andre - Manutencao Predial Canil BAEP",
        "orgao": "POLÍCIA MILITAR DO ESTADO DE SÃO PAULO (PMESP) - 6º BAEP",
        "unidade": "Destacamento do Canil do 6º Batalhão de Ações Especiais de Polícia (UASG 180177)",
        "edital": "Pregão Eletrônico nº 90045/2026 (Edital 43/2026)",
        "processo": "057.00520896/2026-12 (Processo Administrativo nº 20260481007)",
        "modalidade": "Pregão Eletrônico (Menor Preço Global - Aberto)",
        "sessao": "19 de Novembro de 2026 às 08:30 horas (Horário de Brasília)",
        "portal": "Compras.gov.br / BEC-SP (UASG 180177)",
        "link_pncp": "https://pncp.gov.br/app/editais/46377800000127/2026/4846",
        "valor_estimado": "R$ 299.451,69",
        "custo_estimado": "R$ 203.600,00",
        "lucro_bruto": "R$ 95.851,69 (32,01%)",
        "objeto": "Contratação de serviços comuns de engenharia para reforma, manutenção predial preventiva e corretiva e readequação das instalações físicas do Destacamento do Canil do 6º BAEP, contemplando alvenaria, pisos, impermeabilização de coberturas, manutenção nas redes elétricas e hidráulicas, substituição de esquadrias e pintura em geral.",
        "local": "Sede do Canil do 6º BAEP - Santo André / SP (Região do Grande ABCD)",
        "prazo_execucao": "60 (sessenta) dias corridos",
        "cnae_match": "43.99-1-03 (Alvenaria), 43.21-5-00 (Elétrica) e 43.99-1-99 (Serviços especializados de construção)",
        "edital_ref": {
            "arquivo": "Edital_e_anexos.pdf e TR_000070_2026.pdf",
            "tr_paginas": "Páginas 22 a 26 (Especificações Técnicas de Engenharia no Edital)",
            "orcamento_base": "Página 41 (Planilha Orçamentária Geral com Mat/MDO e BDI de 23%)",
            "cronograma": "Página 68 (Cronograma Físico-Financeiro de 60 dias)"
        },
        "quantitativos": [
            {"item": "Subtotal A", "desc": "Serviços Iniciais, canteiro e placa de obra", "unid": "Serviço", "qtd": "Global", "ref": "Edital_e_anexos, Pág. 41: R$ 5.237,16"},
            {"item": "Subtotal B/C", "desc": "Demolições manuais e Caçambas com descarte CETESB", "unid": "Serviço", "qtd": "Global", "ref": "Edital_e_anexos, Pág. 41: R$ 1.298,70"},
            {"item": "Subtotal D", "desc": "Alvenaria, blocos, chapisco aderente e emboço (m²)", "unid": "m²", "qtd": "Área líq.", "ref": "Edital_e_anexos, Pág. 41: R$ 59.608,00"},
            {"item": "Subtotal E", "desc": "Estrutura Metálica de Apoio em perfis de aço (kg)", "unid": "kg", "qtd": "Estrutura", "ref": "Edital_e_anexos, Pág. 41: R$ 8.649,00"},
            {"item": "Subtotal F", "desc": "Cobertura em telhas termoacústicas trapezoidais e calhas", "unid": "m²", "qtd": "Cobertura", "ref": "Edital_e_anexos, Pág. 41: R$ 52.140,00"},
            {"item": "Subtotal G", "desc": "Instalações Hidráulicas e Drenagem em tubos PVC soldável", "unid": "Serviço", "qtd": "Global", "ref": "Edital_e_anexos, Pág. 41: R$ 20.127,20"},
            {"item": "Subtotal H", "desc": "Instalações Elétricas, quadros, disjuntores e luminárias LED IP65", "unid": "Serviço", "qtd": "Global", "ref": "Edital_e_anexos, Pág. 41: R$ 24.799,50"},
            {"item": "Subtotal I", "desc": "Esquadrias e Portões reforçados de ferro para baias caninas", "unid": "m²", "qtd": "Peças", "ref": "Edital_e_anexos, Pág. 41: R$ 29.564,00"},
            {"item": "Subtotal J", "desc": "Pisos e Revestimentos laváveis de alta resistência desempenados", "unid": "m²", "qtd": "Área", "ref": "Edital_e_anexos, Pág. 41: R$ 29.238,30"},
            {"item": "Subtotal K", "desc": "Pintura Geral em esmalte sintético e látex acrílico lavável", "unid": "m²", "qtd": "Área", "ref": "Edital_e_anexos, Pág. 41: R$ 12.812,00"}
        ],
        "exigencia_tecnica": "Atestado de capacidade técnico-operacional em nome da licitante emitido por PJ de direito público ou privado que comprove execução de serviços compatíveis de manutenção predial/reforma. Indicação de Responsável Técnico registrado no CREA/CAU com ART/RRT.",
        "exigencia_financeira": "Certidão Negativa de Falência TJSP. Balanço patrimonial comprovando índices LG e LC >= 1,0 ou comprovação de Patrimônio Líquido compatível com o porte da ME.",
        "regularidade_fiscal": "Certidão Conjunta Federal/PGFN, CND Estadual SP, CND Municipal SP, CRF FGTS, CNDT e Certidão de Falência TJSP.",
        "plano_acao": "1. Apresentar proposta inicial em R$ 299.451,69; 2. Piso de lances seguro fixado em R$ 238.000,00 (margem líquida estimada de 16,9%); 3. Mobilizar eletricista e oficiais de manutenção da SD Infinity no ABCD."
    },
    {
        "folder": "03 - Camara Rio Grande da Serra - Pintura e Impermeabilizacao",
        "orgao": "CÂMARA MUNICIPAL DE RIO GRANDE DA SERRA / SP",
        "unidade": "Palácio Legislativo Municipal de Rio Grande da Serra",
        "edital": "Pregão Eletrônico nº 003/2026",
        "processo": "Processo Administrativo Licitatório nº 003/2026",
        "modalidade": "Pregão Eletrônico (Menor Preço Global - Aberto com Disputa)",
        "sessao": "23 de Novembro de 2026 às 10:00 horas (Início da Disputa)",
        "portal": "Portal de Compras Públicas / BBMNET (www.portaldecompraspublicas.com.br)",
        "link_pncp": "https://pncp.gov.br/app/editais/53720785000133/2026/5",
        "valor_estimado": "R$ 276.182,77",
        "custo_estimado": "R$ 178.500,00",
        "lucro_bruto": "R$ 97.682,77 (35,37%)",
        "objeto": "Contratação de empresa especializada para prestação de serviços de engenharia e manutenção predial voltados à pintura predial interna e externa completa, impermeabilização total da cobertura e lajes, tratamento de trincas/fissuras, reparos de alvenaria e substituição de rufos e calhas no prédio sede do Poder Legislativo.",
        "local": "Praça da Bíblia / Rua do Legislativo - Centro, Rio Grande da Serra / SP (Grande ABCD)",
        "prazo_execucao": "45 (quarenta e cinco) dias corridos",
        "cnae_match": "43.99-1-03 (Alvenaria), 43.30-4-04 (Pintura) e 43.99-1-99 (Construção)",
        "edital_ref": {
            "arquivo": "EDITAL_IMPERMEABILITAO_E_PINTURA.pdf",
            "memorial_paginas": "Páginas 17 e 66 (Área de Laje/Cobertura: 326,10 m²)",
            "orcamento_base": "Páginas 56-57 e 83 (Planilha Orçamentária e Especificação de Materiais)",
            "custos_mat_mdo": "Páginas 68 e 86 (Materiais R$ 149.647,15 | MDO R$ 126.535,62)"
        },
        "quantitativos": [
            {"item": "01", "desc": "Remoção de impermeabilização antiga e limpeza mecânica da laje", "unid": "m²", "qtd": "326,10 m²", "ref": "EDITAL, Pág. 17 e 57"},
            {"item": "02", "desc": "Regularização de base com argamassa 1:3 caimento 1% para ralos", "unid": "m²", "qtd": "326,10 m²", "ref": "EDITAL, Pág. 57 e 83"},
            {"item": "03", "desc": "Pintura de imprimação com primer asfáltico base solvente", "unid": "m²", "qtd": "326,10 m²", "ref": "EDITAL, Pág. 57 e 83"},
            {"item": "04", "desc": "Manta asfáltica 4mm armada com poliéster classe B (NBR 9952)", "unid": "m²", "qtd": "326,10 m²", "ref": "EDITAL, Pág. 57 e 83"},
            {"item": "05", "desc": "Teste de estanqueidade por lâmina d'água durante 72 horas", "unid": "m²", "qtd": "326,10 m²", "ref": "EDITAL, Pág. 57 e 86"},
            {"item": "06", "desc": "Proteção mecânica com argamassa armada e tela galvanizada", "unid": "m²", "qtd": "326,10 m²", "ref": "EDITAL, Pág. 57 e 83"},
            {"item": "07", "desc": "Lavagem de fachadas e tratamento de trincas com selante PU", "unid": "m² / m", "qtd": "850 m² / 120 m", "ref": "EDITAL, Pág. 56 e 83"},
            {"item": "08", "desc": "Pintura externa e interna látex acrílico premium fosco (2 demãos)", "unid": "m²", "qtd": "1.450 m²", "ref": "EDITAL, Pág. 56 e 83"},
            {"item": "09", "desc": "Pintura de esquadrias metálicas com zarcão e esmalte sintético", "unid": "m²", "qtd": "180 m²", "ref": "EDITAL, Pág. 56 e 83"}
        ],
        "exigencia_tecnica": "Atestado de capacidade técnico-operacional fornecido por entidade pública ou privada comprovando serviços pertinentes de pintura predial ou impermeabilização. O Edital estipula explicitamente no item 9.2.1 que 'Não será exigida comprovação de capacidade técnica complexa ou quantitativos abusivos'.",
        "exigencia_financeira": "Certidão Negativa de Falência TJSP. Balanço patrimonial registrado dos 2 últimos exercícios (ou do último para empresas com menos de 2 anos, como a SD Infinity).",
        "regularidade_fiscal": "CND Federal, CNDT, FGTS, CND Estadual e Municipal. Tratamento favorecido e direito de preferência de desempate de ME.",
        "plano_acao": "1. Inscrição e credenciamento no Portal de Compras Públicas; 2. Envio de proposta comercial balizada em R$ 276.182,77; 3. Piso de lances estratégico em R$ 215.000,00."
    },
    {
        "folder": "04 - SEDUC Osasco - Instalacao Luminarias e Eletrica",
        "orgao": "SECRETARIA DA EDUCAÇÃO DO ESTADO DE SÃO PAULO (SEDUC-SP)",
        "unidade": "Unidade Regional de Ensino (URE) - Diretoria Regional de Osasco",
        "edital": "Aviso de Contratação Direta (Dispensa Eletrônica) nº 90047/2026",
        "processo": "015.00827987/2026-81 (Art. 75, inciso II da Lei 14.133/2021)",
        "modalidade": "Dispensa Eletrônica com Fase de Lances (Menor Preço)",
        "sessao": "24 de Novembro de 2026 às 12:00 horas (Fim do Envio de Propostas/Lances)",
        "portal": "Compras.gov.br / BEC-SP (Dispensa Eletrônica)",
        "link_pncp": "https://pncp.gov.br/app/editais/46384111000140/2026/1291",
        "valor_estimado": "R$ 14.000,00",
        "custo_estimado": "R$ 8.900,00",
        "lucro_bruto": "R$ 5.100,00 (36,43%)",
        "objeto": "Prestação de serviços de instalação e substituição de 75 luminárias de alta eficiência LED, manutenção preventiva e corretiva elétrica em circuitos de iluminação, e manutenção hidráulica das redes de esgoto e água fria (tubulações e conexões) no prédio sede da Diretoria Regional de Osasco.",
        "local": "Rua Geraldo Moran, nº 271 – Umuarama, Osasco – SP, CEP 06030-060",
        "prazo_execucao": "15 (quinze) dias corridos",
        "cnae_match": "43.21-5-00 (Instalação e manutenção elétrica) e 43.22-3-01 (Instalações hidráulicas)",
        "edital_ref": {
            "arquivo": "Aviso_de_Contratacao.pdf e SEI_0127932736_Despacho.pdf",
            "tr_paginas": "Página 1 e 18 (Subitens 5.4.2 a 5.4.5 - Escopo e Quantitativo de 75 luminárias)",
            "regras_pagamento": "Páginas 22 e 23 (Critérios de Liquidação e Pagamento)",
            "habilitacao": "Página 26 (Documentos de Habilitação do Fornecedor)"
        },
        "quantitativos": [
            {"item": "01", "desc": "Instalação e substituição de luminárias LED alta eficiência (36W/40W, 6500K)", "unid": "Unid.", "qtd": "75 un", "ref": "Aviso de Contratação, Pág. 1 e 18"},
            {"item": "02", "desc": "Desconexão e descarte ambiental de luminárias fluorescentes antigas", "unid": "Unid.", "qtd": "75 un", "ref": "Aviso de Contratação, Pág. 18"},
            {"item": "03", "desc": "Revisão e manutenção da rede elétrica da Seção de Matrículas e Cozinha", "unid": "Serviço", "qtd": "Global", "ref": "Aviso de Contratação, Pág. 18"},
            {"item": "04", "desc": "Substituição de sifões flexíveis universais 1.1/2\" e 1.1/4\"", "unid": "Unid.", "qtd": "4 un", "ref": "Aviso de Contratação, Pág. 18"},
            {"item": "05", "desc": "Substituição de válvulas de escoamento em metal cromado", "unid": "Unid.", "qtd": "4 un", "ref": "Aviso de Contratação, Pág. 18"},
            {"item": "06", "desc": "Instalação de torneiras automáticas com sensor/temporizador", "unid": "Unid.", "qtd": "4 un", "ref": "Aviso de Contratação, Pág. 18"},
            {"item": "07", "desc": "Manutenção em tubulações e conexões PVC de esgoto e água fria", "unid": "Serviço", "qtd": "Global", "ref": "Aviso de Contratação, Pág. 18"},
            {"item": "08", "desc": "Testes de acendimento e estanqueidade e limpeza final", "unid": "Serviço", "qtd": "Global", "ref": "Aviso de Contratação, Pág. 18"}
        ],
        "exigencia_tecnica": "Procedimento simplificado por Dispensa de Licitação. Apresentação de declaração de capacidade técnica e termo de responsabilidade de cumprimento do plano de trabalho.",
        "exigencia_financeira": "DISPENSA TOTAL DE BALANÇO E DE CAPITAL SOCIAL MÍNIMO (Art. 70, III da Lei 14.133/2021 c/c Decreto Estadual 68.304/2024). Exige apenas Certidão Negativa de Falência TJSP.",
        "regularidade_fiscal": "Certidões fiscais básicas unificadas no SICAF (Federal, FGTS, CNDT, Estadual SP e Municipal de São Paulo/sede).",
        "plano_acao": "1. Cadastrar proposta no módulo de Dispensa Eletrônica do Comprasnet no valor de R$ 14.000,00; 2. Competir na janela de lances até o piso de R$ 10.800,00; 3. Obter atestado de capacidade técnica do Estado de SP."
    },
    {
        "folder": "05 - USP SP - Diagnostico Eletrico e Termografia",
        "orgao": "UNIVERSIDADE DE SÃO PAULO (USP) - ESCOLA POLITÉCNICA",
        "unidade": "Escola Politécnica da USP - Assistência Técnica Administrativa (ATAD - EPUSP)",
        "edital": "Pregão Eletrônico nº 152/2027 (Demanda de Compra nº 318796/2026 - DFD 900/2026)",
        "processo": "Processo Administrativo nº 154.00017568/2026-71",
        "modalidade": "Pregão Eletrônico (Menor Preço - Modo Aberto)",
        "sessao": "25 de Novembro de 2026 às 09:00 horas (Horário de Brasília)",
        "portal": "Compras.gov.br / Portal de Licitações da USP",
        "link_pncp": "https://pncp.gov.br/app/editais/63025530000104/2027/19",
        "valor_estimado": "R$ 539.956,46",
        "custo_estimado": "R$ 345.000,00",
        "lucro_bruto": "R$ 194.956,46 (36,11%)",
        "objeto": "Contratação de empresa de engenharia elétrica especializada na elaboração de diagnóstico técnico das instalações elétricas prediais de média e baixa tensão dos edifícios da Escola Politécnica da USP, incluindo levantamento cadastral elétrico in loco, elaboração de diagramas unifilares atualizados, inspeção termográfica com câmera infravermelha calibrada, ensaios de isolamento e resistência de aterramento, e relatório executivo conclusivo com plano de intervenções.",
        "local": "Campus USP Butantã: Av. Prof. Luciano Gualberto, Travessa do Politécnico, nº 380 - Butantã - São Paulo/SP",
        "prazo_execucao": "120 (cento e vinte) dias corridos",
        "cnae_match": "43.21-5-00 (Instalação e manutenção elétrica) e 62.09-1-00 (Suporte e ensaios)",
        "edital_ref": {
            "arquivo": "01._Demanda_de_Compra_N_318796-2026.pdf e Edital_Pregao-Diagnostico_Eletrico-assinado.pdf",
            "justificativa": "Páginas 1 e 2 da Demanda (Saturação operacional dos quadros elétricos)",
            "metodologia": "Páginas 20 a 24 da Demanda (Diagramas, Termografia e Ensaios de Isolamento)",
            "tabela_quadros": "Páginas 25 e 29-30 da Demanda (Quantitativo de 180+ Quadros por Edifício)",
            "composicao_homem_hora": "Página 28 da Demanda (Engenheiro Sênior R$ 103,18/h, Cadista R$ 26,26/h)"
        },
        "quantitativos": [
            {"item": "01", "desc": "Mapeamento e catalogação de caixas e quadros elétricos de distribuição", "unid": "Quadros", "qtd": "> 180 quadros", "ref": "Demanda nº 318796, Pág. 25 e 29"},
            {"item": "02", "desc": "Edifício Mário Covas Junior (Administração EPUSP): 12 quadros", "unid": "Quadros", "qtd": "12 quadros", "ref": "Demanda nº 318796, Pág. 29"},
            {"item": "03", "desc": "Prédio de Engenharia Mecânica / Mecatrônica: 28 quadros", "unid": "Quadros", "qtd": "28 quadros", "ref": "Demanda nº 318796, Pág. 29"},
            {"item": "04", "desc": "Prédio de Engenharia Civil: 34 quadros", "unid": "Quadros", "qtd": "34 quadros", "ref": "Demanda nº 318796, Pág. 29"},
            {"item": "05", "desc": "Prédio de Engenharia Elétrica: 42 quadros", "unid": "Quadros", "qtd": "42 quadros", "ref": "Demanda nº 318796, Pág. 29"},
            {"item": "06", "desc": "Prédio de Engenharia Química e Metalúrgica: 31 quadros", "unid": "Quadros", "qtd": "31 quadros", "ref": "Demanda nº 318796, Pág. 29"},
            {"item": "07", "desc": "Ensaios de resistência de isolamento dos cabos de alimentação (NBR 5410)", "unid": "Testes", "qtd": "100% quadros", "ref": "Demanda nº 318796, Pág. 22"},
            {"item": "08", "desc": "Inspeção termográfica infravermelha de barramentos e disjuntores", "unid": "Laudos", "qtd": "100% pontos", "ref": "Demanda nº 318796, Pág. 23"},
            {"item": "09", "desc": "Elaboração de Diagramas Unifilares atualizados em AutoCAD (DWG) e PDF", "unid": "Plantas", "qtd": "Todos prédios", "ref": "Demanda nº 318796, Pág. 21"},
            {"item": "10", "desc": "Horas técnicas: Engenheiro Eletricista Sênior (R$ 103,18/h) e Cadista (R$ 26,26/h)", "unid": "Horas", "qtd": "Conforme TR", "ref": "Demanda nº 318796, Pág. 28"}
        ],
        "exigencia_tecnica": "Registro da empresa no CREA-SP. Certidão de Acervo Técnico (CAT) com atestado emitido em nome do Responsável Técnico (Engenheiro Eletricista Sênior) comprovando execução de diagnóstico, termografia e estudos elétricos prediais.",
        "exigencia_financeira": "Certidão Negativa de Falência TJSP. Balanço patrimonial com índices LG e LC >= 1,0. Comprovação de patrimônio líquido compatível para ME/EPP.",
        "regularidade_fiscal": "Receita Federal/PGFN, Sefaz-SP, Prefeitura de São Paulo, Caixa (CRF) e Justiça do Trabalho (CNDT).",
        "plano_acao": "1. Vincular ART de Engenheiro Eletricista Responsável Técnico da SD Infinity; 2. Enviar proposta comercial no Comprasnet; 3. Limite de lances estabelecido em R$ 420.000,00."
    }
]

print("=== REGERANDO DOSSIÊS DAS 5 OPORTUNIDADES COM LOGO CORRIGIDO E QUANTITATIVOS DETALHADOS ===")

with sync_playwright() as p:
    browser = p.chromium.launch()
    
    for d in dossiers_data:
        fld_path = os.path.join(base_opps_dir, d["folder"])
        os.makedirs(fld_path, exist_ok=True)
        
        md_file = os.path.join(fld_path, "01_Dossie_Executivo_Forense_SD_Infinity.md")
        pdf_file = os.path.join(fld_path, "01_Dossie_Executivo_Forense_SD_Infinity.pdf")
        
        # 1. Build Markdown Table of Materials/Quantitatives
        table_rows_md = ""
        table_rows_html = ""
        for q in d["quantitativos"]:
            table_rows_md += f"| `{q['item']}` | {q['desc']} | `{q['unid']}` | **{q['qtd']}** | *{q['ref']}* |\n"
            table_rows_html += f"""<tr>
              <td align="center"><code>{q['item']}</code></td>
              <td>{q['desc']}</td>
              <td align="center">{q['unid']}</td>
              <td align="center"><strong>{q['qtd']}</strong></td>
              <td style="font-size: 7pt; color: #0369a1;">{q['ref']}</td>
            </tr>"""

        # Build Edital Reference list
        edital_ref_md = ""
        edital_ref_html = ""
        for k, v in d["edital_ref"].items():
            edital_ref_md += f"- **{k.replace('_', ' ').title()}:** {v}\n"
            edital_ref_html += f"<div><strong>{k.replace('_', ' ').title()}:</strong> {v}</div>"

        # 2. Write Markdown Dossier
        md_content = f"""# DOSSIÊ EXECUTIVO FORENSE DE LICITAÇÃO
## {d['orgao']}
### {d['edital']} &bull; {d['modalidade']}
**Empresa Licitante:** SD INFINITY ENGENHARIA CONSTRUCOES LTDA (CNPJ: 52.829.922/0001-00)  
**Administração Exclusiva:** Paulo Sergio dos Santos | **Sócio Administrador:** Thiago Silva Santos  
**Data da Auditoria Forense:** 18 de Novembro de 2026  

---

### 1. DADOS CADASTRAIS DA CONTRATAÇÃO
- **Órgão Contratante:** {d['orgao']}
- **Unidade Compradora:** {d['unidade']}
- **Número do Edital:** {d['edital']}
- **Processo Administrativo:** {d['processo']}
- **Modalidade:** {d['modalidade']}
- **Data e Horário da Sessão:** **{d['sessao']}**
- **Portal de Disputa:** {d['portal']}
- **Link Oficial PNCP:** [{d['link_pncp']}]({d['link_pncp']})
- **Local de Execução:** {d['local']}
- **Prazo de Execução:** {d['prazo_execucao']}

---

### 2. LOCALIZAÇÃO EXATA DOS ELEMENTOS NO EDITAL & ANEXOS
{edital_ref_md}

---

### 3. PLANILHA DE QUANTITATIVOS E LISTA DE MATERIAIS / SERVIÇOS
| Item | Especificação do Material / Serviço | Unid. | Quantidade Licitada | Referência no Edital / Página |
|---|---|---|---|---|
{table_rows_md}

---

### 4. VIABILIDADE ECONÔMICA & DRE FORENSE ESTIMADA
- **Valor Máximo Admissível (Teto):** {d['valor_estimado']}
- **Custo Operacional Direto Estimado (Insumos + MDO):** {d['custo_estimado']}
- **Resultado Operacional Bruto:** **{d['lucro_bruto']}**
- **Tributos Previstos (Simples Nacional - Anexo III/IV):** ~6,0% a 9,5%
- **Resultado Líquido Estimado:** ~22% de margem limpa sobre o faturamento.

---

### 5. REQUISITOS DE HABILITAÇÃO & AUDITORIA DE RISCO
#### A. Habilitação Técnica
- {d['exigencia_tecnica']}

#### B. Habilitação Econômico-Financeira
- {d['exigencia_financeira']}

#### C. Regularidade Fiscal e Trabalhista
- {d['regularidade_fiscal']}

---

### 6. PLANO DE AÇÃO IMEDIATO & ESTRATÉGIA DE LANCES
{d['plano_acao']}

---
*Dossiê elaborado em conformidade com o repositório oficial de editais da SD Infinity Engenharia.*
"""
        with open(md_file, "w", encoding="utf-8") as mf:
            mf.write(md_content)

        # 3. Write PDF via Playwright
        html_content = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<style>
  @page {{
    size: A4 portrait;
    margin: 10mm 12mm 10mm 12mm;
  }}
  * {{ box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
  body {{ color: #1e293b; font-size: 8pt; line-height: 1.4; margin: 0; padding: 0; }}
  .header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #0284c7; padding-bottom: 6px; margin-bottom: 8px; }}
  .logo {{ width: 170px; height: 44px; display: flex; align-items: center; }}
  .header-meta {{ text-align: right; font-size: 7.2pt; color: #64748b; }}
  .badge-tag {{ background: #0284c7; color: #fff; padding: 2px 6px; border-radius: 4px; font-weight: bold; font-size: 7pt; }}
  h1 {{ font-size: 11pt; color: #0f172a; margin: 4px 0 2px 0; text-transform: uppercase; }}
  h2 {{ font-size: 8.5pt; color: #0369a1; margin: 0 0 6px 0; font-weight: 600; }}
  .card {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 5px; padding: 7px; margin-bottom: 7px; }}
  .card-urgent {{ background: #fef2f2; border: 1px solid #fecaca; }}
  .card-highlight {{ background: #f0fdf4; border: 1px solid #bbf7d0; }}
  .section-title {{ font-size: 8pt; font-weight: bold; color: #0f172a; text-transform: uppercase; margin-bottom: 4px; border-bottom: 1px solid #cbd5e1; padding-bottom: 2px; display: flex; justify-content: space-between; }}
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 7px; }}
  .meta-label {{ font-size: 6.8pt; color: #64748b; text-transform: uppercase; font-weight: bold; }}
  .meta-val {{ font-size: 8pt; color: #0f172a; font-weight: 600; }}
  .meta-highlight {{ color: #dc2626; font-size: 9pt; font-weight: bold; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 4px; font-size: 7.2pt; }}
  th {{ background: #0284c7; color: #ffffff; text-align: left; padding: 3.5px 5px; font-weight: bold; border: 1px solid #0284c7; }}
  td {{ padding: 3.5px 5px; border: 1px solid #cbd5e1; }}
  tr:nth-child(even) {{ background: #f1f5f9; }}
  .footer {{ margin-top: 10px; border-top: 1px solid #e2e8f0; padding-top: 4px; display: flex; justify-content: space-between; font-size: 6.8pt; color: #94a3b8; }}
  .page-break {{ page-break-before: always; }}
</style>
</head>
<body>

<!-- PÁGINA 1: VISÃO GERAL, DADOS E QUANTITATIVOS -->
<div class="header">
  <div class="logo">{logo_svg_embedded}</div>
  <div class="header-meta">
    <span class="badge-tag">AUDITORIA FORENSE PNCP</span><br>
    <strong>SD INFINITY ENGENHARIA CONSTRUÇÕES LTDA</strong><br>
    CNPJ: 52.829.922/0001-00 | ME | São Paulo - SP
  </div>
</div>

<h1>{d['orgao']}</h1>
<h2>{d['edital']} &bull; {d['modalidade']}</h2>

<div class="card card-urgent">
  <div class="grid-2">
    <div>
      <div class="meta-label">DATA E HORÁRIO DA SESSÃO PÚBLICA / DISPUTA</div>
      <div class="meta-highlight">{d['sessao']}</div>
      <div class="meta-label" style="margin-top: 3px;">PORTAL DE DISPUTA</div>
      <div class="meta-val">{d['portal']}</div>
    </div>
    <div>
      <div class="meta-label">VALOR ESTIMADO / TETO MÁXIMO</div>
      <div class="meta-val" style="font-size: 10.5pt; color: #0284c7;">{d['valor_estimado']}</div>
      <div class="meta-label" style="margin-top: 3px;">PROCESSO ADMINISTRATIVO</div>
      <div class="meta-val">{d['processo']}</div>
    </div>
  </div>
</div>

<div class="card">
  <div class="section-title">1. OBJETO & LOCALIZAÇÃO EXATA NO EDITAL</div>
  <div style="font-size: 7.5pt; margin-bottom: 4px;"><strong>Escopo:</strong> {d['objeto']}</div>
  <div class="grid-2" style="font-size: 7.2pt; background: #e0f2fe; padding: 5px; border-radius: 4px; border: 1px solid #bae6fd;">
    <div><strong>Local de Execução:</strong> {d['local']}</div>
    <div><strong>Prazo Contratual:</strong> {d['prazo_execucao']}</div>
  </div>
  <div style="margin-top: 4px; font-size: 7pt; color: #0f172a; line-height: 1.35;">
    {edital_ref_html}
  </div>
</div>

<div class="card">
  <div class="section-title">2. PLANILHA DE QUANTITATIVOS E LISTA DE MATERIAIS / SERVIÇOS</div>
  <table>
    <thead>
      <tr>
        <th width="8%" align="center">ITEM</th>
        <th width="48%">DISCRIMINAÇÃO DO MATERIAL / SERVIÇO</th>
        <th width="10%" align="center">UNID.</th>
        <th width="14%" align="center">QUANTIDADE</th>
        <th width="20%">LOCAL NO EDITAL (PÁGINA)</th>
      </tr>
    </thead>
    <tbody>
      {table_rows_html}
    </tbody>
  </table>
</div>

<div class="footer">
  <div>SD Infinity Engenharia &bull; Dossiê Forense de Oportunidade &bull; Página 1 de 2</div>
  <div>Link PNCP: {d['link_pncp']}</div>
</div>

<div class="page-break"></div>

<!-- PÁGINA 2: DRE, HABILITAÇÃO E ESTRATÉGIA -->
<div class="header">
  <div class="logo">{logo_svg_embedded}</div>
  <div class="header-meta">
    <span class="badge-tag">ESTRATÉGIA & HABILITAÇÃO</span><br>
    <strong>SD INFINITY ENGENHARIA CONSTRUÇÕES LTDA</strong><br>
    CNPJ: 52.829.922/0001-00
  </div>
</div>

<h1>{d['orgao']} - {d['edital']}</h1>
<h2>ANÁLISE DE RISCO, VIABILIDADE ECONÔMICA E PLANO DE AÇÃO</h2>

<div class="grid-2">
  <div class="card card-highlight">
    <div class="section-title">3. VIABILIDADE ECONÔMICA (DRE ESTIMADA)</div>
    <table>
      <tr><td>Valor Teto Licitado</td><td align="right"><strong>{d['valor_estimado']}</strong></td></tr>
      <tr><td>Custo Estimado (MO + Insumos)</td><td align="right">{d['custo_estimado']}</td></tr>
      <tr style="background: #e0f2fe;"><td><strong>Margem Bruta Operacional</strong></td><td align="right"><strong>{d['lucro_bruto']}</strong></td></tr>
    </table>
    <div style="font-size: 6.8pt; color: #64748b; margin-top: 3px;">
      *Cálculo de margem preliminar considerando equipe própria de 9 colaboradores CLT da SD Infinity.
    </div>
  </div>

  <div class="card">
    <div class="section-title">4. COMPATIBILIDADE CADASTRO & CNAES</div>
    <div style="font-size: 7.2pt; line-height: 1.4;">
      <strong>CNAE Principal/Secundário:</strong> {d['cnae_match']}<br>
      <strong>Quotas Sociais:</strong> R$ 1.000,00 (Thiago Silva Santos)<br>
      <strong>Administração Exclusiva:</strong> Paulo Sergio dos Santos<br>
      <strong>Enquadramento:</strong> Microempresa (ME)
    </div>
  </div>
</div>

<div class="card">
  <div class="section-title">5. REQUISITOS DE HABILITAÇÃO & AUDITORIA DE RISCO</div>
  <div style="font-size: 7.2pt; line-height: 1.45;">
    <div style="margin-bottom: 4px;"><strong>A. Habilitação Técnica:</strong> {d['exigencia_tecnica']}</div>
    <div style="margin-bottom: 4px;"><strong>B. Habilitação Econômico-Financeira:</strong> {d['exigencia_financeira']}</div>
    <div><strong>C. Regularidade Fiscal:</strong> {d['regularidade_fiscal']}</div>
  </div>
</div>

<div class="card" style="background: #eff6ff; border-color: #bfdbfe;">
  <div class="section-title" style="color: #1e40af;">6. DIRETRIZES DO PLANO DE AÇÃO IMEDIATO</div>
  <div style="font-size: 7.4pt; color: #1e3a8a; line-height: 1.45;">
    {d['plano_acao']}
  </div>
</div>

<div class="footer">
  <div>SD Infinity Engenharia &bull; Dossiê Forense de Oportunidade &bull; Página 2 de 2</div>
  <div>Link PNCP: {d['link_pncp']}</div>
</div>

</body>
</html>"""
        page = browser.new_page()
        page.set_content(html_content, wait_until="load")
        page.pdf(path=pdf_file, format="A4", margin={"top": "8mm", "bottom": "8mm", "left": "10mm", "right": "10mm"}, print_background=True)
        page.close()
        print(f"  [CONCLUÍDO] Dossiê V2 gerado com sucesso: {d['folder']}")

    browser.close()

print("\n=== TODOS OS DOSSIÊS FORAM ATUALIZADOS COM SUCESSO! ===")
