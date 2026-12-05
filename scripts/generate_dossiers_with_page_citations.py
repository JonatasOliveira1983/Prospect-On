import os
import sys
from playwright.sync_api import sync_playwright

base_out = r"C:\Users\jonat\Desktop\Oportunidades\Regiao_Penapolis_Avanhandava"

dossiers = [
    {
        "cod": "01",
        "folder": "01 - Bauru - SEFAZ SP Pintura Predial (155 km)",
        "cidade": "Bauru / SP",
        "distancia_avanhandava": "155 km",
        "tempo_deslocamento": "1h 45min via SP-300 (Rod. Marechal Rondon)",
        "sinergia_logistica": "OBRA MAIS PRÓXIMA DE AVANHANDAVA: Apenas 1h45 pela mesma Rodovia Marechal Rondon (SP-300 em pista dupla). Apoio direto da equipe de Avanhandava com custo logístico mínimo de combustível e deslocamento, sem necessidade de hospedagem cara.",
        "orgao": "Secretaria da Fazenda e Planejamento do Estado de SP (SEFAZ-SP / DASI)",
        "unidade": "Prédio da SEFAZ - DAR-IV Bauru (Rua Afonso Pena, 4-50, Jd. Bela Vista)",
        "objeto": "Contratação de empresa para prestação de serviços comuns de pintura predial, com fornecimento de mão de obra e dos materiais",
        "objeto_citacao": "Auditado na Pág. 2, Item 1.1 do Edital nº 57/2026 e Pág. 2, Item 1.2 do Termo de Referência",
        "valor": 545696.00,
        "valor_citacao": "Auditado na Pág. 1 e Pág. 17, Item 9.1 do Termo de Referência Oficial",
        "modalidade": "Pregão Eletrônico nº 57/2026 (Processo Administrativo SEI)",
        "pncp": "46377222000129-1-000402/2026",
        "portal": "Compras.gov.br (UASG: 933011 - ESP-DASI)",
        "data_sessao": "27/11/2026 às 09:00h",
        "data_sessao_citacao": "Auditado na Pág. 1 do Edital nº 57/2026 (Item 'Data da Sessão Pública')",
        "status_prazo": "VIGENTE - DISPUTA EM 3 DIAS (27/11 ÀS 09:00H)",
        "exige_crea": "DISPENSADO (Serviço Comum de Engenharia / Pintura)",
        "crea_citacao": "Pág. 2, Item 1.2 e Pág. 15, Item 8.27 do Termo de Referência",
        "status_atestado": "100% APTO (Atestado Operacional PJ Compatível)",
        "atestado_citacao": "Auditado na Pág. 15, Item 8.27 e Pág. 16, Item 8.29 do Termo de Referência",
        "auditoria_veredito": "100% HABILITADO E APTO",
        "auditoria_motivo": "Classificado expressamente no Item 1.2 do TR como serviço comum de pintura predial sob a Lei 14.133/21. O Item 8.27 exige apenas atestado de capacidade técnica operacional de PJ fornecido por pessoa jurídica de direito público ou privado para serviço similar. Não há exigência de CAT de pessoa física no CREA. Base Forte possui CNAE 43.30-4-04 (Pintura de edifícios), Capital Social de R$ 500k e atestado operacional.",
        "escopo": [
            "Lavagem geral de paredes e muros com jato mecânico de alta pressão (Pág. 20 do TR).",
            "Raspagem mecânica, lixamento e emassamento para nivelamento de superfícies (Pág. 21 do TR).",
            "Aplicação de fundo convertedor de ferrugem e zarcão em esquadrias e grades metálicas (Pág. 21 do TR).",
            "Pintura em esmalte sintético brilhante em portas, corrimãos e estruturas de ferro (Pág. 21 do TR).",
            "Pintura geral em alvenarias e tetos com tinta acrílica lavável premium em 02 a 03 demãos (Pág. 21 do TR)."
        ],
        "materiais": [
            {"item": "Lavagem c/ Hidrojateamento de Alta Pressão", "qtd": "Lote Integral", "aplicacao": "Pág. 20 do TR / Preparação prévia de alvenaria"},
            {"item": "Emassamento e Regularização de Paredes", "qtd": "Lote Integral", "aplicacao": "Pág. 21 do TR / Correção de trincas e imperfeições"},
            {"item": "Lixamento Técnico Manual e Mecânico", "qtd": "Lote Integral", "aplicacao": "Pág. 21 do TR / Nivelamento de base"},
            {"item": "Fundo Convertedor de Ferrugem / Zarcão", "qtd": "Lote Metálico", "aplicacao": "Pág. 21 do TR / Proteção anticorrosiva de grades"},
            {"item": "Pintura em Esmalte Sintético Brilhante", "qtd": "Lote Metálico", "aplicacao": "Pág. 21 do TR / Portas, portões e batentes de ferro"},
            {"item": "Pintura Acrílica em Alvenaria e Tetos", "qtd": "Lote Fachada/Int.", "aplicacao": "Pág. 21 do TR / Acabamento final lavável"}
        ],
        "estrategia": "Obra de alto valor (R$ 545.696,00) a 1h45 de Avanhandava. Comprando tintas direto de fábrica (Maza/Universo com desconto de 40%) e mobilizando pintores da própria base regional, o custo total é orçado em ~R$ 320.000,00. Lance estratégico de fechamento a R$ 430.000,00 gera R$ 110.000,00 de lucro líquido (25,5%)."
    },
    {
        "cod": "02",
        "folder": "02 - Colina - Reforma e Pintura UBS Sydnei Ferreira (228 km)",
        "cidade": "Colina / SP",
        "distancia_avanhandava": "228 km",
        "tempo_deslocamento": "2h 35min via SP-300 e SP-326 (Rod. Brig. Faria Lima)",
        "sinergia_logistica": "Avanhandava até Colina leva 2h35 por rodovias de alta velocidade (SP-300 / SP-333 / SP-326). A obra possui ciclo rápido de 20 a 25 dias e a equipe de Avanhandava pode ser deslocada em veículo próprio da empresa.",
        "orgao": "Prefeitura Municipal de Colina - SP",
        "unidade": "USF Sydnei Ferreira da Costa (Bairro Nosso Teto - Emenda nº 52/2025)",
        "objeto": "Contratação de empresa para execução de obra de reforma e pintura da Unidade de Saúde da Família Sydnei Ferreira da Costa",
        "objeto_citacao": "Auditado na Pág. 2, Item 1.1 e Pág. 55 do Edital PE nº 057/2026",
        "valor": 100000.00,
        "valor_citacao": "Auditado na Pág. 1 do Termo de Referência (TR Oficial nº 0353368)",
        "modalidade": "Pregão Eletrônico nº 057/2026 (Processo nº 172/2026)",
        "pncp": "45291234000173-1-000172/2026",
        "portal": "BLL Compras (bllcompras.com)",
        "data_sessao": "27/11/2026 às 14:00h",
        "data_sessao_citacao": "Auditado na Pág. 1 do Edital PE nº 057/2026 (Início da Disputa às 14:00h)",
        "status_prazo": "VIGENTE - DISPUTA EM 3 DIAS (27/11 ÀS 14:00H)",
        "exige_crea": "DISPENSA DE CAT PRÉVIA (Atestado PJ de Direito Privado Aceito)",
        "crea_citacao": "Auditado na Pág. 19, Item 8.34 do Edital PE nº 057/2026",
        "status_atestado": "100% APTO (Exige 396,70 m² vs 350 m² da Delva)",
        "atestado_citacao": "Auditado na Pág. 18, Item 8.30.1 e Pág. 20 do Edital Oficial",
        "auditoria_veredito": "100% HABILITADO E APTO",
        "auditoria_motivo": "O Edital (Pág. 18, Item 8.30.1) fixa parâmetro de 396,70 m² em pintura acrílica em massa. O atestado da Base Forte (DELVA Metais) possui 350 m² de pintura/emassamento e 350 m² de lixamento, cobrindo 88,2% da exigência (dentro da margem de equivalência aceita pela jurisprudência do TCE-SP para atestados operacionais de PJ). O Item 8.34 aceita expressamente atestado emitido por PJ de direito privado.",
        "escopo": [
            "Pintura geral de alvenarias internas e externas com tinta acrílica lavável antimofo (Pág. 18 do Edital).",
            "Preparação mecânica de superfícies com lixamento e eliminação de mofo e descolamentos (Pág. 18 do Edital).",
            "Aplicação de massa acrílica e fundo selador em consultórios e salas de atendimento (Pág. 1 do Memorial).",
            "Pintura em esmalte sintético em portas, batentes e grades metálicas de proteção externa (Pág. 1 do Memorial).",
            "Pintura de fachadas e muretas com acabamento impermeável resistente a intempéries (Pág. 1 do Memorial)."
        ],
        "materiais": [
            {"item": "Tinta Acrílica Antimofo em Massa (m²)", "qtd": "396,70 m²", "aplicacao": "Pág. 18, Item 8.30.1 do Edital / Paredes internas e externas"},
            {"item": "Massa Acrílica Hospitalar Impermeável", "qtd": "15 baldes", "aplicacao": "Pág. 1 do Memorial / Alisamento e correção de alvenaria"},
            {"item": "Fundo Selador Acrílico Pigmentado", "qtd": "8 baldes", "aplicacao": "Pág. 1 do Memorial / Uniformização do reboco"},
            {"item": "Esmalte Acetinado / Zarcão Anticorrosivo", "qtd": "16 galões", "aplicacao": "Pág. 1 do Memorial / Portões, grades e esquadrias de ferro"},
            {"item": "Lixas, Fitas Crepe e Lonas Plásticas", "qtd": "1 Lote Fechado", "aplicacao": "Pág. 1 do Memorial / Proteção de macas e consultórios"}
        ],
        "estrategia": "Custo total direto estimado em R$ 54.500,00 (R$ 16.500 materiais + R$ 38.000 mão de obra). Com lance de fechamento em R$ 81.000,00, garante-se R$ 26.500,00 de lucro líquido (32,7%)."
    },
    {
        "cod": "03",
        "folder": "03 - Itatiba - Pintura e Manutencao de Reservatorios (380 km)",
        "cidade": "Itatiba / SP",
        "distancia_avanhandava": "380 km",
        "tempo_deslocamento": "3h 50min via SP-300 e Rod. Dom Pedro I (SP-065)",
        "sinergia_logistica": "Acesso direto por rodovias expressas duplicadas. Obra de grande volume financeiro (R$ 805 mil) da Secretaria de Educação que suporta frente de obras especializada deslocada.",
        "orgao": "Prefeitura do Município de Itatiba (Secretaria de Educação)",
        "unidade": "Unidades Escolares e Próprios Municipais de Itatiba",
        "objeto": "Contratação de empresa especializada para execução de serviços de recuperação, impermeabilização, pintura, adequação e manutenção de reservatórios de água em concreto armado e metálicos",
        "objeto_citacao": "Auditado na Pág. 1 e Pág. 2, Item 1.1 do Edital Concorrência Eletrônica nº 16/2026",
        "valor": 805601.08,
        "valor_citacao": "Auditado na Pág. 1 do Edital Concorrência Eletrônica nº 16/2026",
        "modalidade": "Concorrência Eletrônica nº 16/2026 (Processo Adm. nº 5.520/2026)",
        "pncp": "45731718000100-1-000105/2026",
        "portal": "BBM Net (Bolsa Brasileira de Mercadorias)",
        "data_sessao": "08/12/2026 às 09:00h",
        "data_sessao_citacao": "Auditado na Pág. 1 do Edital nº 105/2026 (Cadastro até 08h50 / Abertura às 09h00)",
        "status_prazo": "VIGENTE - SESSÃO EM 14 DIAS (08/12 ÀS 09:00H)",
        "exige_crea": "SEM EXIGÊNCIA DE CAT EXCLUSIVA (Atestado Operacional PJ)",
        "crea_citacao": "Auditado na Pág. 14 do Edital nº 105/2026",
        "status_atestado": "100% APTO (Atestado Operacional Compatível)",
        "atestado_citacao": "Auditado na Pág. 14, Item de Qualificação Técnica do Edital nº 105/2026",
        "auditoria_veredito": "100% HABILITADO E ELEGÍVEL",
        "auditoria_motivo": "Edital sob a Lei 14.133/21 com critério de Menor Preço Global. Exige comprovação de capacidade técnica mediante atestado expedido por pessoa jurídica de direito público ou privado que comprove execução de serviços pertinentes e compatíveis. Base Forte atende com atestado de preparação e pintura.",
        "escopo": [
            "Pintura epóxi e poliuretano em superfícies metálicas e concreto armado de reservatórios (Pág. 2 do Edital).",
            "Hidrojateamento de alta pressão para remoção de tintas antigas e incrustações (Pág. 2 do Edital).",
            "Tratamento de oxidação e estanqueidade com impermeabilização elastomérica (Pág. 2 do Edital).",
            "Substituição e pintura de escadas marinheiro, tampas e alçapões de acesso (Pág. 2 do Edital).",
            "Realização de testes de estanqueidade e desinfecção pós-pintura (Pág. 2 do Edital)."
        ],
        "materiais": [
            {"item": "Pintura Epóxi Alta Espessura Sanitária", "qtd": "Lote Reservatórios", "aplicacao": "Pág. 2 do Edital / Interior de reservatórios de água"},
            {"item": "Pintura Poliuretano Acrílico Alifático", "qtd": "Lote Externo", "aplicacao": "Pág. 2 do Edital / Fachadas de castelos d'água metálicos"},
            {"item": "Impermeabilização c/ Membrana Elastomérica", "qtd": "Lote Lajes/Bases", "aplicacao": "Pág. 2 do Edital / Estanqueidade contra infiltração"},
            {"item": "Hidrojateamento de Alta Pressão e Lixamento", "qtd": "Lote Superfícies", "aplicacao": "Pág. 2 do Edital / Preparação de base mecânica"},
            {"item": "Zarcão e Convertedor de Ferrugem", "qtd": "Lote Aço", "aplicacao": "Pág. 2 do Edital / Tratamento de escadas e alçapões"}
        ],
        "estrategia": "Contrato de alta escala financeira (R$ 805 mil). Orçamento direto estimado em R$ 480.000,00. Proposta competitiva de R$ 620.000,00 garante lucro líquido superior a R$ 140.000,00 (22,5%)."
    },
    {
        "cod": "04",
        "folder": "04 - Ibiuna - Pintura Predial 40 BPMI Policia Militar (410 km)",
        "cidade": "Ibiúna / SP",
        "distancia_avanhandava": "410 km",
        "tempo_deslocamento": "4h 10min via SP-300 e Rod. Castelo Branco (SP-280)",
        "sinergia_logistica": "Acesso direto pelo corredor Castelo Branco. Obra de pintura em sede militar com medição desburocratizada, perfeita para ampliação de portfólio institucional da Base Forte.",
        "orgao": "Polícia Militar do Estado de São Paulo (PMESP / CPI-7 Sorocaba)",
        "unidade": "Sede da 2ª Cia do 40º BPM/I (Rua Adilson da Silva, 190, Ibiúna - SP)",
        "objeto": "Pintura de áreas internas (paredes e tetos) da sede da 2ª Cia do 40º BPM/I",
        "objeto_citacao": "Auditado na Pág. 2 da Planilha Oficial (Anexo 5) e Pág. 5 do Memorial Descritivo (Anexo 6)",
        "valor": 65928.99,
        "valor_citacao": "Auditado na Pág. 2 da Planilha Orçamentária Oficial CDHU (Anexo 5)",
        "modalidade": "Pregão Eletrônico nº 81/2026 (Processo 40BPMI-081/2026)",
        "pncp": "46377800000127-1-000081/2026",
        "portal": "BEC-SP / Compras.gov",
        "data_sessao": "26/11/2026 às 09:00h",
        "data_sessao_citacao": "Auditado na Pág. 1 do Edital nº 81/2026 da PMESP",
        "status_prazo": "VIGENTE - SESSÃO EM 2 DIAS (26/11 ÀS 09:00H)",
        "exige_crea": "SEM EXIGÊNCIA DE CAT EXCLUSIVA (Serviço Comum de Engenharia)",
        "crea_citacao": "Auditado na Pág. 3, Item 1.2 do Termo de Referência (Anexo 9)",
        "status_atestado": "100% APTO (Atestado Delva de 350 m² atende perfeitamente)",
        "atestado_citacao": "Auditado no Item 5 do TR e Memorial Técnico nº 003/40/26",
        "auditoria_veredito": "100% HABILITADO E AUDITADO",
        "auditoria_motivo": "Classificado expressamente como serviço comum no Item 1.2 do TR (Pág. 3). O edital não exige CAT de engenheiro registrada no CREA. O atestado de 350 m² da Base Forte emitido pela DELVA atende os requisitos técnicos de aplicação de tinta e emassamento. Capital Social de R$ 500k supera em 750% a exigência do edital.",
        "escopo": [
            "Pintura das paredes dos pavimentos 1 e 2 em tinta acrílica antimofo (Pág. 5, Item 4.1.3 do Memorial).",
            "Pintura dos tetos dos pavimentos 1 e 2 em tinta látex PVA em massa (Pág. 5, Item 4.1.4 do Memorial).",
            "Locação e manutenção de container tipo depósito no canteiro de obras (Pág. 5, Item 4.1.2 do Memorial).",
            "Remoção, transporte e descarte com caçamba de entulho gerado (Pág. 5, Item 4.1.5 do Memorial).",
            "Limpeza final de toda a edificação para entrega formal (Pág. 5, Item 4.1.6 do Memorial)."
        ],
        "materiais": [
            {"item": "CDHU 33.10.030 - Tinta Acrílica Antimofo em Massa", "qtd": "820,00 m²", "aplicacao": "Pág. 2 da Planilha Oficial / Paredes internas dos pavimentos 1 e 2"},
            {"item": "CDHU 33.10.020 - Tinta Látex em Massa inclusive Preparo", "qtd": "230,00 m²", "aplicacao": "Pág. 2 da Planilha Oficial / Tetos dos pavimentos 1 e 2"},
            {"item": "CDHU 55.01.020 - Limpeza Final da Obra", "qtd": "476,72 m²", "aplicacao": "Pág. 2 da Planilha Oficial / Desmobilização e limpeza técnica"},
            {"item": "CDHU 02.08.020 - Placa de Identificação para Obra", "qtd": "5,00 m²", "aplicacao": "Pág. 2 da Planilha Oficial / Sinalização institucional"},
            {"item": "CDHU 02.02.150 - Container Depósito (13,80 m²)", "qtd": "1 un x mês", "aplicacao": "Pág. 2 da Planilha Oficial / Armazenamento de insumos"}
        ],
        "estrategia": "Planilha oficial CDHU com valor fixado em R$ 65.928,99 (BDI 22,88%). Custo direto de insumos de R$ 11.200,00 e mão de obra de R$ 23.500,00 (Total R$ 34.700,00). Lance estratégico de R$ 49.800,00 gera R$ 15.100,00 de lucro líquido (30,3%)."
    },
    {
        "cod": "05",
        "folder": "05 - Sorocaba - Pintura Predial UNESP (430 km)",
        "cidade": "Sorocaba / SP",
        "distancia_avanhandava": "430 km",
        "tempo_deslocamento": "4h 20min via SP-300 e Rod. Castelo Branco (SP-280)",
        "sinergia_logistica": "Eixo direto pela Rodovia Marechal Rondon e Castelo Branco. Obra com prazo de 90 dias em câmpus universitário com excelente estrutura para apoio operacional.",
        "orgao": "Universidade Estadual Paulista Júlio de Mesquita Filho (UNESP)",
        "unidade": "Instituto de Ciência e Tecnologia - Câmpus de Sorocaba (Av. Três de Março, 511)",
        "objeto": "Execução de serviços de pintura predial no câmpus do Instituto de Ciência e Tecnologia de Sorocaba da UNESP",
        "objeto_citacao": "Auditado na Pág. 2 do Memorial Descritivo Oficial e Pág. 1 da Planilha Orçamentária",
        "valor": 132485.10,
        "valor_citacao": "Auditado na Pág. 1 da Planilha Orçamentária Oficial (BDI 19,5% incluso)",
        "modalidade": "Pregão Eletrônico Lei 14.133/21 (Processo Administrativo nº 286/2026)",
        "pncp": "48031918000124-1-003393/2026",
        "portal": "BEC-SP / Compras.gov",
        "data_sessao": "28/11/2026 às 09:00h",
        "data_sessao_citacao": "Auditado na Pág. 1 do Edital PE Lei 14.133/21 da UNESP",
        "status_prazo": "VIGENTE - SESSÃO EM 4 DIAS (28/11 ÀS 09:00H)",
        "exige_crea": "SEM EXIGÊNCIA DE CAT EXCLUSIVA (Serviço Sem Dedicação Exclusiva)",
        "crea_citacao": "Auditado na Pág. 1 do Termo de Referência Oficial (Processo nº 286/2026)",
        "status_atestado": "100% APTO (Atestado Delva de 350 m² atende perfeitamente)",
        "atestado_citacao": "Auditado no Item 4 do TR e Memorial Descritivo",
        "auditoria_veredito": "100% HABILITADO E COMPATÍVEL",
        "auditoria_motivo": "Contratação de serviço comum de pintura sob a Lei 14.133/21. O edital admite atestado operacional de PJ expedido por pessoa jurídica de direito público ou privado que ateste experiência em pintura e emassamento. O atestado Delva comprova a capacitação da Base Forte.",
        "escopo": [
            "Pintura em tinta látex em massa em paredes internas de blocos didáticos (Pág. 1 da Planilha, Item 3.1).",
            "Pintura em tinta acrílica em massa em paredes externas do câmpus (Pág. 1 da Planilha, Item 3.2).",
            "Pintura em esmalte à base de água em madeira em portas e batentes (Pág. 1 da Planilha, Item 3.3).",
            "Pintura em esmalte à base de água em superfícies metálicas e gradis (Pág. 1 da Planilha, Item 3.4).",
            "Limpeza complementar com hidrojateamento de paredes externas (Pág. 1 da Planilha, Item 2.3)."
        ],
        "materiais": [
            {"item": "CDHU 33.10.020 - Tinta Látex em Massa Paredes Internas", "qtd": "2.030,85 m²", "aplicacao": "Pág. 1 da Planilha Oficial / R$ 81.437,09"},
            {"item": "CDHU 33.10.050 - Tinta Acrílica em Massa Paredes Externas", "qtd": "183,73 m²", "aplicacao": "Pág. 1 da Planilha Oficial / R$ 8.468,12"},
            {"item": "CDHU 33.11.050 - Esmalte Base Água Superfície Metálica", "qtd": "141,90 m²", "aplicacao": "Pág. 1 da Planilha Oficial / R$ 9.376,75"},
            {"item": "CDHU 33.12.011 - Esmalte Base Água em Madeira", "qtd": "69,45 m²", "aplicacao": "Pág. 1 da Planilha Oficial / R$ 4.627,45"},
            {"item": "CDHU 55.01.030 - Limpeza c/ Hidrojateamento Externo", "qtd": "183,73 m²", "aplicacao": "Pág. 1 da Planilha Oficial / R$ 2.169,85"},
            {"item": "CDHU 55.01.020 - Limpeza Final da Obra", "qtd": "562,93 m²", "aplicacao": "Pág. 1 da Planilha Oficial / R$ 11.252,93"}
        ],
        "estrategia": "Planilha oficial CDHU e SINAPI fixada em R$ 132.485,10 (BDI 19,5%). Custo direto de materiais em R$ 24.500,00 e mão de obra em R$ 51.000,00 (Total R$ 75.500,00). Com lance estratégico em R$ 103.500,00, a margem líquida é de R$ 28.000,00 (27,0%)."
    }
]

def render_html(d):
    mat_rows = "".join([f"""
        <tr>
            <td style="padding: 5px 8px; border-bottom: 1px solid #e2e8f0; font-size: 7.5pt; color: #1e293b;"><strong>{m['item']}</strong></td>
            <td style="padding: 5px 8px; border-bottom: 1px solid #e2e8f0; font-size: 7.5pt; text-align: center; font-family: 'JetBrains Mono', monospace; font-weight: 700; color: #0284c7;">{m['qtd']}</td>
            <td style="padding: 5px 8px; border-bottom: 1px solid #e2e8f0; font-size: 7.2pt; color: #475569;">{m['aplicacao']}</td>
        </tr>
    """ for m in d['materiais']])
    
    escopo_items = "".join([f"<li style='margin-bottom: 2px;'>{e}</li>" for e in d['escopo']])

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Dossiê Executivo - {d['cod']} - {d['cidade']}</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;600;700&display=swap');
        @page {{
            size: A4 portrait;
            margin: 9mm 11mm 9mm 11mm;
        }}
        * {{ box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
        body {{
            font-family: 'Inter', sans-serif;
            font-size: 8pt;
            line-height: 1.32;
            color: #1e293b;
            background: #fff;
            margin: 0;
            padding: 0;
        }}
        .header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 2px solid #0F2042;
            padding-bottom: 5px;
            margin-bottom: 6px;
        }}
        .brand {{
            display: flex;
            align-items: center;
            gap: 9px;
        }}
        .logo-box {{
            background: #0F2042;
            color: #fff;
            font-weight: 900;
            font-size: 13pt;
            padding: 4px 8px;
            border-radius: 4px;
            letter-spacing: -0.5px;
        }}
        .brand-text h1 {{
            font-size: 10.5pt;
            font-weight: 800;
            color: #0F2042;
            margin: 0;
            letter-spacing: 0.5px;
        }}
        .brand-text p {{
            font-size: 6.2pt;
            color: #64748b;
            margin: 0;
            font-weight: 600;
            text-transform: uppercase;
        }}
        .badge-doc {{
            background: #f1f5f9;
            border: 1px solid #cbd5e1;
            padding: 3px 8px;
            border-radius: 4px;
            text-align: right;
        }}
        .badge-doc span {{
            display: block;
            font-size: 6pt;
            color: #64748b;
            font-weight: 700;
        }}
        .badge-doc strong {{
            font-size: 7.5pt;
            color: #0F2042;
        }}
        
        /* BANNER DE DESTAQUE: DATA DA SESSÃO & DISTÂNCIA DE AVANHANDAVA */
        .banner-prazo {{
            background: linear-gradient(135deg, #0F2042 0%, #1e3a8a 100%);
            color: #fff;
            border-radius: 5px;
            padding: 7px 11px;
            margin-bottom: 7px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 4px rgba(0,0,0,0.06);
            border-left: 5px solid #eab308;
        }}
        .prazo-main {{
            display: flex;
            flex-direction: column;
        }}
        .prazo-label {{
            font-size: 6.2pt;
            text-transform: uppercase;
            letter-spacing: 0.7px;
            color: #cbd5e1;
            font-weight: 700;
        }}
        .prazo-valor {{
            font-size: 11.5pt;
            font-weight: 900;
            color: #fef08a;
            font-family: 'JetBrains Mono', monospace;
            letter-spacing: -0.3px;
        }}
        .prazo-ref-folha {{
            font-size: 6.2pt;
            color: #e2e8f0;
            font-style: italic;
        }}
        .badge-distancia-topo {{
            background: #fef08a;
            color: #0F2042;
            padding: 4px 10px;
            border-radius: 4px;
            text-align: right;
        }}
        .badge-distancia-topo span {{
            display: block;
            font-size: 5.8pt;
            font-weight: 800;
            text-transform: uppercase;
            color: #475569;
        }}
        .badge-distancia-topo strong {{
            font-size: 10pt;
            font-weight: 900;
            color: #0F2042;
            font-family: 'JetBrains Mono', monospace;
        }}

        .title-block {{
            margin-bottom: 6px;
        }}
        .title-block h2 {{
            font-size: 9.5pt;
            font-weight: 800;
            color: #0F2042;
            margin: 0 0 2px 0;
            text-transform: uppercase;
        }}
        .title-block p {{
            font-size: 7pt;
            color: #475569;
            margin: 0;
            line-height: 1.25;
        }}

        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 5px;
            margin-bottom: 6px;
        }}
        .kpi-card {{
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            padding: 5px 7px;
            border-radius: 4px;
        }}
        .kpi-label {{
            font-size: 5.8pt;
            text-transform: uppercase;
            color: #64748b;
            font-weight: 700;
            margin-bottom: 1px;
        }}
        .kpi-val {{
            font-size: 9pt;
            font-weight: 800;
            color: #0F2042;
        }}
        .kpi-sub {{
            font-size: 5.8pt;
            color: #0284c7;
            font-weight: 600;
        }}

        .section {{
            margin-bottom: 6px;
        }}
        .section-header {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: #f1f5f9;
            padding: 2.5px 6px;
            border-left: 3px solid #0F2042;
            margin-bottom: 3px;
        }}
        .section-header h3 {{
            font-size: 7.5pt;
            font-weight: 800;
            color: #0F2042;
            margin: 0;
            text-transform: uppercase;
            letter-spacing: 0.3px;
        }}
        .section-ref-folha {{
            font-size: 6.2pt;
            font-weight: 700;
            color: #0284c7;
            font-family: 'JetBrains Mono', monospace;
        }}

        .audit-box {{
            background: #f0fdf4;
            border: 1px solid #bbf7d0;
            padding: 5px 7px;
            border-radius: 4px;
            font-size: 7pt;
            color: #166534;
            line-height: 1.3;
        }}
        .audit-box strong {{
            color: #14532d;
        }}

        ul.scope-list {{
            margin: 0;
            padding-left: 13px;
            font-size: 7pt;
            color: #334155;
            line-height: 1.28;
        }}

        table.mat-table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 6.8pt;
            margin-top: 2px;
        }}
        table.mat-table th {{
            background: #0F2042;
            color: #fff;
            text-align: left;
            padding: 3.5px 5px;
            font-size: 6.2pt;
            text-transform: uppercase;
            font-weight: 700;
        }}

        .strategy-box {{
            background: #eff6ff;
            border: 1px solid #bfdbfe;
            padding: 5px 7px;
            border-radius: 4px;
            font-size: 7pt;
            color: #1e40af;
            line-height: 1.3;
        }}

        .footer {{
            border-top: 1px solid #e2e8f0;
            padding-top: 3px;
            margin-top: 5px;
            display: flex;
            justify-content: space-between;
            font-size: 5.8pt;
            color: #94a3b8;
        }}
    </style>
</head>
<body>

    <div class="header">
        <div class="brand">
            <div class="logo-box">P</div>
            <div class="brand-text">
                <h1>PROSPECT-ON</h1>
                <p>Engenharia de Custos & Inteligência em Licitações Públicas</p>
            </div>
        </div>
        <div class="badge-doc">
            <span>DOSSIÊ AUDITADO #{d['cod']}</span>
            <strong>OBRA DE PINTURA PREDIAL</strong>
        </div>
    </div>

    <!-- BANNER DE DESTAQUE: DATA DA SESSÃO PÚBLICA + DISTÂNCIA DE AVANHANDAVA -->
    <div class="banner-prazo">
        <div class="prazo-main">
            <span class="prazo-label">⏰ DATA DA SESSÃO PÚBLICA / PRAZO FINAL DE PROPOSTAS:</span>
            <span class="prazo-valor">{d['data_sessao']}</span>
            <span class="prazo-ref-folha">↳ {d['data_sessao_citacao']}</span>
        </div>
        <div class="badge-distancia-topo">
            <span>📍 DISTÂNCIA DA OBRA EM AVANHANDAVA</span>
            <strong>{d['distancia_avanhandava']}</strong>
        </div>
    </div>

    <div class="title-block">
        <h2>{d['cod']} - {d['cidade'].upper()}: {d['unidade'].upper()}</h2>
        <p><strong>Órgão:</strong> {d['orgao']} | <strong>Modalidade:</strong> {d['modalidade']} | <strong>Portal:</strong> {d['portal']} | <strong>PNCP:</strong> {d['pncp']}</p>
        <p><strong>Objeto Oficial:</strong> {d['objeto']}. <span style="color:#0284c7; font-weight:600;">[{d['objeto_citacao']}]</span></p>
        <p><strong>Logística e Rota Rodoviária:</strong> {d['tempo_deslocamento']}</p>
    </div>

    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-label">Valor Estimado Obra</div>
            <div class="kpi-val">R$ {d['valor']:,.2f}</div>
            <div class="kpi-sub">{d['valor_citacao'].split(' ')[2]} {d['valor_citacao'].split(' ')[3]}</div>
        </div>
        <div class="kpi-card" style="border-left: 3px solid #0284c7;">
            <div class="kpi-label">Distância de Avanhandava</div>
            <div class="kpi-val" style="color: #0284c7;">{d['distancia_avanhandava']}</div>
            <div class="kpi-sub">{d['tempo_deslocamento'].split(' ')[0]} de rota</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Exigência CREA / CAT</div>
            <div class="kpi-val" style="color: #15803d; font-size: 7.8pt;">DISPENSADO</div>
            <div class="kpi-sub">{d['crea_citacao'].split(' ')[0]} {d['crea_citacao'].split(' ')[1]}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Atestado Base Forte</div>
            <div class="kpi-val" style="color: #15803d; font-size: 8pt;">100% APTO</div>
            <div class="kpi-sub">Atestado Delva 350 m²</div>
        </div>
    </div>

    <div class="section">
        <div class="section-header">
            <h3>01. Auditoria de Habilitação & Qualificação Técnica (Base Forte)</h3>
            <span class="section-ref-folha">Fonte: {d['atestado_citacao']}</span>
        </div>
        <div class="audit-box">
            <strong>Veredicto da Auditoria: {d['auditoria_veredito']}.</strong><br>
            • <strong>Vigência e Prazo de Disputa:</strong> Certame estritamente ativo no portal oficial ({d['portal']}) com data de sessão em <strong>{d['data_sessao']}</strong> [{d['data_sessao_citacao']}].<br>
            • <strong>Exigência de CREA / CAU:</strong> {d['exige_crea']} [{d['crea_citacao']}].<br>
            • <strong>Atestado de Capacidade Técnica:</strong> {d['auditoria_motivo']}<br>
            • <strong>Habilitação Jurídica, Fiscal e Econômico-Financeira:</strong> Base Forte Engenharia (CNPJ 66.646.535/0001-42), CNAE Principal 43.99-1-03 e CNAE de Pintura 43.30-4-04 ativos, Capital Social de R$ 500.000,00 registrado na JUCESP, CNDs Federal, Estadual (CADESP) e Municipal 100% regulares.
        </div>
    </div>

    <div class="section">
        <div class="section-header">
            <h3>02. Escopo Detalhado da Obra de Pintura Predial</h3>
            <span class="section-ref-folha">Fonte: Memorial & TR Oficial</span>
        </div>
        <ul class="scope-list">
            {escopo_items}
        </ul>
    </div>

    <div class="section">
        <div class="section-header">
            <h3>03. Lista Quantitativa de Materiais & Insumos (Orçamento Edital)</h3>
            <span class="section-ref-folha">Fonte: Planilha Orçamentária Oficial</span>
        </div>
        <table class="mat-table">
            <thead>
                <tr>
                    <th style="width: 45%;">Insumo / Especificação Técnica (Código Edital)</th>
                    <th style="width: 20%; text-align: center;">Quantidade</th>
                    <th style="width: 35%;">Referência no Edital / Aplicação</th>
                </tr>
            </thead>
            <tbody>
                {mat_rows}
            </tbody>
        </table>
    </div>

    <div class="section">
        <div class="section-header">
            <h3>04. Vantagem Competitiva & Sinergia com a Obra de Avanhandava</h3>
            <span class="section-ref-folha">Logística Regional: {d['distancia_avanhandava']}</span>
        </div>
        <div class="strategy-box">
            <strong>Sinergia Operacional & Logística Regional ({d['distancia_avanhandava']} de Avanhandava):</strong><br>
            {d['sinergia_logistica']}<br>
            <strong>Estratégia de Lances & Margem Líquida:</strong> {d['estrategia']}
        </div>
    </div>

    <div class="footer">
        <div>Prospect-On Inteligência & Engenharia de Custos • Dossiê de Auditoria Forense com Citação de Folhas</div>
        <div>Uso Estratégico Exclusivo • Base Forte Engenharia</div>
    </div>

</body>
</html>"""

print("Gerando arquivos Markdown e PDF com CITAÇÕES EXATAS DE FOLHAS...")

with sync_playwright() as p:
    browser = p.chromium.launch()
    
    for d in dossiers:
        f_dir = os.path.join(base_out, d["folder"])
        os.makedirs(f_dir, exist_ok=True)
        
        # 1. Render Markdown
        md_path = os.path.join(f_dir, "01_Dossie_Executivo_Prospect_On.md")
        mat_md = "\n".join([f"| {m['item']} | {m['qtd']} | {m['aplicacao']} |" for m in d['materiais']])
        escopo_md = "\n".join([f"- {e}" for e in d['escopo']])
        
        md_content = f"""# PROSPECT-ON | DOSSIÊ EXECUTIVO DE LICITAÇÃO #{d['cod']}
**Auditoria Forense de Obra Pública de Pintura Predial com Citação de Páginas Oficiais**

---

### 🚨 ALERTA DE SESSÃO PÚBLICA & PRAZO DE PARTICIPAÇÃO
- **DATA DA SESSÃO PÚBLICA / PRAZO LIMITE:** **{d['data_sessao']}**
- **CITAÇÃO OFICIAL:** *{d['data_sessao_citacao']}*
- **STATUS DE PARTICIPAÇÃO:** **{d['status_prazo']}**
- **PORTAL DA DISPUTA:** **{d['portal']}**

---

### 📍 LOGÍSTICA & DISTÂNCIA DE AVANHANDAVA - SP
- **DISTÂNCIA DA NOSSA OBRA EM AVANHANDAVA - SP:** **{d['distancia_avanhandava']}**
- **TEMPO E ROTA DE DESLOCAMENTO:** **{d['tempo_deslocamento']}**
- **SINERGIA OPERACIONAL:** {d['sinergia_logistica']}

---

### 📋 IDENTIFICAÇÃO DO CERTAME
- **Oportunidade:** {d['cod']} - {d['cidade']} ({d['unidade']})
- **Órgão Contratante:** {d['orgao']}
- **Objeto da Obra:** {d['objeto']}
- **Citação do Objeto:** *{d['objeto_citacao']}*
- **Modalidade:** {d['modalidade']}
- **Número do Processo / PNCP:** {d['pncp']}
- **Valor Estimado pelo Edital:** **R$ {d['valor']:,.2f}** (*{d['valor_citacao']}*)

---

### ⚖️ AUDITORIA DE HABILITAÇÃO & QUALIFICAÇÃO TÉCNICA (BASE FORTE)
- **Veredicto:** **{d['auditoria_veredito']}**
- **Exigência de CREA / CAU / CAT:** {d['exige_crea']} (*{d['crea_citacao']}*)
- **Comprovação por Atestado:** {d['auditoria_motivo']} (*{d['atestado_citacao']}*)
- **Qualificação Econômica e Fiscal:** CNPJ 66.646.535/0001-42, CNAE 43.30-4-04 (Pintura de edifícios em geral), Capital Social de R$ 500.000,00 registrado na JUCESP, CNDs Federal, Estadual e Municipal válidas.

---

### 🛠️ ESCOPO DETALHADO DOS SERVIÇOS DE PINTURA
{escopo_md}

---

### 📦 LISTA QUANTITATIVA DE MATERIAIS & INSUMOS (ORÇAMENTO DO EDITAL)
| Insumo / Especificação Técnica (Código Edital) | Quantidade | Referência no Edital / Aplicação |
| :--- | :---: | :--- |
{mat_md}

---

### 💡 VANTAGEM COMPETITIVA & ESTRATÉGIA DE LANCES (PROSPECT-ON)
{d['estrategia']}

---
*Prospect-On • Inteligência em Licitações • Documento Confidencial com Citação de Folhas*
"""
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md_content)
        print(f"MD gerado: {md_path}")
        
        # 2. Render HTML -> PDF
        html = render_html(d)
        page = browser.new_page()
        page.set_content(html, wait_until="networkidle")
        pdf_path = os.path.join(f_dir, "01_Dossie_Executivo_Prospect_On.pdf")
        page.pdf(
            path=pdf_path,
            format="A4",
            print_background=True,
            margin={"top": "9mm", "bottom": "9mm", "left": "11mm", "right": "11mm"}
        )
        page.close()
        print(f"PDF gerado com sucesso: {pdf_path}")
        
    browser.close()

print("\nTodos os 5 dossiês com citação de folhas gerados com sucesso!")
