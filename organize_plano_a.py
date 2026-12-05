# -*- coding: utf-8 -*-
"""
Organiza o PLANO A:
Coloca as 5 obras comprovadamente auditadas (100% com editais e anexos reais na íntegra)
como as 5 primeiras:
1. FCCR Cine Santana
2. Prefeitura de Pradópolis (com todas as plantas, RRT, memorial assinado, planilha assinada, ETP)
3. Câmara de Rio Grande da Serra (Edital 141 folhas com TR, ETP e Planilha)
4. Prefeitura de Colina (TR 22 folhas, Memorial 6 folhas, Planilha oficial)
5. UNESP Sorocaba (TR 13 folhas, Memorial, Planilha C, ETP)

E organiza as 15 novas obras em seguida para execução do PLANO B.
"""

import json
import os

with open('dados_20_obras.json', 'r', encoding='utf-8') as f:
    obras = json.load(f)

# Separar as 5 obras originais
obras_originais_map = {}
obras_novas = []

for o in obras:
    pid = o.get('id', '')
    if pid in ['fccr-cine-santana', 'prefeitura-pradopolis', 'camara-rio-grande-da-serra', 'prefeitura-colina', 'unesp-sorocaba']:
        obras_originais_map[pid] = o
    else:
        obras_novas.append(o)

# Montar as 5 originais com a documentação real completa
o1 = obras_originais_map['fccr-cine-santana']
o1['num'] = '01'

o2 = obras_originais_map['prefeitura-pradopolis']
o2['num'] = '02'
o2['documentos'] = [
    { "nome": "Edital Oficial da Concorrência 032/2026 (77 Páginas)", "tipo": "Edital", "arquivo": "02_OFICIAL_01_EDITAL_032-2026_-_REFORMA_ZAIRA.pdf" },
    { "nome": "Termo de Referência (TR Oficial Assinado)", "tipo": "TR", "arquivo": "TR_Reforma_Pintura_Creche_Zaira_Ometto.pdf" },
    { "nome": "Estudo Técnico Preliminar (ETP Oficial)", "tipo": "ETP", "arquivo": "ETP_Reforma_Pintura_Creche_Zaira_Ometto.pdf" },
    { "nome": "Memorial Descritivo Oficial Assinado", "tipo": "Memorial", "arquivo": "Memorial_reforma_creche_zaira_ometto_assinado.pdf" },
    { "nome": "Planilha Orçamentária Oficial (BDI 21% - R$ 361.955,51)", "tipo": "Planilha", "arquivo": "PLANILHA PINTURA CRECHE ZAIRA.pdf" },
    { "nome": "Cronograma Físico-Financeiro Oficial Assinado", "tipo": "Cronograma", "arquivo": "Cronograma_Fisico-Financeiro_-_Obras_OFICIAL_assinado (1).pdf" },
    { "nome": "Planta e Projeto de Implantação Arquitetônica", "tipo": "Projeto", "arquivo": "projeto IMPLANTAÇÃO -Model.pdf" },
    { "nome": "Projeto Executivo de Pintura 01", "tipo": "Projeto", "arquivo": "PROJETO PINTURA CRECHE ZAIRA OMETTO 01.pdf" },
    { "nome": "Projeto Executivo de Pintura 02", "tipo": "Projeto", "arquivo": "Projeto Pintura Zaira Ometto 02.pdf" },
    { "nome": "RRT - Registro de Responsabilidade Técnica", "tipo": "Outro", "arquivo": "rrt.pdf" },
    { "nome": "Dossiê Executivo Completo Base Forte", "tipo": "Dossie", "arquivo": "03_Dossie_Completo_Base_Forte.pdf" }
]

o3 = obras_originais_map['camara-rio-grande-da-serra']
o3['num'] = '03'
o3['documentos'] = [
    { "nome": "Edital Completo Oficial PE 003/2026 (141 Páginas)", "tipo": "Edital", "arquivo": "02_OFICIAL_01_EDITAL_IMPERMEABILITAO_E_PINTURA.pdf" },
    { "nome": "Termo de Referência Integrado (Fls. 56 a 72 do Edital)", "tipo": "TR", "arquivo": "02_OFICIAL_01_EDITAL_IMPERMEABILITAO_E_PINTURA.pdf" },
    { "nome": "Estudo Técnico Preliminar - ETP (Fls. 73 a 92 do Edital)", "tipo": "ETP", "arquivo": "02_OFICIAL_01_EDITAL_IMPERMEABILITAO_E_PINTURA.pdf" },
    { "nome": "Memorial Descritivo e Especificações (Fls. 93 a 96)", "tipo": "Memorial", "arquivo": "02_OFICIAL_01_EDITAL_IMPERMEABILITAO_E_PINTURA.pdf" },
    { "nome": "Planilha Orçamentária Oficial (Fls. 97 a 98)", "tipo": "Planilha", "arquivo": "02_OFICIAL_01_EDITAL_IMPERMEABILITAO_E_PINTURA.pdf" },
    { "nome": "Dossiê Executivo Completo Base Forte", "tipo": "Dossie", "arquivo": "03_Dossie_Completo_Base_Forte.pdf" }
]

o4 = obras_originais_map['prefeitura-colina']
o4['num'] = '04'
o4['documentos'] = [
    { "nome": "Edital Oficial PE 057/2026", "tipo": "Edital", "arquivo": "02_OFICIAL_01_Edital_do_Prego_Eletrnico_n_0572026.pdf" },
    { "nome": "Termo de Referência da Secretaria de Infraestrutura (22 Fls)", "tipo": "TR", "arquivo": "[3]-0353368_Termo.pdf" },
    { "nome": "Estudo Técnico Preliminar (ETP)", "tipo": "ETP", "arquivo": "[1]-0353336_Estudo.pdf" },
    { "nome": "Memorial Descritivo de Reforma e Pintura da USF (6 Fls)", "tipo": "Memorial", "arquivo": "[4]-0353383_Memorial.pdf" },
    { "nome": "Planilha Orçamentária Oficial (R$ 100.000,00 - BDI 23%)", "tipo": "Planilha", "arquivo": "[5]-0353385_Planilha.pdf" },
    { "nome": "Cronograma Físico-Financeiro da Obra", "tipo": "Cronograma", "arquivo": "[6]-0353390_Cronograma.pdf" },
    { "nome": "Projetos Arquitetônicos da Unidade de Saúde", "tipo": "Projeto", "arquivo": "[8]-0353409_Projeto.pdf" },
    { "nome": "Dossiê Executivo Completo Base Forte", "tipo": "Dossie", "arquivo": "03_Dossie_Completo_Base_Forte.pdf" }
]

o5 = obras_originais_map['unesp-sorocaba']
o5['num'] = '05'
o5['documentos'] = [
    { "nome": "Edital Oficial Pregão Eletrônico nº 02/2026 (Lei 14.133)", "tipo": "Edital", "arquivo": "02_OFICIAL_03_modelo_edital_pregao_lei_14133_ESP_02_07_26 (2).pdf" },
    { "nome": "Termo de Referência da UNESP (13 Fls)", "tipo": "TR", "arquivo": "02_OFICIAL_04_tr_licitacao_servicos_sem_mo_lei_14133_ESP_07_01_2026 - pintura predial (1).pdf" },
    { "nome": "Memorial Descritivo Oficial da Obra", "tipo": "Memorial", "arquivo": "02_OFICIAL_05_Memorial descritivo - pintura predial.pdf" },
    { "nome": "Estudo Técnico Preliminar - ETP da UNESP", "tipo": "ETP", "arquivo": "02_OFICIAL_11_ETP C 102326_000007_2026 (3).pdf" },
    { "nome": "Planilha Orçamentária Oficial C (13/11/2026 - BDI 19,5%)", "tipo": "Planilha", "arquivo": "02_OFICIAL_13_PLANILHA ORCAMENTARIA C - versao 13-11-2026.pdf" },
    { "nome": "Composição Detalhada do BDI UNESP (19,5%)", "tipo": "Outro", "arquivo": "02_OFICIAL_02_DETALHAMENTO BDI 23 UNESP (1) (1).pdf" },
    { "nome": "Dossiê Executivo Completo Base Forte", "tipo": "Dossie", "arquivo": "03_Dossie_Completo_Base_Forte.pdf" }
]

# Atualizar documentos das 15 novas (sem arquivos sintéticos deletados)
for n in obras_novas:
    n['documentos'] = [
        { "nome": "Dossiê Estratégico Base Forte", "tipo": "Dossie", "arquivo": "03_Dossie_Completo_Base_Forte.pdf" },
        { "nome": "Manifesto da Oportunidade", "tipo": "Outro", "arquivo": "01_Manifesto_Oportunidade.md" }
    ]

# Lista final com as 5 primeiras no topo absoluto
lista_final = [o1, o2, o3, o4, o5] + obras_novas

with open('dados_20_obras.json', 'w', encoding='utf-8') as f:
    json.dump(lista_final, f, ensure_ascii=False, indent=2)

print("dados_20_obras.json reorganizado com sucesso com as 5 obras no topo e Pradópolis na posição 02!")
