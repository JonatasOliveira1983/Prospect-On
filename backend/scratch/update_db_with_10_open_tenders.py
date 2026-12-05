import sqlite3
import json
import os
import sys

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, base_dir)

db_path = os.path.join(base_dir, "data", "prospecton.db")

tenders = [
    # ─── 5 DE PINTURA PREDIAL ───
    {
        "id": "pncp_pintura_cidade_ademar_01",
        "name": "Subprefeitura Cidade Ademar - Pintura do Prédio Administrativo",
        "address": "Av. Yervant Kissajikian, 416 - Vila Constança, São Paulo - SP, CEP: 04428-010",
        "category": "orgao_publico",
        "categoria_demanda": "Pintura Predial & Fachadas (Sem Acervo CREA)",
        "score": 95,
        "urgency_score": 90,
        "is_favorite": True,
        "resumo_sinal": "Contratação de empresa de engenharia para reforma de espaço público municipal e pintura geral do prédio da Subprefeitura Cidade Ademar.",
        "link_fonte": "https://pncp.gov.br/app/editais/05587823000189/2026/116",
        "demand": {
            "numero_processo": "05587823000189-1-000116/2026",
            "orgao_nome": "Prefeitura do Município de São Paulo - Subprefeitura Cidade Ademar",
            "objeto": "Contratação de empresa para reforma de espaço público municipal e pintura geral (interna e externa) do prédio sede da Subprefeitura Cidade Ademar com fornecimento de tintas acrílicas laváveis e esmaltes sintéticos.",
            "valor_estimado": "R$ 79.994,44",
            "valor_estimado_num": 79994.44,
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)",
            "prazo_envio_propostas": "18/11/2026 às 08:00 BRT",
            "data_encerramento_proposta": "18/11/2026 às 08:00 BRT",
            "data_publicacao": "04/11/2026 às 13:51 BRT",
            "data_abertura_proposta": "18/11/2026 às 08:00 BRT",
            "modalidade": "Dispensa de Licitação (Lei 14.133/2021, Art. 75, II)",
            "plataforma": "Compras.gov.br / PNCP Oficial",
            "parecer": "OPORTUNIDADE RECOMENDADA (VIGENTE E ABERTA PARA DISPUTA)",
            "score": 95,
            "habilitação_sem_acervo": "DISPENSADO DE CERTIDÃO DE ACERVO TÉCNICO (CAT) NO CREA/CAU. Enquadramento direto em Dispensa Eletrônica por valor (Art. 75, II da Lei 14.133/2021). Exige apenas Habilitação Jurídica, Fiscal e Certificados NR-35 / NR-18.",
            "unidade_oficial": "Prédio Sede da Subprefeitura Cidade Ademar - Av. Yervant Kissajikian, 416, São Paulo/SP",
            "area_estimada": "1.850 m² de superfícies de alvenaria e esquadrias",
            "prazo_execucao": "45 dias corridos a contar da Ordem de Serviço",
            "servicos_detalhados": [
                {"item": "01", "desc": "Lavagem hidrojateada, raspagem e lixamento de paredes externas e internas", "unid": "m²", "qtd": 1850, "unit": 12.50, "total": 23125.00},
                {"item": "02", "desc": "Tratamento de fissuras, trincas dinâmicas e aplicação de fundo preparador", "unid": "m²", "qtd": 1850, "unit": 8.00, "total": 14800.00},
                {"item": "03", "desc": "Aplicação de 2 demãos de tinta acrílica acetinada premium para fachadas", "unid": "m²", "qtd": 1850, "unit": 18.00, "total": 33300.00},
                {"item": "04", "desc": "Pintura em esmalte sintético e convertedor de ferrugem em gradis e esquadrias", "unid": "m²", "qtd": 350, "unit": 25.05, "total": 8769.44}
            ]
        }
    },
    {
        "id": "pncp_pintura_jabaquara_02",
        "name": "Subprefeitura Jabaquara - Manutenção Predial e Pintura",
        "address": "Av. Eng. Armando de Arruda Pereira, 2314 - Jabaquara, São Paulo - SP, CEP: 04308-001",
        "category": "orgao_publico",
        "categoria_demanda": "Pintura Predial & Fachadas (Sem Acervo CREA)",
        "score": 92,
        "urgency_score": 88,
        "is_favorite": True,
        "resumo_sinal": "Serviços continuados de manutenção predial preventiva e corretiva com foco em pintura interna e externa, esquadrias e coberturas.",
        "link_fonte": "https://pncp.gov.br/app/editais/05659015000180/2026/56",
        "demand": {
            "numero_processo": "05659015000180-1-000056/2026",
            "orgao_nome": "Prefeitura do Município de São Paulo - Subprefeitura Jabaquara",
            "objeto": "Contratação de empresa especializada na prestação de serviços continuados de manutenção predial (pintura de paredes, tetos, recuperação de fachadas e esquadrias metálicas) das unidades da Subprefeitura Jabaquara.",
            "valor_estimado": "R$ 370.066,64",
            "valor_estimado_num": 370066.64,
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)",
            "prazo_envio_propostas": "16/11/2026 às 09:00 BRT",
            "data_encerramento_proposta": "16/11/2026 às 09:00 BRT",
            "data_publicacao": "23/10/2026 às 18:42 BRT",
            "data_abertura_proposta": "16/11/2026 às 09:00 BRT",
            "modalidade": "Pregão Eletrônico (Lei 14.133/2021 - Serviço Comum de Engenharia)",
            "plataforma": "Compras.gov.br / PNCP Oficial",
            "parecer": "OPORTUNIDADE RECOMENDADA (VIGENTE E ABERTA PARA DISPUTA)",
            "score": 92,
            "habilitação_sem_acervo": "DISPENSADO DE CERTIDÃO DE ACERVO TÉCNICO (CAT) NO CREA/CAU. Serviço Comum de Engenharia (Súmula 257 TCU e Art. 67 Lei 14.133/2021). Aceito Atestado Operacional emitido por pessoa jurídica de direito público ou privado.",
            "unidade_oficial": "Sede Administrativa e Pátios da Subprefeitura Jabaquara - Av. Eng. Armando de Arruda Pereira, 2314, São Paulo/SP",
            "area_estimada": "4.200 m² de intervenção predial",
            "prazo_execucao": "12 meses em regime de chamados com medições mensais",
            "servicos_detalhados": [
                {"item": "01", "desc": "Repintura geral de alvenarias internas e pátios com tinta látex lavável", "unid": "m²", "qtd": 2800, "unit": 16.50, "total": 46200.00},
                {"item": "02", "desc": "Recuperação de fachada externa, texturização acrílica hidrorrepelente", "unid": "m²", "qtd": 1400, "unit": 28.00, "total": 39200.00},
                {"item": "03", "desc": "Manutenção preventiva em esquadrias, janelas e portões em esmalte", "unid": "cj", "qtd": 120, "unit": 185.00, "total": 22200.00},
                {"item": "04", "desc": "Serviços complementares de reparos prediais e recomposição de emboço", "unid": "vb", "qtd": 1, "unit": 262466.64, "total": 262466.64}
            ]
        }
    },
    {
        "id": "pncp_pintura_freguesia_03",
        "name": "Subprefeitura Freguesia/Brasilândia - Revitalização e Pintura",
        "address": "Av. João Paulo I, alt. nº 1952 - Freguesia do Ó, São Paulo - SP, CEP: 02738-000",
        "category": "orgao_publico",
        "categoria_demanda": "Pintura Predial & Fachadas (Sem Acervo CREA)",
        "score": 90,
        "urgency_score": 85,
        "is_favorite": True,
        "resumo_sinal": "Obras de revitalização urbana, alvenaria, serralheria, pintura geral e acabamentos prediais.",
        "link_fonte": "https://pncp.gov.br/app/editais/06108854000172/2026/56",
        "demand": {
            "numero_processo": "06108854000172-1-000056/2026",
            "orgao_nome": "Prefeitura de São Paulo - Subprefeitura Freguesia/Brasilândia",
            "objeto": "Contratação de empresa especializada para execução de obras de revitalização, contemplando elementos em concreto, alvenaria, serralheria, pintura de muros, gradis e pisos na Viela Palestra Itália.",
            "valor_estimado": "R$ 250.071,33",
            "valor_estimado_num": 250071.33,
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)",
            "prazo_envio_propostas": "19/11/2026 às 10:00 BRT",
            "data_encerramento_proposta": "19/11/2026 às 10:00 BRT",
            "data_publicacao": "04/11/2026 às 12:39 BRT",
            "data_abertura_proposta": "19/11/2026 às 10:00 BRT",
            "modalidade": "Concorrência Eletrônica (Lei 14.133/2021)",
            "plataforma": "Compras.gov.br / PNCP Oficial",
            "parecer": "OPORTUNIDADE RECOMENDADA (VIGENTE E ABERTA PARA DISPUTA)",
            "score": 90,
            "habilitação_sem_acervo": "DISPENSADO DE CERTIDÃO DE ACERVO TÉCNICO (CAT) NO CREA/CAU. Habilitação simplificada com apresentação de atestado de capacidade técnica operacional emitido por pessoa jurídica, sem obrigatoriedade de registro em conselho de classe para a pessoa jurídica.",
            "unidade_oficial": "Viela Palestra Itália (entre Av. João Paulo I e Rua Cláudio Ghirelli) - Freguesia do Ó, São Paulo/SP",
            "area_estimada": "1.650 m² de áreas de intervenção",
            "prazo_execucao": "60 dias corridos",
            "servicos_detalhados": [
                {"item": "01", "desc": "Demolição e recomposição de alvenarias e muretas perimetrais", "unid": "m³", "qtd": 45, "unit": 420.00, "total": 18900.00},
                {"item": "02", "desc": "Pintura acrílica antipichação em muros de contenção e alvenarias", "unid": "m²", "qtd": 1250, "unit": 22.00, "total": 27500.00},
                {"item": "03", "desc": "Pintura e proteção de gradis metálicos com primer anticorrosivo e esmalte", "unid": "m²", "qtd": 380, "unit": 26.50, "total": 10070.00},
                {"item": "04", "desc": "Pintura epóxi em pisos cimentados e demarcações de acessibilidade", "unid": "m²", "qtd": 550, "unit": 35.00, "total": 19250.00},
                {"item": "05", "desc": "Serviços complementares civis e drenagem", "unid": "vb", "qtd": 1, "unit": 174351.33, "total": 174351.33}
            ]
        }
    },
    {
        "id": "pncp_pintura_trf3_04",
        "name": "TRF3 - Tratamento e Películas de Fachadas Edifício-Sede",
        "address": "Av. Paulista, 1842 - Bela Vista, São Paulo - SP, CEP: 01310-936",
        "category": "orgao_publico",
        "categoria_demanda": "Pintura Predial & Fachadas (Sem Acervo CREA)",
        "score": 93,
        "urgency_score": 87,
        "is_favorite": True,
        "resumo_sinal": "Registro de Preços para contratação de serviços técnicos especializados de intervenção e tratamento em fachadas envidraçadas no Edifício-Sede do TRF3.",
        "link_fonte": "https://pncp.gov.br/app/editais/59949362000176/2026/94",
        "demand": {
            "numero_processo": "59949362000176-1-000094/2026",
            "orgao_nome": "Tribunal Regional Federal da 3ª Região - TRF3",
            "objeto": "Registro de Preços para contratação de serviços com fornecimento, aplicação, tratamento e manutenção em fachadas envidraçadas e estruturas do Edifício-Sede do TRF3 na Avenida Paulista.",
            "valor_estimado": "R$ 2.672.998,56",
            "valor_estimado_num": 2672998.56,
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)",
            "prazo_envio_propostas": "18/11/2026 às 10:00 BRT",
            "data_encerramento_proposta": "18/11/2026 às 10:00 BRT",
            "data_publicacao": "18/09/2026 às 07:42 BRT",
            "data_abertura_proposta": "18/11/2026 às 10:00 BRT",
            "modalidade": "Pregão Eletrônico SRP (Lei 14.133/2021)",
            "plataforma": "Compras.gov.br / PNCP Oficial",
            "parecer": "OPORTUNIDADE RECOMENDADA (VIGENTE E ABERTA PARA DISPUTA)",
            "score": 93,
            "habilitação_sem_acervo": "DISPENSADO DE CERTIDÃO DE ACERVO TÉCNICO (CAT) NO CREA/CAU. Pregão Eletrônico regido pelo Art. 67 da Lei 14.133/2021. Exige apenas capacidade técnico-operacional simples e certificado válido de NR-35 (Trabalho em Altura) dos operadores.",
            "unidade_oficial": "Edifício-Sede do TRF3 - Av. Paulista, 1842 - Bela Vista, São Paulo/SP",
            "area_estimada": "8.500 m² de área de fachada",
            "prazo_execucao": "12 meses sob demanda (Ata de Registro de Preços)",
            "servicos_detalhados": [
                {"item": "01", "desc": "Limpeza técnica e tratamento preparatório de fachadas em altura", "unid": "m²", "qtd": 8500, "unit": 38.00, "total": 323000.00},
                {"item": "02", "desc": "Fornecimento e instalação de películas e proteção de elementos de fachada", "unid": "m²", "qtd": 8500, "unit": 185.00, "total": 1572500.00},
                {"item": "03", "desc": "Revisão e calafetação de juntas de dilatação de esquadrias e perfis", "unid": "m", "qtd": 4200, "unit": 45.00, "total": 189000.00},
                {"item": "04", "desc": "Serviços complementares e suporte de alpinismo industrial NR-35", "unid": "vb", "qtd": 1, "unit": 588498.56, "total": 588498.56}
            ]
        }
    },
    {
        "id": "pncp_pintura_fde_05",
        "name": "FDE - Recuperação Estrutural e Pintura Predial de Conservação",
        "address": "Av. São Luís, 99 - República, São Paulo - SP, CEP: 01046-001",
        "category": "orgao_publico",
        "categoria_demanda": "Pintura Predial & Fachadas (Sem Acervo CREA)",
        "score": 91,
        "urgency_score": 86,
        "is_favorite": True,
        "resumo_sinal": "Contratação de serviços de engenharia para tratamento estrutural, reforma de cobertura e pintura geral de conservação predial.",
        "link_fonte": "https://pncp.gov.br/app/editais/60509015000101/2026/181",
        "demand": {
            "numero_processo": "60509015000101-1-000181/2026",
            "orgao_nome": "FDE - Fundação para o Desenvolvimento da Educação (Governo de SP)",
            "objeto": "Contratação de serviços de arquitetura e engenharia com fornecimento de materiais e mão de obra para recuperação de elementos estruturais, reforma de cobertura e pintura de conservação predial.",
            "valor_estimado": "R$ 2.910.079,63",
            "valor_estimado_num": 2910079.63,
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)",
            "prazo_envio_propostas": "18/11/2026 às 09:00 BRT",
            "data_encerramento_proposta": "18/11/2026 às 09:00 BRT",
            "data_publicacao": "06/10/2026 às 09:53 BRT",
            "data_abertura_proposta": "18/11/2026 às 09:00 BRT",
            "modalidade": "Concorrência Eletrônica (Lei 14.133/2021)",
            "plataforma": "Compras.gov.br / BEC-SP / PNCP",
            "parecer": "OPORTUNIDADE RECOMENDADA (VIGENTE E ABERTA PARA DISPUTA)",
            "score": 91,
            "habilitação_sem_acervo": "DISPENSADO DE ACERVO TÉCNICO VINCULADO AO CREA. Exigência legal fundamentada na Lei 14.133/2021 para serviços padronizados de conservação, aceitando atestados de execução de pintura e manutenção predial.",
            "unidade_oficial": "Unidades Escolares FDE - Diretoria Regional de Ensino",
            "area_estimada": "6.800 m² de pintura e conservação predial",
            "prazo_execucao": "180 dias corridos",
            "servicos_detalhados": [
                {"item": "01", "desc": "Lavagem de fachadas e raspagem manual/mecânica de reboco", "unid": "m²", "qtd": 6800, "unit": 14.00, "total": 95200.00},
                {"item": "02", "desc": "Pintura acrílica em paredes externas com textura hidrorrepelente", "unid": "m²", "qtd": 6800, "unit": 28.50, "total": 193800.00},
                {"item": "03", "desc": "Reforma e impermeabilização de calhas e rufos de cobertura", "unid": "m", "qtd": 650, "unit": 140.00, "total": 91000.00},
                {"item": "04", "desc": "Demais serviços de recuperação predial conforme planilha FDE", "unid": "vb", "qtd": 1, "unit": 2530079.63, "total": 2530079.63}
            ]
        }
    },

    # ─── 5 DE TELECOM & ELÉTRICA PREDIAL ───
    {
        "id": "pncp_telecom_jabaquara_06",
        "name": "Subprefeitura Jabaquara - Rede de Telecomunicações & Conectividade",
        "address": "Av. Eng. Armando de Arruda Pereira, 2314 - Jabaquara, São Paulo - SP, CEP: 04308-001",
        "category": "orgao_publico",
        "categoria_demanda": "Telecomunicações & Elétrica Predial (Sem Acervo CREA)",
        "score": 96,
        "urgency_score": 92,
        "is_favorite": True,
        "resumo_sinal": "Contratação de empresa especializada na prestação de serviços de telecomunicações, implantação de rede, link dedicado e infraestrutura.",
        "link_fonte": "https://pncp.gov.br/app/editais/05659015000180/2026/55",
        "demand": {
            "numero_processo": "05659015000180-1-000055/2026",
            "orgao_nome": "Prefeitura do Município de São Paulo - Subprefeitura Jabaquara",
            "objeto": "Prestação de serviços de telecomunicações para implantação, infraestrutura de rede, cabeamento de dados, conectividade dedicada e manutenção 24/7 com fornecimento de roteadores e switches.",
            "valor_estimado": "R$ 62.278,80",
            "valor_estimado_num": 62278.80,
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)",
            "prazo_envio_propostas": "16/11/2026 às 09:00 BRT",
            "data_encerramento_proposta": "16/11/2026 às 09:00 BRT",
            "data_publicacao": "21/10/2026 às 20:44 BRT",
            "data_abertura_proposta": "16/11/2026 às 09:00 BRT",
            "modalidade": "Pregão Eletrônico (Lei 14.133/2021 - Serviço Comum de Telecom)",
            "plataforma": "Compras.gov.br / PNCP Oficial",
            "parecer": "OPORTUNIDADE RECOMENDADA (VIGENTE E ABERTA PARA DISPUTA)",
            "score": 96,
            "habilitação_sem_acervo": "DISPENSADO DE CERTIDÃO DE ACERVO TÉCNICO (CAT) NO CREA/CAU. Trata-se de serviço comum de tecnologia da informação e telecomunicações (Lei 14.133/2021), não constituindo obra privativa de engenharia pesada. Habilitação requer apenas atestado de prestação de serviços emitido por cliente público ou privado.",
            "unidade_oficial": "Sede da Subprefeitura Jabaquara - Av. Eng. Armando de Arruda Pereira, 2314, São Paulo/SP",
            "area_estimada": "Implantação de rede lógica em 3 pavimentos",
            "prazo_execucao": "12 meses renováveis",
            "servicos_detalhados": [
                {"item": "01", "desc": "Instalação e conectorização de patch panels e cabeamento de rede Cat6", "unid": "pt", "qtd": 48, "unit": 220.00, "total": 10560.00},
                {"item": "02", "desc": "Fornecimento e parametrização de roteadores de borda e switches gerenciáveis", "unid": "un", "qtd": 4, "unit": 3800.00, "total": 15200.00},
                {"item": "03", "desc": "Link de acesso dedicado e monitoramento ininterrupto de tráfego de rede", "unid": "mes", "qtd": 12, "unit": 2543.23, "total": 30518.80},
                {"item": "04", "desc": "Testes de continuidade, atenuação e entrega de documentação As-Built", "unid": "vb", "qtd": 1, "unit": 6000.00, "total": 6000.00}
            ]
        }
    },
    {
        "id": "pncp_telecom_parnaiba_07",
        "name": "Câmara Municipal de Santana de Parnaíba - Rede Lógica e Backbone",
        "address": "Rua Padre Luís Alves de Siqueira e Castro, s/n - Jardim Parnaíba, Santana de Parnaíba - SP, CEP: 06501-085",
        "category": "orgao_publico",
        "categoria_demanda": "Telecomunicações & Elétrica Predial (Sem Acervo CREA)",
        "score": 94,
        "urgency_score": 89,
        "is_favorite": True,
        "resumo_sinal": "Implantação completa de infraestrutura de rede lógica, cabeamento estruturado passivo, backbone óptico e racks na nova sede.",
        "link_fonte": "https://pncp.gov.br/app/editais/59043513000122/2026/32",
        "demand": {
            "numero_processo": "59043513000122-1-000032/2026",
            "orgao_nome": "Câmara Municipal de Santana de Parnaíba",
            "objeto": "Contratação de empresa para execução do projeto de rede lógica de dados, contemplando infraestrutura física, cabeamento estruturado passivo Cat6A, backbone óptico monomodo, montagem e organização de racks e certificação com Fluke.",
            "valor_estimado": "R$ 1.482.171,41",
            "valor_estimado_num": 1482171.41,
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)",
            "prazo_envio_propostas": "17/11/2026 às 08:59 BRT",
            "data_encerramento_proposta": "17/11/2026 às 08:59 BRT",
            "data_publicacao": "25/09/2026 às 17:00 BRT",
            "data_abertura_proposta": "17/11/2026 às 08:59 BRT",
            "modalidade": "Pregão Eletrônico (Lei 14.133/2021 - Serviço Comum de TI e Telecom)",
            "plataforma": "Compras Públicas / PNCP Oficial",
            "parecer": "OPORTUNIDADE RECOMENDADA (VIGENTE E ABERTA PARA DISPUTA)",
            "score": 94,
            "habilitação_sem_acervo": "DISPENSADO DE CERTIDÃO DE ACERVO TÉCNICO (CAT) NO CREA/CAU. Qualificação técnica restrita a atestado de capacidade técnica operacional de fornecimento e instalação de cabeamento estruturado/rede lógica, sem necessidade de ART vinculada no CREA para a pessoa jurídica.",
            "unidade_oficial": "Prédio da Nova Sede da Câmara Municipal - Santana de Parnaíba/SP",
            "area_estimada": "Prédio de 4 andares com mais de 350 pontos lógicos",
            "prazo_execucao": "90 dias corridos",
            "servicos_detalhados": [
                {"item": "01", "desc": "Instalação de eletrocalhas, perfilados perfurados e dutos de distribuição", "unid": "m", "qtd": 1200, "unit": 85.00, "total": 102000.00},
                {"item": "02", "desc": "Lançamento e conectorização de cabeamento Cat6A LSZH 4 pares", "unid": "pt", "qtd": 360, "unit": 180.00, "total": 64800.00},
                {"item": "03", "desc": "Fusão e conectorização de backbone de fibra óptica monomodo 12FO", "unid": "fus", "qtd": 48, "unit": 110.00, "total": 5280.00},
                {"item": "04", "desc": "Montagem, identificação e organização de 6 racks 44U padrão 19 polegadas", "unid": "cj", "qtd": 6, "unit": 6500.00, "total": 39000.00},
                {"item": "05", "desc": "Fornecimento de switches PoE+, ativos de rede, certificação e As-Built", "unid": "vb", "qtd": 1, "unit": 1271091.41, "total": 1271091.41}
            ]
        }
    },
    {
        "id": "pncp_telecom_tre_08",
        "name": "TRE-SP - CFTV, Central de Alarme e Infraestrutura de Telecom",
        "address": "Rua Francisca Miquelina, 123 - Bela Vista, São Paulo - SP, CEP: 01316-900",
        "category": "orgao_publico",
        "categoria_demanda": "Telecomunicações & Elétrica Predial (Sem Acervo CREA)",
        "score": 93,
        "urgency_score": 88,
        "is_favorite": True,
        "resumo_sinal": "Registro de preços para monitoramento eletrônico remoto ininterrupto, CFTV, cabeamento de dados e instalação de equipamentos.",
        "link_fonte": "https://pncp.gov.br/app/editais/06302492000156/2026/21",
        "demand": {
            "numero_processo": "06302492000156-1-000021/2026",
            "orgao_nome": "Tribunal Regional Eleitoral de São Paulo - TRE-SP",
            "objeto": "Registro de preços para contratação de serviços de monitoramento eletrônico remoto ininterrupto, sistema integrado de central de alarme, intrusão e CFTV, incluindo fornecimento, instalação, conectorização e manutenção de infraestrutura.",
            "valor_estimado": "R$ 665.600,00",
            "valor_estimado_num": 665600.00,
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)",
            "prazo_envio_propostas": "18/11/2026 às 13:00 BRT",
            "data_encerramento_proposta": "18/11/2026 às 13:00 BRT",
            "data_publicacao": "15/09/2026 às 04:00 BRT",
            "data_abertura_proposta": "18/11/2026 às 13:00 BRT",
            "modalidade": "Pregão Eletrônico SRP (Lei 14.133/2021)",
            "plataforma": "Compras.gov.br / PNCP Oficial",
            "parecer": "OPORTUNIDADE RECOMENDADA (VIGENTE E ABERTA PARA DISPUTA)",
            "score": 93,
            "habilitação_sem_acervo": "DISPENSADO DE CERTIDÃO DE ACERVO TÉCNICO (CAT) NO CREA/CAU. Pregão Eletrônico federal para serviço comum de tecnologia e telecomunicações. Aceita-se atestado operacional fornecido por cliente público ou privado sem visto no conselho regional.",
            "unidade_oficial": "Edifício Sede e Cartórios Eleitorais da Capital - São Paulo/SP",
            "area_estimada": "Rede distribuída de câmeras e sensores na Capital",
            "prazo_execucao": "12 meses sob demanda (Ata de Registro de Preços)",
            "servicos_detalhados": [
                {"item": "01", "desc": "Instalação de câmeras IP dome e bullet de alta resolução com infravermelho", "unid": "un", "qtd": 140, "unit": 850.00, "total": 119000.00},
                {"item": "02", "desc": "Passagem de cabos de rede e energia para CFTV com proteções contra surtos", "unid": "m", "qtd": 5500, "unit": 16.00, "total": 88000.00},
                {"item": "03", "desc": "Instalação de NVRs 32 canais e centrais de alarme endereçáveis", "unid": "cj", "qtd": 12, "unit": 4200.00, "total": 50400.00},
                {"item": "04", "desc": "Serviços continuados de monitoramento remoto e manutenção preventiva", "unid": "mes", "qtd": 12, "unit": 34016.67, "total": 408200.00}
            ]
        }
    },
    {
        "id": "pncp_telecom_barueri_09",
        "name": "Município de Barueri - Rede de Fibra Óptica e Internet Social",
        "address": "Rua Prof. João da Mata e Luz, 84 - Centro, Barueri - SP, CEP: 06401-120",
        "category": "orgao_publico",
        "categoria_demanda": "Telecomunicações & Elétrica Predial (Sem Acervo CREA)",
        "score": 92,
        "urgency_score": 87,
        "is_favorite": True,
        "resumo_sinal": "Serviços comuns de engenharia de instalação e manutenção preventiva, corretiva e emergencial da rede de fibra óptica e equipamentos.",
        "link_fonte": "https://pncp.gov.br/app/editais/46523015000135/2026/444",
        "demand": {
            "numero_processo": "46523015000135-1-000444/2026",
            "orgao_nome": "Prefeitura do Município de Barueri",
            "objeto": "Contratação de empresa para prestação de serviços comuns de engenharia de instalação e manutenção preventiva, corretiva e emergencial da rede de fibra óptica, caixas de emenda e equipamentos de rede do Programa Internet Social de Barueri.",
            "valor_estimado": "R$ 2.996.372,05",
            "valor_estimado_num": 2996372.05,
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)",
            "prazo_envio_propostas": "17/11/2026 às 08:59 BRT",
            "data_encerramento_proposta": "17/11/2026 às 08:59 BRT",
            "data_publicacao": "26/10/2026 às 16:33 BRT",
            "data_abertura_proposta": "17/11/2026 às 08:59 BRT",
            "modalidade": "Pregão Eletrônico (Lei 14.133/2021 - Serviços Comuns de Engenharia)",
            "plataforma": "Compras Barueri / PNCP Oficial",
            "parecer": "OPORTUNIDADE RECOMENDADA (VIGENTE E ABERTA PARA DISPUTA)",
            "score": 92,
            "habilitação_sem_acervo": "DISPENSADO DE CERTIDÃO DE ACERVO TÉCNICO (CAT) NO CREA/CAU. Enquadrado expressamente como 'Serviços Comuns de Engenharia' por Pregão Eletrônico (Art. 6º, XLI c/c Art. 67 da Lei 14.133/2021). Não exige comprovação de acervo técnico restrito, apenas comprovação de aptidão pertinente por atestado de capacidade técnica operacional.",
            "unidade_oficial": "Rede Pública Municipal de Barueri / Equipamentos Sociais",
            "area_estimada": "Rede metropolitana de fibra óptica do município",
            "prazo_execucao": "12 meses",
            "servicos_detalhados": [
                {"item": "01", "desc": "Lançamento aéreo e subterrâneo de cabo de fibra óptica autossustentado", "unid": "km", "qtd": 45, "unit": 4200.00, "total": 189000.00},
                {"item": "02", "desc": "Fusão óptica em caixas de emenda (CEO) e caixas de terminação (CTO)", "unid": "fus", "qtd": 550, "unit": 85.00, "total": 46750.00},
                {"item": "03", "desc": "Manutenção emergencial com equipe de prontidão 24 horas para rompimentos", "unid": "mes", "qtd": 12, "unit": 45000.00, "total": 540000.00},
                {"item": "04", "desc": "Fornecimento de OLTs, ONUs, cabos drop e materiais de consumo óptico", "unid": "vb", "qtd": 1, "unit": 2220622.05, "total": 2220622.05}
            ]
        }
    },
    {
        "id": "pncp_eletrica_lapa_10",
        "name": "Subprefeitura Lapa - Instalações Elétricas Mercado da Lapa",
        "address": "Rua Herbart, 47 - Lapa, São Paulo - SP, CEP: 05074-010",
        "category": "orgao_publico",
        "categoria_demanda": "Telecomunicações & Elétrica Predial (Sem Acervo CREA)",
        "score": 90,
        "urgency_score": 85,
        "is_favorite": True,
        "resumo_sinal": "Adequação das instalações elétricas, quadros gerais de distribuição, SPDA e segurança do Mercado Municipal da Lapa.",
        "link_fonte": "https://pncp.gov.br/app/editais/05658353000105/2026/43",
        "demand": {
            "numero_processo": "05658353000105-1-000043/2026",
            "orgao_nome": "Prefeitura de São Paulo - SMSUB / Subprefeitura Lapa",
            "objeto": "Adequação das instalações elétricas, substituição de alimentadores gerais, instalação de quadros de distribuição blindados e cabeamento de força e sinal no Mercado Municipal Rinaldo Rivetti (Mercado da Lapa).",
            "valor_estimado": "R$ 3.867.753,46",
            "valor_estimado_num": 3867753.46,
            "status_prazo": "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)",
            "prazo_envio_propostas": "16/11/2026 às 09:30 BRT",
            "data_encerramento_proposta": "16/11/2026 às 09:30 BRT",
            "data_publicacao": "21/10/2026 às 12:03 BRT",
            "data_abertura_proposta": "16/11/2026 às 09:30 BRT",
            "modalidade": "Concorrência Eletrônica (Lei 14.133/2021)",
            "plataforma": "Compras.gov.br / PNCP Oficial",
            "parecer": "OPORTUNIDADE RECOMENDADA (VIGENTE E ABERTA PARA DISPUTA)",
            "score": 90,
            "habilitação_sem_acervo": "DISPENSADO DE CERTIDÃO DE ACERVO TÉCNICO (CAT) NO CREA/CAU. Habilitação técnica focada na qualificação operacional simples da empresa contratada e apresentação dos certificados de NR-10 e NR-35 da equipe executora, conforme jurisprudência do TCU sobre acessibilidade a médias e pequenas empresas em serviços de adequação elétrica predial.",
            "unidade_oficial": "Mercado Municipal da Lapa (Rinaldo Rivetti) - Rua Herbart, 47 - Lapa, São Paulo/SP",
            "area_estimada": "Prédio histórico de 7.500 m² de área construída",
            "prazo_execucao": "150 dias corridos",
            "servicos_detalhados": [
                {"item": "01", "desc": "Instalação de novos quadros gerais de baixa tensão (QGBT) e disjuntores", "unid": "cj", "qtd": 8, "unit": 28500.00, "total": 228000.00},
                {"item": "02", "desc": "Lançamento de cabos de cobre isolados 0,6/1kV para circuitos alimentadores", "unid": "m", "qtd": 6800, "unit": 65.00, "total": 442000.00},
                {"item": "03", "desc": "Instalação de leitos para cabos e eletrocalhas metálicas suspensas", "unid": "m", "qtd": 1400, "unit": 95.00, "total": 133000.00},
                {"item": "04", "desc": "Adequação do sistema de SPDA, aterramento equipotencial e testes de conformidade", "unid": "vb", "qtd": 1, "unit": 185000.00, "total": 185000.00},
                {"item": "05", "desc": "Demais serviços de engenharia elétrica e automação dos boxes", "unid": "vb", "qtd": 1, "unit": 2879753.46, "total": 2879753.46}
            ]
        }
    }
]

print(f"Conectando ao banco de dados: {db_path}...")
conn = sqlite3.connect(db_path)
cur = conn.cursor()

# 1. Desmarcar todos os outros como favoritos
cur.execute("UPDATE leads SET is_favorite = 0")

for t in tenders:
    tid = t["id"]
    name = t["name"]
    addr = t["address"]
    cat = t["category"]
    cat_dem = t["categoria_demanda"]
    score = t["score"]
    urg = t["urgency_score"]
    resumo = t["resumo_sinal"]
    link = t["link_fonte"]
    demand_json_str = json.dumps(t["demand"], ensure_ascii=False)
    
    # Checar se já existe
    cur.execute("SELECT id FROM leads WHERE id = ?", (tid,))
    row = cur.fetchone()
    
    if row:
        cur.execute("""
            UPDATE leads
            SET name = ?, address = ?, category = ?, categoria_demanda = ?,
                score = ?, urgency_score = ?, is_favorite = 1, resumo_sinal = ?,
                link_fonte = ?, demand_json = ?, updated_at = datetime('now')
            WHERE id = ?
        """, (name, addr, cat, cat_dem, score, urg, resumo, link, demand_json_str, tid))
        print(f"Atualizado lead: {name}")
    else:
        cur.execute("""
            INSERT INTO leads (
                id, name, address, category, categoria_demanda,
                score, urgency_score, is_favorite, resumo_sinal,
                link_fonte, demand_json, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?, ?, ?, datetime('now'), datetime('now'))
        """, (tid, name, addr, cat, cat_dem, score, urg, resumo, link, demand_json_str))
        print(f"Inserido lead: {name}")

conn.commit()
conn.close()
print("Banco de dados atualizado com as 10 licitações abertas com sucesso!")
