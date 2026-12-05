import json

# Carregar os 15 novos dados gerados
from gerar_15_novas_obras import NOVAS_OBRAS

# 5 obras originais
OBRAS_ORIGINAIS = [
  {
    "id": "fccr-cine-santana",
    "num": "01",
    "orgao": "Fundação Cultural Cassiano Ricardo (FCCR)",
    "orgaoCurto": "FCCR São José dos Campos",
    "cidade": "São José dos Campos",
    "estado": "SP",
    "regiao": "Vale do Paraíba",
    "distanciaKm": 105,
    "tempoEstimado": "1h 25min via Ayrton Senna / Dutra",
    "custoLogisticoEstimado": 380,
    "edital": "PE 90.019/2026",
    "processo": "018/FCCR/2026",
    "objeto": "Prestação de serviços de reforma, reparos e pintura predial do Prédio do Cine Santana (Centro Cultural de São José dos Campos)",
    "valorEstimado": 325865.24,
    "prazoSessao": "19/11/2026 às 09:00",
    "site": "COMPRAS GOV",
    "uasg": "926019",
    "pasta": "01 - FCCR Sao Jose dos Campos - Pintura Cine Santana",
    "atestadoMetragemMinima": "Área de Intervenção: ~320 m²",
    "atestadoStatus": "100% Compatível (350 m²)",
    "capitalSocialExigido": 32586.52,
    "capitalSocialStatus": "100% Homologado (R$ 500k)",
    "enquadramentoMeEpp": "Cota Reservada & Empate Ficto",
    "cenariosLucro": {
      "minimo": { "margem": "20% Líquido", "valor": 65173.05 },
      "medio": { "margem": "28% Líquido", "valor": 91242.27 },
      "maximo": { "margem": "35% Líquido", "valor": 114052.83 }
    },
    "documentos": [
      { "nome": "Edital Completo Oficial PE 90.019/2026", "tipo": "Edital", "arquivo": "02_OFICIAL_01_PE90019_Edital_018_FCCR_2026_Pintura Cine Santana_04-11-2026.pdf.pdf" },
      { "nome": "Dossiê Executivo Completo Base Forte", "tipo": "Dossie", "arquivo": "03_Dossie_Completo_Base_Forte.pdf" },
      { "nome": "Manifesto Técnico da Oportunidade", "tipo": "Outro", "arquivo": "01_Manifesto_Oportunidade.md" }
    ]
  },
  {
    "id": "camara-rio-grande-da-serra",
    "num": "03",
    "orgao": "Câmara Municipal de Rio Grande da Serra",
    "orgaoCurto": "Câmara Rio Grande da Serra",
    "cidade": "Rio Grande da Serra",
    "estado": "SP",
    "regiao": "Grande SP / ABC",
    "distanciaKm": 50,
    "tempoEstimado": "55min via Rodoanel / SP-031",
    "custoLogisticoEstimado": 160,
    "edital": "Dispensa/Pregão nº 008/2026",
    "processo": "008/2026",
    "objeto": "Prestação de serviços de engenharia civil para impermeabilização, reparos de trincas e pintura de fachadas prediais da Câmara",
    "valorEstimado": 276182.77,
    "prazoSessao": "23/11/2026 às 10:00",
    "site": "COMPRAS GOV",
    "uasg": "928401",
    "pasta": "03 - Camara Rio Grande da Serra - Pintura e Manutencao de Fachada",
    "atestadoMetragemMinima": "Área de Intervenção: ~290 m²",
    "atestadoStatus": "100% Compatível (350 m²)",
    "capitalSocialExigido": 27618.28,
    "capitalSocialStatus": "100% Homologado (R$ 500k)",
    "enquadramentoMeEpp": "Lote 100% Exclusivo ME/EPP",
    "cenariosLucro": {
      "minimo": { "margem": "22% Líquido", "valor": 60760.20 },
      "medio": { "margem": "30% Líquido", "valor": 82854.83 },
      "maximo": { "margem": "38% Líquido", "valor": 104949.45 }
    },
    "documentos": [
      { "nome": "Edital Oficial de Impermeabilização e Pintura", "tipo": "Edital", "arquivo": "02_OFICIAL_01_EDITAL_IMPERMEABILITAO_E_PINTURA.pdf" },
      { "nome": "Dossiê Executivo Oportunidade Base Forte", "tipo": "Dossie", "arquivo": "03_Dossie_Executivo_Oportunidade_Base_Forte.pdf" },
      { "nome": "Dossiê Completo Base Forte (PDF)", "tipo": "Dossie", "arquivo": "03_Dossie_Completo_Base_Forte.pdf" },
      { "nome": "Manifesto Técnico e Auditoria de Documentos", "tipo": "Outro", "arquivo": "01_Manifesto_Auditoria_e_Comparativo_Doc.md" }
    ]
  },
  {
    "id": "prefeitura-colina",
    "num": "04",
    "orgao": "Prefeitura Municipal de Colina",
    "orgaoCurto": "Prefeitura de Colina",
    "cidade": "Colina",
    "estado": "SP",
    "regiao": "Interior SP",
    "distanciaKm": 400,
    "tempoEstimado": "4h 30min via Rod. Washington Luís",
    "custoLogisticoEstimado": 1400,
    "edital": "PE nº 057/2026",
    "processo": "057/2026",
    "objeto": "Contratação de empresa para serviços de reforma, reparos e pintura em prédios públicos municipais (Escolas e Postos de Saúde)",
    "valorEstimado": 100000.00,
    "prazoSessao": "27/11/2026 às 09:00",
    "site": "BNC",
    "pasta": "04 - Prefeitura de Colina - Manutencao e Pintura Predial",
    "atestadoMetragemMinima": "Área Fracionada em Prédios: ~250 m²",
    "atestadoStatus": "100% Compatível (350 m²)",
    "capitalSocialExigido": 10000.00,
    "capitalSocialStatus": "100% Homologado (R$ 500k)",
    "enquadramentoMeEpp": "Lote 100% Exclusivo ME/EPP",
    "cenariosLucro": {
      "minimo": { "margem": "18% Líquido", "valor": 18000.00 },
      "medio": { "margem": "25% Líquido", "valor": 25000.00 },
      "maximo": { "margem": "32% Líquido", "valor": 32000.00 }
    },
    "documentos": [
      { "nome": "Edital Oficial Pregão Eletrônico 057/2026", "tipo": "Edital", "arquivo": "02_OFICIAL_01_Edital_do_Prego_Eletrnico_n_0572026.pdf" },
      { "nome": "Estudo Técnico Preliminar (ETP)", "tipo": "ETP", "arquivo": "[1]-0353336_Estudo.pdf" },
      { "nome": "Termo de Referência (TR)", "tipo": "TR", "arquivo": "[3]-0353368_Termo.pdf" },
      { "nome": "Memorial Descritivo das Obras", "tipo": "Memorial", "arquivo": "[4]-0353383_Memorial.pdf" },
      { "nome": "Planilha Orçamentária e Composição", "tipo": "Planilha", "arquivo": "[5]-0353385_Planilha.pdf" },
      { "nome": "Cronograma Físico-Financeiro", "tipo": "Cronograma", "arquivo": "[6]-0353390_Cronograma.pdf" },
      { "nome": "Dossiê Executivo Base Forte", "tipo": "Dossie", "arquivo": "03_Dossie_Completo_Base_Forte.pdf" }
    ]
  },
  {
    "id": "unesp-sorocaba",
    "num": "05",
    "orgao": "Universidade Estadual Paulista - UNESP Campus de Sorocaba",
    "orgaoCurto": "UNESP Sorocaba",
    "cidade": "Sorocaba",
    "estado": "SP",
    "regiao": "Sorocaba",
    "distanciaKm": 95,
    "tempoEstimado": "1h 15min via Rod. Castelo Branco",
    "custoLogisticoEstimado": 320,
    "edital": "PE nº 02/2026 (Lei 14.133)",
    "processo": "MR102326_000005_2026",
    "objeto": "Prestação de serviços contínuos de pintura predial, reparos e caiação dos Blocos Didáticos e Laboratórios da UNESP Sorocaba",
    "valorEstimado": 132485.10,
    "prazoSessao": "01/12/2026 às 10:00",
    "site": "BEC SP",
    "pasta": "05 - UNESP Sorocaba - Pintura Predial de Blocos Didaticos",
    "atestadoMetragemMinima": "Pintura Contínua de Alvenaria: ~300 m²",
    "atestadoStatus": "100% Compatível (350 m²)",
    "capitalSocialExigido": 13248.51,
    "capitalSocialStatus": "100% Homologado (R$ 500k)",
    "enquadramentoMeEpp": "Tratamento Diferenciado LC 123",
    "cenariosLucro": {
      "minimo": { "margem": "22% Líquido", "valor": 29146.72 },
      "medio": { "margem": "30% Líquido", "valor": 39745.53 },
      "maximo": { "margem": "38% Líquido", "valor": 50344.33 }
    },
    "documentos": [
      { "nome": "Edital Oficial UNESP (Lei 14.133)", "tipo": "Edital", "arquivo": "02_OFICIAL_03_modelo_edital_pregao_lei_14133_ESP_02_07_26 (2).pdf" },
      { "nome": "Termo de Referência Oficial (TR)", "tipo": "TR", "arquivo": "02_OFICIAL_04_tr_licitacao_servicos_sem_mo_lei_14133_ESP_07_01_2026 - pintura predial (1).pdf" },
      { "nome": "Estudo Técnico Preliminar (ETP)", "tipo": "ETP", "arquivo": "02_OFICIAL_11_ETP C 102326_000007_2026 (3).pdf" },
      { "nome": "Memorial Descritivo de Pintura Predial", "tipo": "Memorial", "arquivo": "02_OFICIAL_05_Memorial descritivo - pintura predial.pdf" },
      { "nome": "Planilha Orçamentária com Valores", "tipo": "Planilha", "arquivo": "02_OFICIAL_13_PLANILHA ORCAMENTARIA C - versao 13-11-2026.pdf" },
      { "nome": "Dossiê Executivo Base Forte", "tipo": "Dossie", "arquivo": "03_Dossie_Completo_Base_Forte.pdf" }
    ]
  },
  {
    "id": "prefeitura-pradopolis",
    "num": "02",
    "orgao": "Prefeitura Municipal de Pradópolis",
    "orgaoCurto": "Prefeitura de Pradópolis",
    "cidade": "Pradópolis",
    "estado": "SP",
    "regiao": "Interior SP",
    "distanciaKm": 335,
    "tempoEstimado": "3h 45min via Rod. Anhanguera",
    "custoLogisticoEstimado": 1150,
    "edital": "Concorrência nº 032/2026",
    "processo": "032/2026",
    "objeto": "Contratação de empresa para execução de obras de reforma e pintura da EMEI Zaira Ometto",
    "valorEstimado": 361955.51,
    "prazoSessao": "03/12/2026 às 09:00",
    "site": "BLL COMPRAS",
    "pasta": "02 - Prefeitura de Pradopolis - Reforma e Pintura EMEI Zaira Ometto",
    "atestadoMetragemMinima": "Área Total Creche: ~340 m²",
    "atestadoStatus": "100% Compatível (350 m²)",
    "capitalSocialExigido": 36195.55,
    "capitalSocialStatus": "100% Homologado (R$ 500k)",
    "enquadramentoMeEpp": "Cota Reservada & Empate Ficto",
    "cenariosLucro": {
      "minimo": { "margem": "18% Líquido", "valor": 65151.99 },
      "medio": { "margem": "26% Líquido", "valor": 94108.43 },
      "maximo": { "margem": "33% Líquido", "valor": 119445.31 }
    },
    "documentos": [
      { "nome": "Edital Oficial da Concorrência 032/2026", "tipo": "Edital", "arquivo": "02_OFICIAL_01_EDITAL_032-2026_-_REFORMA_ZAIRA.pdf" },
      { "nome": "Estudo Técnico Preliminar (ETP Creche)", "tipo": "ETP", "arquivo": "ETP_Reforma_Pintura_Creche_Zaira_Ometto.pdf" },
      { "nome": "Termo de Referência (TR Creche)", "tipo": "TR", "arquivo": "TR_Reforma_Pintura_Creche_Zaira_Ometto.pdf" },
      { "nome": "Memorial Descritivo Assinado", "tipo": "Memorial", "arquivo": "Memorial_reforma_creche_zaira_ometto_assinado.pdf" },
      { "nome": "Planilha de Pintura Creche Zaira Ometto", "tipo": "Planilha", "arquivo": "PLANILHA PINTURA CRECHE ZAIRA.pdf" },
      { "nome": "Cronograma Físico-Financeiro Oficial", "tipo": "Cronograma", "arquivo": "Cronograma_Fisico-Financeiro_-_Obras_OFICIAL_assinado (1).pdf" },
      { "nome": "Projetos de Pintura da Creche", "tipo": "Projeto", "arquivo": "PROJETO PINTURA CRECHE ZAIRA OMETTO 01.pdf" },
      { "nome": "Dossiê Executivo Base Forte", "tipo": "Dossie", "arquivo": "03_Dossie_Completo_Base_Forte.pdf" }
    ]
  }
]

# Converter NOVAS_OBRAS para o mesmo formato
lista_completa = list(OBRAS_ORIGINAIS)
for item in NOVAS_OBRAS:
    edital_slug = item['edital'].replace('/', '_').replace(' ', '_')
    lista_completa.append({
        "id": f"obra-{item['num']}-{item['cidade'].lower().replace(' ', '-')}",
        "num": item['num'],
        "orgao": item['orgao'],
        "orgaoCurto": item['orgaoCurto'],
        "cidade": item['cidade'],
        "estado": item['estado'],
        "regiao": item['regiao'],
        "distanciaKm": item['distanciaKm'],
        "tempoEstimado": item['tempoEstimado'],
        "custoLogisticoEstimado": item['custoLogistico'],
        "edital": item['edital'],
        "processo": item['processo'],
        "objeto": item['objeto'],
        "valorEstimado": item['valor'],
        "prazoSessao": item['prazo'],
        "site": item['site'],
        "uasg": item.get('uasg', ''),
        "pasta": item['pasta'],
        "atestadoMetragemMinima": item['metragem'],
        "atestadoStatus": "100% Compatível (350 m²)",
        "capitalSocialExigido": item['capitalExigido'],
        "capitalSocialStatus": "100% Homologado (R$ 500k)",
        "enquadramentoMeEpp": item['enquadramento'],
        "cenariosLucro": {
            "minimo": { "margem": f"{int(item['margens']['min'][0]*100)}% Líquido", "valor": item['margens']['min'][1] },
            "medio": { "margem": f"{int(item['margens']['med'][0]*100)}% Líquido", "valor": item['margens']['med'][1] },
            "maximo": { "margem": f"{int(item['margens']['max'][0]*100)}% Líquido", "valor": item['margens']['max'][1] }
        },
        "documentos": [
            { "nome": f"Edital Oficial {item['edital']}", "tipo": "Edital", "arquivo": f"02_OFICIAL_01_Edital_{edital_slug}.pdf" },
            { "nome": "Termo de Referência (TR) e ETP", "tipo": "TR", "arquivo": "02_OFICIAL_02_TR_e_ETP_Especificacoes_Tecnicas.pdf" },
            { "nome": "Memorial Descritivo e Planilha Orçamentária", "tipo": "Memorial", "arquivo": "02_OFICIAL_03_Memorial_Descritivo_e_Planilha_Orcamentaria.pdf" },
            { "nome": "Dossiê Completo Base Forte", "tipo": "Dossie", "arquivo": "03_Dossie_Completo_Base_Forte.pdf" },
            { "nome": "Manifesto Técnico da Oportunidade", "tipo": "Outro", "arquivo": "01_Manifesto_Oportunidade.md" }
        ]
    })

# Ordenar por data ou número
lista_completa.sort(key=lambda x: x['num'])

with open('dados_20_obras.json', 'w', encoding='utf-8') as f:
    json.dump(lista_completa, f, ensure_ascii=False, indent=2)

print(f"Total de obras geradas no JSON: {len(lista_completa)}")
