import os
import pypdf
from playwright.sync_api import sync_playwright

dest_root = r"C:\Users\jonat\Desktop\Oportunidades\5 Novas Oportunidades Reais Pintura e Reforma"

dossiers = [
    {
        "cod": "01",
        "folder": "01 - Aracatuba - UNESP Pintura e Sinalizacao (60 km)",
        "cidade": "Araçatuba / SP",
        "distancia_avanhandava": "60 km",
        "tempo_deslocamento": "45 min via SP-300 (Rod. Marechal Rondon)",
        "sinergia_logistica": "Apenas 45 minutos da obra de Avanhandava pela Rod. Marechal Rondon (SP-300). Bate-volta diário da equipe sem custo de hospedagem.",
        "orgao": "UNESP - Faculdade de Medicina Veterinária de Araçatuba (UASG 102336)",
        "unidade": "Campus de Araçatuba (Rua Clóvis Pestana, 793)",
        "objeto": "Contratação de serviços de pintura de meio-fio, sinalização horizontal e implantação de sinalização vertical",
        "objeto_citacao": "Aviso-de-contratacao-direta-90021.26 completo.pdf (Pág. 1)",
        "valor": 65259.31,
        "valor_citacao": "Aviso-de-contratacao-direta-90021.26 completo.pdf (Pág. 1)",
        "modalidade": "Dispensa Eletrônica nº 90021/2026 / 69/2026 (Art. 75 Lei 14.133/21)",
        "pncp": "48031918000124-1-003478/2026",
        "portal": "Compras.gov.br / PNCP",
        "data_sessao": "27/11/2026 (08h às 14h)",
        "data_sessao_citacao": "Aviso-de-contratacao-direta-90021.26 completo.pdf (Pág. 1 e Pág. 3)",
        "crea_badge": "EXIGE CREA/CAU",
        "crea_color": "#b45309",
        "exige_crea": "EXIGE REGISTRO NO CREA/CAU NA CONTRATAÇÃO",
        "crea_citacao": "Aviso-de-contratacao-direta-90021.26 completo.pdf (Pág. 12, Item 10.1.5.3)",
        "status_atestado": "VERIFICAR CREA/SP",
        "atestado_citacao": "Aviso (Pág. 12, Item 10.1.5.3) e ETP (Pág. 6, Item 9)",
        "auditoria_veredito": "ATENÇÃO: EXIGE REGISTRO CREA/CAU (ITEM 10.1.5.3)",
        "auditoria_motivo": "O Aviso oficial (Pág. 12, Item 10.1.5.3) exige para celebração da contratação a apresentação do registro ou inscrição do fornecedor no CREA ou CAU competente (com visto CREA/SP ou CAU/SP). Recomenda-se validar o registro da Base Forte antes de lançar proposta na sessão de 27/11 (08h-14h).",
        "escopo": [
            "Pintura dos meios-fios / guias de sarjeta nas áreas internas da FMVA (1302026.pdf, Pág. 4-5; ETP Pág. 2).",
            "Pintura de lombadas, símbolos PCD, vagas de veículos e bolsões com tinta à base de solvente (1302026.pdf, Pág. 6).",
            "Pintura de faixas e legendas 'PARE' para sinalização viária horizontal (1302026.pdf, Pág. 5; ETP Pág. 3).",
            "Implantação de sinalização vertical conforme especificações do Termo de Referência (1302026.pdf, Pág. 1)."
        ],
        "materiais": [
            {"item": "Tinta própria p/ sinalização viária (base solvente)", "qtd": "Conforme TR", "aplicacao": "1302026.pdf (Pág. 6, Item 3.3.4 e 3.3.8)"},
            {"item": "Tinta acrílica demarcação (ref. ETP > R$ 450/balde 18L)", "qtd": "Conforme TR", "aplicacao": "ETP102336_000020_2026.pdf (Pág. 5)"},
            {"item": "Pintura de meios-fios/guias de sarjeta", "qtd": "Lote Único", "aplicacao": "1302026.pdf (Pág. 4, Item 3.1.4)"},
            {"item": "Placas e postes de sinalização vertical", "qtd": "Conforme TR", "aplicacao": "1302026.pdf (Pág. 1) e ETP (Pág. 4)"}
        ],
        "estrategia": "Dispensa eletrônica em Araçatuba (60 km de Avanhandava), valor global de R$ 65.259,31 (cotacao-resumido-88-2026.pdf, Pág. 1). Atenção ao prazo imediato (27/11/2026 das 08h às 14h) e à exigência do Item 10.1.5.3 (registro CREA/CAU)."
    },
    {
        "cod": "02",
        "folder": "02 - Colina - Reforma e Pintura Centro Idoso (228 km)",
        "cidade": "Colina / SP",
        "distancia_avanhandava": "228 km",
        "tempo_deslocamento": "2h 35min via SP-300 / SP-326",
        "sinergia_logistica": "Mesma cidade da UBS Sydnei Ferreira (Colina/SP), permitindo logística compartilhada se ganhar ambas as obras municipais.",
        "orgao": "Prefeitura Municipal de Colina - SP",
        "unidade": "Centro de Convivência do Idoso (Rua Antonio Guarnieri, nº 714 - Vila Cunha)",
        "objeto": "Execução de reforma e manutenção da pintura do prédio e quadra do Centro de Convivência do Idoso (Emenda nº 024/2025)",
        "objeto_citacao": "Edital_do_Prego_Eletrnico_n_0622026.pdf (Pág. 1) e Aviso_de_Retificao.pdf (Pág. 1)",
        "valor": 84999.85,
        "valor_citacao": "[4]-0368917_Planilha.pdf (Pág. 2) - BDI 23% incluso",
        "modalidade": "Pregão Eletrônico nº 062/2026 (Processo SEI 3512001.412.00002104/2026-90)",
        "pncp": "45291234000173-1-000179/2026",
        "portal": "BLL Compras / PNCP",
        "data_sessao": "11/12/2026 às 09:00h",
        "data_sessao_citacao": "Aviso_de_Retificao.pdf (Pág. 1 - propostas até 11/12 08:50h)",
        "crea_badge": "ATESTADO PJ",
        "crea_color": "#15803d",
        "exige_crea": "ATESTADO PJ DE PINTURA LÁTEX ACRÍLICA (SEM EXIGÊNCIA DE CAT NO EDITAL)",
        "crea_citacao": "Edital_do_Prego_Eletrnico_n_0622026.pdf (Págs. 13-14, Itens 8.26 e 8.28)",
        "status_atestado": "APTO PINTURA (350m² vs 248m²)",
        "atestado_citacao": "Edital (Pág. 13, Item 8.26.1 e Pág. 14, Item 8.28)",
        "auditoria_veredito": "APTO EM PINTURA (ATENÇÃO ITEM 8.28 CALÇADA)",
        "auditoria_motivo": "O Item 8.26.1 (Pág. 13) exige atestado PJ de 'Pintura látex acrílica conforme Termo de Referência' com mínimo de 50% (Item 8.28, Pág. 14 = 248,60 m² dos 497,20 m² da planilha). O atestado da DELVA (350 m²) atende 140% da pintura! Nota: o Item 8.28 (Pág. 14) cita também 'Concretagem de Calçada' — verificar via esclarecimento se o atestado de pintura basta.",
        "escopo": [
            "Pintura paredes interna/externa látex acrílico, incluso reparos e fissuras - 497,20 m² ([4]-0368917_Planilha.pdf, Pág. 1).",
            "Esmalte à base d'água em superfície metálica da cobertura da quadra c/ zarcão - 345,05 m² (Planilha, Pág. 1; Esclarecimentos Pág. 1).",
            "Esmalte em esquadrias metálicas (76,80 m²), portas de madeira (75,60 m²) e gradil/corrimãos (70,00 m²) (Planilha, Pág. 1).",
            "Pintura em piso cimentado látex acrílico em calçadas (301,34 m²) e quadra esportiva (267,20 m² + 81m linhas) (Planilha, Pág. 1)."
        ],
        "materiais": [
            {"item": "CDHU 33.10.030 - Pintura Paredes Látex Acrílico", "qtd": "497,20 m²", "aplicacao": "[4]-0368917_Planilha.pdf (Pág. 1) - R$ 23.164,55"},
            {"item": "CDHU 33.11.050 - Esmalte Base Água Cobertura Metálica", "qtd": "345,05 m²", "aplicacao": "[4]-0368917_Planilha.pdf (Pág. 1) - R$ 22.235,02"},
            {"item": "CDHU 33.11.050 - Esmalte Esquadrias Metálicas / Gradil", "qtd": "146,80 m²", "aplicacao": "[4]-0368917_Planilha.pdf (Pág. 1) - R$ 9.459,79"},
            {"item": "CDHU 33.12.011 - Esmalte Base Água Madeira (Portas)", "qtd": "75,60 m²", "aplicacao": "[4]-0368917_Planilha.pdf (Pág. 1) - R$ 4.914,76"},
            {"item": "CDHU 33.06.020 - Pintura Piso Cimentado e Quadra", "qtd": "568,54 m²", "aplicacao": "[4]-0368917_Planilha.pdf (Pág. 1) - R$ 19.652,16"}
        ],
        "estrategia": "Obra 100% focada em PINTURA (R$ 79.886,36 de pintura + R$ 5.113,49 de limpeza = R$ 84.999,85 com BDI de 23%). Prazo prorrogado pela Retificação nº 01 para 11/12/2026 às 09:00h. Excelente aderência técnica."
    },
    {
        "cod": "03",
        "folder": "03 - Balbinos - Reforma Base PM CPI-4 (75 km)",
        "cidade": "Balbinos / SP",
        "distancia_avanhandava": "75 km",
        "tempo_deslocamento": "1h 00min via SP-300 / SP-331",
        "sinergia_logistica": "Balbinos fica a cerca de 75 km de Avanhandava (região de Lins/Pirajuí). Excelente proximidade geográfica para equipe regional.",
        "orgao": "Polícia Militar do Estado de SP - CPI-4 Bauru (UASG 180159)",
        "unidade": "Destacamento Militar de Balbinos - 3º GP / 2ª Cia / 4º BPM/I (Rua Santina Pasquim Luizão, 1-115)",
        "objeto": "Contratação de serviços comuns de engenharia de reforma e manutenção da Base de Balbinos (3º GP PM)",
        "objeto_citacao": "Anexo VI - Planilha_Orcamentaria__4BPMI.pdf (Pág. 1) e PNCP 5059/2026",
        "valor": 99505.90,
        "valor_citacao": "Anexo VI - Planilha_Orcamentaria__4BPMI.pdf (Pág. 2) - BDI 25,15%",
        "modalidade": "Pregão Eletrônico nº 19/2026 (UASG 180159)",
        "pncp": "46377800000127-1-005059/2026",
        "portal": "Compras.gov.br / PNCP",
        "data_sessao": "07/12/2026 às 09:00h",
        "data_sessao_citacao": "192026.pdf (Pág. 1) e EDITAL COMPLETO.pdf (Pág. 1)",
        "crea_badge": "VERIFICAR TR",
        "crea_color": "#b45309",
        "exige_crea": "CONFERIR ANEXO I (PÁGS. DIGITALIZADAS EM IMAGEM)",
        "crea_citacao": "Anexo I - TR_151_2026_e_anexos.pdf (Págs. 1-16 em imagem)",
        "status_atestado": "CONFERIR TR",
        "atestado_citacao": "192026.pdf (Pág. 7) remete às exigências do Anexo I",
        "auditoria_veredito": "REFORMA GERAL + PINTURA (CONFERIR EXIGÊNCIAS NO TR)",
        "auditoria_motivo": "O edital trata de reforma completa (pisos cerâmicos R$ 37.770, esquadrias R$ 14.034, elétrica R$ 12.931, contrapiso R$ 11.898 e pinturas R$ 11.528). Como as páginas 1 a 16 do Anexo I (TR_151_2026) foram digitalizadas como imagem sem OCR, é necessário checar visualmente se exige CAT no CREA.",
        "escopo": [
            "Pinturas Gerais (Item 6): pintura interna paredes/tetos PVA (150 m²), externa acrílica (170 m²) e piso (150 m²) (Anexo VI, Pág. 2; TR Pág. 20).",
            "Revestimentos e Pisos (Item 5): demolição (194 m²) e instalação de porcelanato/cerâmica (Anexo VI, Pág. 2).",
            "Esquadrias (Item 4): retirada e instalação de caixilhos e porta de alumínio (Anexo VI, Pág. 2).",
            "Infraestrutura Elétrica (Item 3) e Drenagem/Contrapiso (Item 2) (Anexo VI, Págs. 1-2)."
        ],
        "materiais": [
            {"item": "SINAPI 88485/104641 - Selador + Látex Econômica Interna", "qtd": "150,00 m²", "aplicacao": "Anexo VI - Planilha_Orcamentaria__4BPMI.pdf (Pág. 2) - R$ 3.037,39"},
            {"item": "SINAPI 88415/104642 - Selador + Látex Standard Externa", "qtd": "170,00 m²", "aplicacao": "Anexo VI - Planilha_Orcamentaria__4BPMI.pdf (Pág. 2) - R$ 3.893,42"},
            {"item": "SINAPI 102491 - Pintura de Piso c/ Tinta Acrílica 2 Demãos", "qtd": "150,00 m²", "aplicacao": "Anexo VI - Planilha_Orcamentaria__4BPMI.pdf (Pág. 2) - R$ 4.597,39"},
            {"item": "SINAPI 87263 - Piso Porcelanato 60x60 + Demolição", "qtd": "150,00 m²", "aplicacao": "Anexo VI - Planilha_Orcamentaria__4BPMI.pdf (Pág. 2) - R$ 22.059,56"},
            {"item": "CDHU/SINAPI - Esquadrias, Elétrica e Contrapiso", "qtd": "Lote Obra", "aplicacao": "Anexo VI - Planilha_Orcamentaria__4BPMI.pdf (Págs. 1-2)"}
        ],
        "estrategia": "Valor global de R$ 99.505,90 (BDI 25,15%) a 75 km de Avanhandava. Atenção: pintura representa R$ 11.528,19 (11,6% da obra); o restante envolve piso, elétrica e esquadrias."
    },
    {
        "cod": "04",
        "folder": "04 - SJ Rio Preto - Reforma 16 BPMI (110 km)",
        "cidade": "Vitória Brasil / SP",
        "distancia_avanhandava": "165 km",
        "tempo_deslocamento": "2h 05min via SP-461 / SP-320",
        "sinergia_logistica": "Obra no noroeste paulista (município de Vitória Brasil, subordinado ao 16º BPM/I de Fernandópolis/CPI-5 SJ Rio Preto).",
        "orgao": "Polícia Militar do Estado de SP - CPI-5 SJ Rio Preto (UASG 180160)",
        "unidade": "Sede do 1º GP/PM da 2ª Cia do 16º BPM/I (Vitória Brasil/SP)",
        "objeto": "Contratação de empresa especializada para reforma predial da sede do 1º Gp/PM da 2ª Cia do 16º BPM/I – Vitória Brasil",
        "objeto_citacao": "7 - EDITAL - Reforma Predial da sede do 1GP da 2CIA DO 16BPMI.pdf (Pág. 1)",
        "valor": 55039.87,
        "valor_citacao": "7 - EDITAL - Reforma Predial da sede do 1GP da 2CIA DO 16BPMI.pdf (Pág. 1)",
        "modalidade": "Pregão Eletrônico nº 328/2026 (UASG 180160)",
        "pncp": "46377800000127-1-005112/2026",
        "portal": "Compras.gov.br / PNCP",
        "data_sessao": "11/12/2026 às 09:00h",
        "data_sessao_citacao": "7 - EDITAL - Reforma Predial...pdf (Pág. 1)",
        "crea_badge": "EXIGE CAT CREA",
        "crea_color": "#b91c1c",
        "exige_crea": "EXIGE CAT NO CREA/CAU (ENGENHEIRO CIVIL / ARQUITETO)",
        "crea_citacao": "7 - EDITAL - Reforma Predial...pdf (Pág. 44, Tabela 2)",
        "status_atestado": "IMPEDITIVO S/ CAT",
        "atestado_citacao": "7 - EDITAL - Reforma Predial...pdf (Pág. 43, Item 8.40 e Pág. 44, Tabela 2)",
        "auditoria_veredito": "BLOQUEIO TÉCNICO: EXIGE CAT CREA/CAU (TABELA 2, PÁG. 44)",
        "auditoria_motivo": "O Edital (Pág. 44, Tabela 2) exige expressamente CAT emitida pelo CREA ou CAU em nome de Engenheiro Civil ou Arquiteto para: Broca em concreto armado (5,22%), Concreto usinado fck=25 Mpa (10,13%) e Estrutura de madeira tesourada (14,97%). Como a Base Forte possui apenas atestado operacional de pintura (DELVA), NÃO atende sem responsável técnico com CAT estrutural.",
        "escopo": [
            "Serviços preliminares, fundação (brocas em concreto armado), alvenaria e estrutura (Edital, Pág. 25, Item 5.1.4.4 e Pág. 44).",
            "Cobertura com estrutura de madeira tesourada para telha de barro (Edital, Pág. 25 e Pág. 44, Tabela 2).",
            "Adequação do portão, base de motor em concreto usinado e serviços de acabamento (Edital, Pág. 25 e Pág. 44)."
        ],
        "materiais": [
            {"item": "CDHU - Broca em concreto armado Ø 25 cm", "qtd": "Conforme Planilha", "aplicacao": "7 - EDITAL...pdf (Pág. 44, Tabela 2, c.1 - 5,22%)"},
            {"item": "CDHU - Concreto usinado fck = 25 Mpa", "qtd": "Conforme Planilha", "aplicacao": "7 - EDITAL...pdf (Pág. 44, Tabela 2, c.2 - 10,13%)"},
            {"item": "CDHU - Estrutura madeira tesourada p/ telha barro", "qtd": "Conforme Planilha", "aplicacao": "7 - EDITAL...pdf (Pág. 44, Tabela 2, c.3 - 14,97%)"}
        ],
        "estrategia": "Auditoria honesta: embora o valor (R$ 55.039,87) e o prazo (11/12/2026) sejam atrativos, é uma obra estrutural/cobertura que exige Engenheiro Civil com CAT registrada no CREA. Só participar se houver contratação/vínculo de RT com esse acervo."
    },
    {
        "cod": "05",
        "folder": "05 - SJ Rio Preto - Reforma Alojamento 9 BAEP (110 km)",
        "cidade": "São José do Rio Preto / SP",
        "distancia_avanhandava": "110 km",
        "tempo_deslocamento": "1h 20min via SP-425 / BR-153",
        "sinergia_logistica": "Apenas 1h20 de Avanhandava por rodovia de fácil acesso. Obra enxuta (R$ 27,5 mil) dentro de quartel estruturado.",
        "orgao": "Polícia Militar do Estado de SP - CPI-5 SJ Rio Preto (UASG 180160)",
        "unidade": "Sede do 9º BAEP - Alojamento de Capitães (São José do Rio Preto/SP)",
        "objeto": "Serviço de readequação e reforma do alojamento de capitães da sede do 9º BAEP em São José do Rio Preto/SP",
        "objeto_citacao": "13.  Edital_pregao_lei_14-133.pdf (Pág. 1)",
        "valor": 27505.43,
        "valor_citacao": "13.  Edital_pregao_lei_14-133.pdf (Pág. 1 e Pág. 36, Item 9.1)",
        "modalidade": "Pregão Eletrônico nº 180160-326/2026 (UASG 180160)",
        "pncp": "46377800000127-1-004958/2026",
        "portal": "Compras.gov.br / PNCP",
        "data_sessao": "07/12/2026 às 09:00h",
        "data_sessao_citacao": "13.  Edital_pregao_lei_14-133.pdf (Pág. 1)",
        "crea_badge": "DISPENSADO CAT",
        "crea_color": "#15803d",
        "exige_crea": "NÃO EXIGE CAT NO CREA NA QUALIFICAÇÃO TÉCNICA",
        "crea_citacao": "13.  Edital_pregao_lei_14-133.pdf (Pág. 35, Item 8.24)",
        "status_atestado": "100% APTO",
        "atestado_citacao": "13.  Edital_pregao_lei_14-133.pdf (Págs. 35-36)",
        "auditoria_veredito": "100% HABILITADO (SEM EXIGÊNCIA DE CAT CREA)",
        "auditoria_motivo": "Na seção 'Qualificação Técnica' (Pág. 35, Item 8.24), o Edital exige apenas declaração de conhecimento das condições locais/vistoria prévia, sem exigir CAT no CREA/CAU. Para qualificação econômico-financeira (Pág. 35, Item 8.22.1), empresas abertas no exercício (Base Forte, 2026) podem apresentar o Balanço de Abertura com índices LG/LC/SG > 1 (atestados por contador, Item 8.23).",
        "escopo": [
            "Emassamento e regularização de paredes para pintura em no mínimo 2 demãos cruzadas e lixamento grão 180/220 (Págs. 23-25).",
            "Aplicação de selador acrílico pigmentado branco e tinta látex acrílica premium superlavável acetinada ou fosca (Págs. 27-28).",
            "Construção de duas paredes de fechamento para novo banheiro interno (alvenaria, impermeabilização e reboco) (Pág. 25, Item H).",
            "Instalação de forro de PVC rígido 8-10 mm e luminárias LED de embutir (Pág. 27-28, Item M)."
        ],
        "materiais": [
            {"item": "Selador acrílico pigmentado branco / fundo preparador", "qtd": "Ver Link Pág. 37", "aplicacao": "13. Edital...pdf (Pág. 28, Item L)"},
            {"item": "Massa corrida acrílica/PVA + lixas grão 150/180 e 220/240", "qtd": "Ver Link Pág. 37", "aplicacao": "13. Edital...pdf (Págs. 25 e 28)"},
            {"item": "Tinta látex acrílico premium branca superlavável", "qtd": "Ver Link Pág. 37", "aplicacao": "13. Edital...pdf (Pág. 28, Item L)"},
            {"item": "Forro PVC rígido 8-10mm + luminárias LED + alvenaria", "qtd": "Ver Link Pág. 37", "aplicacao": "13. Edital...pdf (Págs. 25, 27-28, Itens H e M)"}
        ],
        "estrategia": "Valor estimado de R$ 27.505,43 (Pág. 36), sessão em 07/12/2026 às 09:00h. Planilha detalhada disponível no link oficial citado na Pág. 37 do Edital. Excelente oportunidade de baixo valor sem trava de CAT no CREA."
    }
]

def render_md(d):
    mat_rows_md = "\n".join([f"| **{m['item']}** | `{m['qtd']}` | {m['aplicacao']} |" for m in d['materiais']])
    escopo_md = "\n".join([f"- {e}" for e in d['escopo']])

    return f"""# PROSPECT-ON | DOSSIÊ EXECUTIVO DE LICITAÇÃO #{d['cod']}
**Auditoria Forense Real sobre Documentos Oficiais Baixados do PNCP**

---

### 🚨 ALERTA DE SESSÃO PÚBLICA & PRAZO DE PARTICIPAÇÃO
- **DATA DA SESSÃO PÚBLICA / PRAZO LIMITE:** **{d['data_sessao']}**
- **CITAÇÃO OFICIAL:** *{d['data_sessao_citacao']}*
- **PORTAL DA DISPUTA:** **{d['portal']}**

---

### 📍 LOGÍSTICA & DISTÂNCIA DE AVANHANDAVA - SP
- **DISTÂNCIA DA NOSSA OBRA EM AVANHANDAVA - SP:** **{d['distancia_avanhandava']}**
- **TEMPO E ROTA DE DESLOCAMENTO:** **{d['tempo_deslocamento']}**
- **SINERGIA OPERACIONAL:** {d['sinergia_logistica']}

---

### 📋 IDENTIFICAÇÃO DO CERTAME (FONTE REAL PNCP)
- **Oportunidade:** {d['cod']} - {d['cidade']} ({d['unidade']})
- **Órgão Contratante:** {d['orgao']}
- **Objeto da Obra:** {d['objeto']}
- **Citação do Objeto:** *{d['objeto_citacao']}*
- **Modalidade:** {d['modalidade']}
- **Código PNCP:** `{d['pncp']}`
- **Valor Estimado pelo Edital:** **R$ {d['valor']:,.2f}** (*{d['valor_citacao']}*)

---

### ⚖️ AUDITORIA DE HABILITAÇÃO & QUALIFICAÇÃO TÉCNICA (BASE FORTE)
- **Veredicto da Auditoria:** **{d['auditoria_veredito']}**
- **Exigência de CREA / CAU:** **{d['exige_crea']}** (*{d['crea_citacao']}*)
- **Atestado de Capacidade Técnica:** **{d['status_atestado']}** (*{d['atestado_citacao']}*)
- **Análise Técnica Conclusiva:** {d['auditoria_motivo']}

---

### 🔨 ESCOPO DETALHADO (EXTRAÍDO DOS ANEXOS OFICIAIS)
{escopo_md}

---

### 📊 ITENS DE PINTURA & INSUMOS (ORÇAMENTO OFICIAL)
| Item / Especificação Oficial | Quantidade | Referência Exata no Arquivo Baixado |
| :--- | :---: | :--- |
{mat_rows_md}

---

### 💡 OBSERVAÇÕES & ESTRATÉGIA
- {d['estrategia']}

---
*Prospect-On Engenharia de Custos • Auditoria 100% Real com Citação de Arquivos e Páginas do PNCP*
"""

def render_dossier_html(d):
    mat_rows = "".join([f"""
        <tr>
            <td style="padding: 4px 6px; border-bottom: 1px solid #e2e8f0; font-size: 7pt; color: #1e293b;"><strong>{m['item']}</strong></td>
            <td style="padding: 4px 6px; border-bottom: 1px solid #e2e8f0; font-size: 7pt; text-align: center; font-family: 'JetBrains Mono', monospace; font-weight: 700; color: #0284c7;">{m['qtd']}</td>
            <td style="padding: 4px 6px; border-bottom: 1px solid #e2e8f0; font-size: 6.8pt; color: #475569;">{m['aplicacao']}</td>
        </tr>
    """ for m in d['materiais']])
    
    escopo_items = "".join([f"<li style='margin-bottom: 1.5px;'>{e}</li>" for e in d['escopo']])

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>Dossiê Executivo - {d['cod']} - {d['cidade']}</title>
    <style>
        @page {{ size: A4 portrait; margin: 8mm 10mm 8mm 10mm; }}
        * {{ box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; margin:0; padding:0; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; font-size: 7.6pt; line-height: 1.28; color: #1e293b; background: #fff; }}
        .header {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #0F2042; padding-bottom: 4px; margin-bottom: 5px; }}
        .brand {{ display: flex; align-items: center; gap: 8px; }}
        .logo-box {{ background: #0F2042; color: #fff; font-weight: 900; font-size: 12pt; padding: 3px 7px; border-radius: 4px; }}
        .brand-text h1 {{ font-size: 10pt; font-weight: 800; color: #0F2042; letter-spacing: 0.4px; }}
        .brand-text p {{ font-size: 5.8pt; color: #64748b; font-weight: 600; text-transform: uppercase; }}
        .badge-doc {{ background: #f1f5f9; border: 1px solid #cbd5e1; padding: 2.5px 7px; border-radius: 4px; text-align: right; }}
        .badge-doc span {{ display: block; font-size: 5.6pt; color: #64748b; font-weight: 700; }}
        .badge-doc strong {{ font-size: 7pt; color: #0F2042; }}
        .banner-prazo {{ background: linear-gradient(135deg, #0F2042 0%, #1e3a8a 100%); color: #fff; border-radius: 4px; padding: 5px 9px; margin-bottom: 5px; display: flex; justify-content: space-between; align-items: center; border-left: 4px solid #eab308; }}
        .prazo-label {{ font-size: 5.6pt; text-transform: uppercase; letter-spacing: 0.6px; color: #cbd5e1; font-weight: 700; display: block; }}
        .prazo-valor {{ font-size: 10.5pt; font-weight: 900; color: #fef08a; font-family: 'JetBrains Mono', monospace; display: block; }}
        .prazo-ref-folha {{ font-size: 5.8pt; color: #e2e8f0; font-style: italic; display: block; }}
        .badge-distancia-topo {{ background: #fef08a; color: #0F2042; padding: 3px 8px; border-radius: 4px; text-align: right; }}
        .badge-distancia-topo span {{ display: block; font-size: 5.4pt; font-weight: 800; text-transform: uppercase; color: #475569; }}
        .badge-distancia-topo strong {{ font-size: 9.5pt; font-weight: 900; color: #0F2042; font-family: 'JetBrains Mono', monospace; }}
        .title-block {{ margin-bottom: 5px; }}
        .title-block h2 {{ font-size: 8.8pt; font-weight: 800; color: #0F2042; margin-bottom: 1px; text-transform: uppercase; }}
        .title-block p {{ font-size: 6.6pt; color: #475569; line-height: 1.22; }}
        .kpi-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px; margin-bottom: 5px; }}
        .kpi-card {{ background: #f8fafc; border: 1px solid #e2e8f0; padding: 4px 6px; border-radius: 4px; }}
        .kpi-label {{ font-size: 5.5pt; text-transform: uppercase; color: #64748b; font-weight: 700; margin-bottom: 1px; }}
        .kpi-val {{ font-size: 8.5pt; font-weight: 800; color: #0F2042; }}
        .kpi-sub {{ font-size: 5.5pt; color: #0284c7; font-weight: 600; }}
        .section {{ margin-bottom: 5px; }}
        .section-header {{ display: flex; align-items: center; justify-content: space-between; background: #f1f5f9; padding: 2px 6px; border-left: 3px solid #0F2042; margin-bottom: 2.5px; }}
        .section-header h3 {{ font-size: 7pt; font-weight: 800; color: #0F2042; text-transform: uppercase; letter-spacing: 0.2px; }}
        .section-ref-folha {{ font-size: 5.8pt; font-weight: 700; color: #0284c7; font-family: 'JetBrains Mono', monospace; }}
        .audit-box {{ background: #f8fafc; border: 1px solid #cbd5e1; padding: 4px 6px; border-radius: 4px; font-size: 6.7pt; color: #1e293b; line-height: 1.25; }}
        ul.scope-list {{ padding-left: 12px; font-size: 6.7pt; color: #334155; line-height: 1.24; }}
        table.mat-table {{ width: 100%; border-collapse: collapse; font-size: 6.5pt; margin-top: 1px; }}
        table.mat-table th {{ background: #0F2042; color: #fff; text-align: left; padding: 3px 5px; font-size: 5.8pt; text-transform: uppercase; font-weight: 700; }}
        .strategy-box {{ background: #eff6ff; border: 1px solid #bfdbfe; padding: 4px 6px; border-radius: 4px; font-size: 6.7pt; color: #1e40af; line-height: 1.25; }}
        .footer {{ border-top: 1px solid #e2e8f0; padding-top: 2.5px; margin-top: 4px; display: flex; justify-content: space-between; font-size: 5.5pt; color: #94a3b8; }}
    </style>
</head>
<body>
    <div class="header">
        <div class="brand">
            <div class="logo-box">P</div>
            <div class="brand-text">
                <h1>PROSPECT-ON</h1>
                <p>Auditoria Forense Real sobre Documentos Oficiais PNCP</p>
            </div>
        </div>
        <div class="badge-doc">
            <span>DOSSIÊ REAL #{d['cod']}</span>
            <strong>{d['pncp']}</strong>
        </div>
    </div>

    <div class="banner-prazo">
        <div>
            <span class="prazo-label">⏰ DATA DA SESSÃO / PRAZO FINAL DE PROPOSTAS:</span>
            <span class="prazo-valor">{d['data_sessao']}</span>
            <span class="prazo-ref-folha">↳ {d['data_sessao_citacao']}</span>
        </div>
        <div class="badge-distancia-topo">
            <span>📍 DISTÂNCIA DE AVANHANDAVA</span>
            <strong>{d['distancia_avanhandava']}</strong>
        </div>
    </div>

    <div class="title-block">
        <h2>{d['cod']} - {d['cidade'].upper()}: {d['unidade'].upper()}</h2>
        <p><strong>Órgão:</strong> {d['orgao']} | <strong>Modalidade:</strong> {d['modalidade']} | <strong>Portal:</strong> {d['portal']}</p>
        <p><strong>Objeto Oficial:</strong> {d['objeto']}. <span style="color:#0284c7; font-weight:600;">[{d['objeto_citacao']}]</span></p>
        <p><strong>Logística:</strong> {d['tempo_deslocamento']}</p>
    </div>

    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-label">Valor Estimado Oficial</div>
            <div class="kpi-val">R$ {d['valor']:,.2f}</div>
            <div class="kpi-sub">Orçamento PNCP</div>
        </div>
        <div class="kpi-card" style="border-left: 3px solid #0284c7;">
            <div class="kpi-label">Distância Avanhandava</div>
            <div class="kpi-val" style="color: #0284c7;">{d['distancia_avanhandava']}</div>
            <div class="kpi-sub">{d['tempo_deslocamento'].split(' ')[0]} de rota</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Exigência CREA / CAT</div>
            <div class="kpi-val" style="color: {d['crea_color']}; font-size: 7.4pt;">{d['crea_badge']}</div>
            <div class="kpi-sub">Auditado no Edital</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Status Atestado</div>
            <div class="kpi-val" style="color: {d['crea_color']}; font-size: 7.2pt;">{d['status_atestado']}</div>
            <div class="kpi-sub">Base Forte / DELVA</div>
        </div>
    </div>

    <div class="section">
        <div class="section-header">
            <h3>01. Auditoria de Habilitação & Qualificação Técnica (Dados Reais do Edital)</h3>
            <span class="section-ref-folha">{d['atestado_citacao']}</span>
        </div>
        <div class="audit-box">
            <strong>Veredicto: {d['auditoria_veredito']}</strong><br>
            • <strong>CREA / CAU / CAT:</strong> {d['exige_crea']} [{d['crea_citacao']}].<br>
            • <strong>Análise Técnica:</strong> {d['auditoria_motivo']}
        </div>
    </div>

    <div class="section">
        <div class="section-header">
            <h3>02. Escopo Real Extraído dos Anexos Oficiais</h3>
            <span class="section-ref-folha">Fonte: Edital_e_Anexos_Oficiais</span>
        </div>
        <ul class="scope-list">{escopo_items}</ul>
    </div>

    <div class="section">
        <div class="section-header">
            <h3>03. Itens de Pintura & Orçamento Oficial (Documentos Originais)</h3>
            <span class="section-ref-folha">Fonte: Planilha / TR Oficial</span>
        </div>
        <table class="mat-table">
            <thead>
                <tr>
                    <th style="width: 44%;">Item / Especificação Oficial</th>
                    <th style="width: 18%; text-align: center;">Quantidade</th>
                    <th style="width: 38%;">Arquivo e Página Oficial</th>
                </tr>
            </thead>
            <tbody>{mat_rows}</tbody>
        </table>
    </div>

    <div class="section">
        <div class="section-header">
            <h3>04. Sinergia Logística & Observações Estratégicas</h3>
            <span class="section-ref-folha">Avanhandava: {d['distancia_avanhandava']}</span>
        </div>
        <div class="strategy-box">
            <strong>Logística:</strong> {d['sinergia_logistica']}<br>
            <strong>Parecer:</strong> {d['estrategia']}
        </div>
    </div>

    <div class="footer">
        <div>Prospect-On • Auditoria Forense 100% Real com Citação de Documentos Oficiais do PNCP</div>
        <div>Uso Exclusivo • Base Forte Engenharia</div>
    </div>
</body>
</html>"""

print("Gerando os 5 Dossiês Executivos Reais (MD e PDF)...")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    for d in dossiers:
        f_dir = os.path.join(dest_root, d["folder"])
        os.makedirs(f_dir, exist_ok=True)

        md_path = os.path.join(f_dir, "01_Dossie_Executivo_Prospect_On.md")
        with open(md_path, "w", encoding="utf-8") as mf:
            mf.write(render_md(d))

        pdf_name = f"01_Dossie_{d['cod']}_{d['cidade'].split('/')[0].strip().replace(' ', '_')}.pdf"
        pdf_path = os.path.join(f_dir, pdf_name)
        temp_html = os.path.join(f_dir, "temp_dossie.html")
        with open(temp_html, "w", encoding="utf-8") as tf:
            tf.write(render_dossier_html(d))

        page.goto("file:///" + temp_html.replace(os.sep, "/"))
        page.pdf(path=pdf_path, format="A4", print_background=True, margin={"top": "0mm", "bottom": "0mm", "left": "0mm", "right": "0mm"})
        
        if os.path.exists(temp_html):
            os.remove(temp_html)
        
        reader = pypdf.PdfReader(pdf_path)
        print(f" -> Dossiê #{d['cod']}: {pdf_name} ({len(reader.pages)} pág A4)")

    browser.close()

print("Concluído com sucesso!")
