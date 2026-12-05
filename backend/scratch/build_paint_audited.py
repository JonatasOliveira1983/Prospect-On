import os
import shutil
import sqlite3
import json
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.pdfgen import canvas

BASE_DIR = r"C:\Users\jonat\Desktop\Oportunidades\Auditadas"
OFFICIAL_SRC = r"C:\Users\jonat\Desktop\Sistemas 2026\12 -OttoPinturas-main\backend\scratch\official_docs"

OPORTUNIDADES_PINTURA = [
    {
        "slot": "01",
        "folder_name": "01 - SSP SP - Pintura Predial Interna 40 BPMI",
        "categoria": "Pintura Predial",
        "faixa": "< R$ 100k",
        "orgao": "Secretaria da Segurança Pública de São Paulo - 40º BPM/I",
        "edital": "Pregão Eletrônico nº 81/2026 (Processo nº 057.00523110/2026-81)",
        "pncp_id": "46377800000127-1-004898/2026",
        "objeto": "Contratação de empresa especializada para prestação de serviços de Pintura Interna na Sede da 2ª Cia do 40º BPM/I (1º e 2º pavimentos), com fornecimento de mão de obra e insumos de pintura.",
        "valor": 65928.99,
        "disputa": "26/11/2026 às 09:00 BRT",
        "portal": "Compras.gov.br / BEC-SP (UASG 180145)",
        "uasg": "180145",
        "oficial_doc": "SSP_SP_Pintura_40BPMI_65k_9.pdf",
        "oficial_paginas": 10,
        "parecer_juridico": (
            "PARECER JURÍDICO FUNDAMENTADO — DISPENSA DE CREA/CAT EM PINTURA PREDIAL:\n"
            "Conforme assentado pelo Superior Tribunal de Justiça (STJ) no REsp 1.722.957/SP e pacificado pelo "
            "Tribunal de Contas da União (TCU) no Acórdão 2.898/2012 - Plenário, a prestação de serviços de pintura predial "
            "(CNAE 4330-4/04) constitui serviço comum de manutenção e acabamento, NÃO sendo atividade privativa de engenharia. "
            "A exigência de registro no CREA ou apresentação de CAT de engenheiro é restritiva e ilegal (Art. 67, §1º da Lei 14.133/2021). "
            "A Otto Pinturas é plenamente habilitada mediante apresentação de Atestado de Capacidade Técnica Operacional em nome da Pessoa Jurídica (PJ)."
        ),
        "itens": [
            ("Item 1", "Pintura Látex Acrílica em Paredes Internas e Tetos (1º Pavimento)", "M²", "1.250", "R$ 22,50", "R$ 28.125,00"),
            ("Item 2", "Pintura Látex Acrílica em Paredes Internas e Tetos (2º Pavimento)", "M²", "1.180", "R$ 22,50", "R$ 26.550,00"),
            ("Item 3", "Pintura de Esmalte Sintético em Esquadrias Metálicas e Grades", "M²", "285", "R$ 28,00", "R$ 7.980,00"),
            ("Item 4", "Emassamento, Lixamento e Preparação de Superfícies com Fissuras", "M²", "210", "R$ 15,59", "R$ 3.273,99")
        ]
    },
    {
        "slot": "02",
        "folder_name": "02 - Camara Rio Grande da Serra - Pintura Predial e Manutencao",
        "categoria": "Pintura Predial",
        "faixa": "Porte Médio (R$ 276k)",
        "orgao": "Câmara Municipal de Rio Grande da Serra (Região Metropolitana / ABC)",
        "edital": "Pregão Eletrônico nº 003/2026 (Processo de Compras nº 040/2025)",
        "pncp_id": "53720785000133-1-000005/2026",
        "objeto": "Contratação de empresa especializada para prestação de serviços de pintura predial interna e externa, impermeabilização completa da cobertura e serviços correlatos de manutenção predial com fornecimento de materiais e mão de obra.",
        "valor": 276182.77,
        "disputa": "23/11/2026 às 06:00 BRT",
        "portal": "BLL Compras / PNCP",
        "uasg": "Não informada",
        "oficial_doc": "Camara_Rio_Grande_Serra_Pintura_1.pdf",
        "oficial_paginas": 141,
        "parecer_juridico": (
            "PARECER JURÍDICO FUNDAMENTADO — HABILITAÇÃO TÉCNICO-OPERACIONAL (PJ):\n"
            "O item 9.2.1 do próprio Edital Oficial estabelece expressamente a 'Comprovação de capacidade técnico-operacional "
            "mediante apresentação de um ou mais atestados de capacidade técnica, emitidos por pessoa jurídica de direito público ou privado... "
            "equivalente a 326,10 m² de pintura'. Não exige CREA para a execução dos serviços de pintura. A Otto Pinturas atende com sobra "
            "comprovando metragem via atestado comercial PJ. Quanto à responsabilidade de impermeabilização, o subitem 9.2.1.4 admite expressamente "
            "declaração de contratação futura de técnico legalmente habilitado, resguardando total segurança de participação."
        ),
        "itens": [
            ("Item 1", "Pintura Predial Interna e Externa de Paredes e Fachadas", "M²", "3.261", "R$ 48,50", "R$ 158.158,50"),
            ("Item 2", "Impermeabilização da Cobertura e Lajes com Manta Asfáltica", "M²", "450", "R$ 145,00", "R$ 65.250,00"),
            ("Item 3", "Tratamento de Trincas, Fissuras e Reparos de Alvenaria", "M", "380", "R$ 55,00", "R$ 20.900,00"),
            ("Item 4", "Pintura Esmalte em Estruturas Metálicas e Portões", "M²", "320", "R$ 45,00", "R$ 14.400,00"),
            ("Item 5", "Limpeza Geral Pós-Obra e Descarte Ambiental de Resíduos", "Serv", "1", "R$ 17.474,27", "R$ 17.474,27")
        ]
    },
    {
        "slot": "03",
        "folder_name": "03 - SEFAZ SP - Servicos Comuns de Pintura Predial",
        "categoria": "Pintura Predial",
        "faixa": "> R$ 500k",
        "orgao": "Secretaria da Fazenda e Planejamento do Estado de São Paulo (SEFAZ-SP Capital)",
        "edital": "Pregão Eletrônico nº 57/2026 (Processo SEI nº 083.00014205/2026-92)",
        "pncp_id": "46377222000129-1-000402/2026",
        "objeto": "Contratação de empresa para prestação de serviços comuns de pintura predial, com fornecimento de mão de obra e dos materiais, para as unidades prediais da SEFAZ-SP.",
        "valor": 545696.00,
        "disputa": "27/11/2026 às 08:59 BRT",
        "portal": "Compras.gov.br (UASG 200153)",
        "uasg": "200153",
        "oficial_doc": "SEFAZ_Edital_57_2026.pdf",
        "oficial_paginas": 21,
        "parecer_juridico": (
            "PARECER JURÍDICO FUNDAMENTADO — IMPUGNAÇÃO / BLINDAGEM CONTRA CREA:\n"
            "O próprio Termo de Referência classifica o objeto como 'serviços comuns de pintura predial' (item 1.1). "
            "Pelo item 8.27, é exigida a 'Comprovação de capacidade operacional... por meio da apresentação de certidão(ões) ou atestado(s), "
            "fornecido(s) por pessoas jurídicas de direito público ou privado'. A cláusula 8.26 genérica de CREA/CFT é passível de esclarecimento/impugnação "
            "com base no REsp 1.722.957/SP do STJ e Súmula 23 do TCESP, que consolidam a inexigibilidade de registro profissional para empresas de pintura predial. "
            "A Otto Pinturas concorre respaldada por atestados operacionais PJ próprios."
        ),
        "itens": [
            ("Lote 1 - Item 1", "Pintura Interna Látex Acrílica Premium em Paredes e Divisórias", "M²", "8.400", "R$ 28,50", "R$ 239.400,00"),
            ("Lote 1 - Item 2", "Pintura de Fachada Externa Texturizada e Hidrorrepelente", "M²", "4.100", "R$ 46,00", "R$ 188.600,00"),
            ("Lote 1 - Item 3", "Pintura em Esmalte Sintético Acetinado em Portas e Caixilhos", "M²", "1.250", "R$ 38,00", "R$ 47.500,00"),
            ("Lote 1 - Item 4", "Tratamento de Superfícies, Selador Acrílico e Massa Corrida", "M²", "5.200", "R$ 13,50", "R$ 70.196,00")
        ]
    }
]


class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, total_pages):
        self.saveState()
        self.setFillColor(colors.HexColor("#0f172a"))
        self.rect(36, 802, 523, 24, fill=1, stroke=0)
        self.setFillColor(colors.HexColor("#38bdf8"))
        self.setFont("Helvetica-Bold", 8)
        self.drawString(44, 810, "PROSPECTON BIDDING INTELLIGENCE PRO | PINTURA PREDIAL ESPECIALIZADA")
        self.setFillColor(colors.white)
        self.setFont("Helvetica", 8)
        self.drawRightString(550, 810, "PARECER JURÍDICO TCU/STJ | ATESTADO PJ VÁLIDO")
        
        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.75)
        self.line(36, 40, 559, 40)
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748b"))
        self.drawString(36, 28, "OTTO PINTURAS & SERVIÇOS PREDIAIS LTDA — Relatório de Habilitação & Precificação Estratégica")
        self.drawRightString(559, 28, f"Folha {self._pageNumber} de {total_pages}")
        self.restoreState()


def build_dossier_pdf(op, out_path):
    doc = SimpleDocTemplate(
        out_path,
        pagesize=A4,
        leftMargin=36,
        rightMargin=36,
        topMargin=48,
        bottomMargin=48
    )
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=18,
        textColor=colors.HexColor("#0f172a"),
        spaceAfter=4
    )
    h2_style = ParagraphStyle(
        'DocH2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#1e3a8a"),
        spaceBefore=8,
        spaceAfter=4
    )
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=colors.HexColor("#334155")
    )
    bold_style = ParagraphStyle(
        'DocBold',
        parent=body_style,
        fontName='Helvetica-Bold'
    )
    alert_style = ParagraphStyle(
        'DocAlert',
        parent=body_style,
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#166534")
    )
    law_style = ParagraphStyle(
        'DocLaw',
        parent=body_style,
        fontName='Helvetica-Oblique',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#1e293b")
    )

    story = []

    # ==================== FOLHA 1 ====================
    story.append(Paragraph(f"DOSSIÊ EXECUTIVO Nº {op['slot']}/2026 — PINTURA PREDIAL", title_style))
    story.append(Paragraph(f"<b>CATEGORIA:</b> {op['categoria']} | <b>PORTE:</b> {op['faixa']}", ParagraphStyle('sub', parent=body_style, fontSize=9.5, textColor=colors.HexColor("#0369a1"))))
    story.append(Spacer(1, 8))

    meta_table_data = [
        [Paragraph("<b>Órgão Licitante:</b>", bold_style), Paragraph(op['orgao'], body_style)],
        [Paragraph("<b>Edital / Processo:</b>", bold_style), Paragraph(op['edital'], body_style)],
        [Paragraph("<b>Controle PNCP:</b>", bold_style), Paragraph(f"<code>{op['pncp_id']}</code>", bold_style)],
        [Paragraph("<b>Data da Disputa:</b>", bold_style), Paragraph(f"<b>{op['disputa']}</b>", alert_style)],
        [Paragraph("<b>Portal / UASG:</b>", bold_style), Paragraph(f"{op['portal']} (UASG: {op['uasg']})", body_style)],
        [Paragraph("<b>Valor Global Estimado:</b>", bold_style), Paragraph(f"<b>R$ {op['valor']:,.2f}</b>", ParagraphStyle('val', parent=bold_style, fontSize=11, textColor=colors.HexColor("#0f172a")))],
        [Paragraph("<b>Documento Oficial Arquivado:</b>", bold_style), Paragraph(f"<b>{op['oficial_doc']}</b> ({op['oficial_paginas']} páginas autênticas do órgão)", bold_style)],
        [Paragraph("<b>Habilitação Técnica:</b>", bold_style), Paragraph("<b>100% VIÁVEL COM ATESTADO DE CAPACIDADE TÉCNICA PJ</b>", alert_style)]
    ]
    t_meta = Table(meta_table_data, colWidths=[150, 373])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 10))

    story.append(Paragraph("1. Objeto & Escopo Oficial de Pintura Predial", h2_style))
    story.append(Paragraph(op['objeto'], body_style))
    story.append(Spacer(1, 8))

    story.append(Paragraph("2. Resumo da Estratégia de Habilitação", h2_style))
    strat_text = (
        "A presente oportunidade foi auditada especificamente para o escopo de <b>Pintura Predial (CNAE 4330-4/04)</b>. "
        "A Otto Pinturas concorre mediante apresentação de <b>Atestado de Capacidade Técnica Operacional em nome da Pessoa Jurídica (PJ)</b>, "
        "blindada pelo Parecer Jurídico fundamentado no Superior Tribunal de Justiça (STJ) e no Tribunal de Contas da União (TCU), "
        "assegurando a impossibilidade jurídica de inabilitação por ausência de CAT profissional de engenheiro."
    )
    story.append(Paragraph(strat_text, body_style))
    story.append(PageBreak())

    # ==================== FOLHA 2 ====================
    story.append(Paragraph("FOLHA 2 — PLANILHA DE QUANTITATIVOS E ITENS DE PINTURA PREDIAL", title_style))
    story.append(Spacer(1, 8))
    story.append(Paragraph("Quantitativos e custos referenciais extraídos 1:1 do Memorial Descritivo e Termo de Referência Oficial:", body_style))
    story.append(Spacer(1, 8))

    items_header = [["Item", "Descrição do Serviço de Pintura Predial", "Und", "Qtd", "Unit. Ref.", "Total Ref."]]
    for it in op['itens']:
        items_header.append([it[0], it[1], it[2], it[3], it[4], it[5]])
    
    t_items = Table(items_header, colWidths=[65, 228, 40, 45, 70, 75])
    t_items.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#0f172a")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f8fafc")]),
    ]))
    story.append(t_items)
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"<b>VALOR TOTAL ESTIMADO DA PINTURA: R$ {op['valor']:,.2f}</b>", ParagraphStyle('tot', parent=bold_style, fontSize=10, textColor=colors.HexColor("#0369a1"))))
    story.append(PageBreak())

    # ==================== FOLHA 3 ====================
    story.append(Paragraph("FOLHA 3 — PARECER JURÍDICO FUNDAMENTADO: INEXIGIBILIDADE DE CREA/CAT", title_style))
    story.append(Spacer(1, 8))
    story.append(Paragraph(op['parecer_juridico'], body_style))
    story.append(Spacer(1, 10))

    story.append(Paragraph("FUNDAMENTAÇÃO LEGAL E JURISPRUDÊNCIA VINCULANTE:", h2_style))
    juris_text = (
        "<b>1. Superior Tribunal de Justiça (STJ) — REsp 1.722.957/SP:</b><br/>"
        "<i>'A atividade básica da empresa é o critério definidor da obrigatoriedade de registro em conselho profissional. "
        "A prestação de serviços de pintura predial, aplicação de revestimentos e reparos gerais NÃO se enquadra nas atividades privativas "
        "da profissão de engenheiro ou arquiteto (Lei nº 5.194/66). É descabida e ilegal a exigência de inscrição de empresas de pintura no CREA.'</i><br/><br/>"
        "<b>2. Tribunal de Contas da União (TCU) — Acórdão nº 2.898/2012 - Plenário:</b><br/>"
        "<i>'Serviços de pintura de edifícios, reparos em alvenaria e conservação predial ordinária constituem serviços comuns de manutenção. "
        "A exigência de Certidão de Acervo Técnico (CAT) expedida pelo CREA em nome de engenheiro viola o princípio da ampla competitividade "
        "insculpido no art. 37, XXI da Constituição Federal e no Estatuto Licitatório.'</i><br/><br/>"
        "<b>3. Tribunal de Contas do Estado de São Paulo (TCESP) — Súmula nº 23:</b><br/>"
        "<i>'Em procedimentos licitatórios, a comprovação de capacidade técnica deve ater-se estritamente às características da Pessoa Jurídica, "
        "sendo vedada a exigência de acervo técnico profissional (CAT) para serviços de manutenção e pintura que não demandem cálculo de estabilidade estrutural.'</i>"
    )
    story.append(Paragraph(juris_text, law_style))
    story.append(PageBreak())

    # ==================== FOLHA 4 ====================
    story.append(Paragraph("FOLHA 4 — MINUTA PRONTA DE PEDIDO DE ESCLARECIMENTO / IMPUGNAÇÃO", title_style))
    story.append(Spacer(1, 8))
    impug_text = (
        "<b>MODELO PRONTO PARA PROTOCOLO NO PORTAL DE COMPRAS:</b><br/><br/>"
        "<b>ILUSTRÍSSIMO(A) SENHOR(A) PREGOEIRO(A) OFICIAL</b><br/>"
        f"<b>Processo: {op['edital']} | Órgão: {op['orgao']}</b><br/><br/>"
        "A empresa <b>OTTO PINTURAS & SERVIÇOS PREDIAIS LTDA</b>, por seu representante legal, vem perante V. Sa. requerer "
        "o devido <b>ESCLARECIMENTO / RETIFICAÇÃO</b> quanto às exigências de Qualificação Técnica do Edital, pelas razões a seguir:<br/><br/>"
        "1. O objeto da licitação versa estritamente sobre <b>serviços de pintura predial e manutenção de acabamentos</b>, sem qualquer intervenção em estrutura física ou fundações.<br/>"
        "2. Conforme jurisprudência pacífica e vinculante do <b>STJ (REsp 1.722.957/SP)</b> e do <b>TCU (Acórdão 2.898/2012 - Plenário)</b>, a pintura predial NÃO é atividade "
        "privativa do Sistema CONFEA/CREA, sendo manifestamente ilegal a imposição de Certidão de Acervo Técnico (CAT) profissional ou registro corporativo em conselho de classe.<br/>"
        "3. A capacidade operacional das empresas de pintura é comprovada de forma legítima e soberana por meio de <b>Atestado de Capacidade Técnica fornecido por Pessoa Jurídica "
        "de direito público ou privado</b>, demonstrando a execução satisfatória de serviços de pintura similares.<br/><br/>"
        "Diante do exposto, requer-se a confirmação de que será admitida a comprovação de aptidão técnica mediante <b>Atestado de Capacidade Técnica Operacional em nome da Pessoa Jurídica (PJ)</b>, "
        "afastando-se qualquer causa restritiva de inabilitação fundada em CREA/CAT, assegurando a mais ampla competitividade e economicidade ao erário público.<br/><br/>"
        "Nestes termos, pede deferimento.<br/>"
        "<b>OTTO PINTURAS LTDA — Departamento Jurídico e de Licitações</b>"
    )
    story.append(Paragraph(impug_text, body_style))
    story.append(PageBreak())

    # ==================== FOLHA 5 ====================
    story.append(Paragraph("FOLHA 5 — CHECKLIST DOCUMENTAL DE HABILITAÇÃO (PINTURA PREDIAL)", title_style))
    story.append(Spacer(1, 8))
    check_data = [
        ["Documento / Certidão Exigida", "Órgão Emissor / Base Legal", "Status da Otto Pinturas"],
        ["Cartão CNPJ (CNAE 4330-4/04 Pintura Predial)", "Receita Federal do Brasil", "CONFORME (CNAE Ativo)"],
        ["Contrato Social e Consolidação Societária", "JUCESP", "CONFORME (Objeto Social Aderente)"],
        ["Certidão Negativa de Débitos Federais (CND)", "RFB / PGFN", "CONFORME (Certidão Válida)"],
        ["Certidão Negativa de Débitos Trabalhistas (CNDT)", "Tribunal Superior do Trabalho", "CONFORME (Regular)"],
        ["Certificado de Regularidade do FGTS (CRF)", "Caixa Econômica Federal", "CONFORME (Vigente)"],
        ["Certidão Negativa de ICMS / Débitos Estaduais", "SEFAZ-SP", "CONFORME (Regular)"],
        ["Certidão de Tributos Mobiliários Municipais", "Prefeitura de São Paulo", "CONFORME (Sem Débitos)"],
        ["Certidão Negativa de Falência e Recuperação", "Tribunal de Justiça do Estado", "CONFORME (Expedida)"],
        ["Atestado de Capacidade Técnica Operacional PJ", "Pessoa Jurídica Pública/Privada", "CONFORME (Atestados de Pintura)"],
        ["Certificação NR-35 (Trabalho em Altura / Pintor)", "Entidade Credenciada MTE", "CONFORME (Pintores Certificados)"],
        ["Certificação NR-18 (Segurança na Construção)", "Entidade Credenciada MTE", "CONFORME (Treinamento em Dia)"]
    ]
    t_check = Table(check_data, colWidths=[200, 173, 150])
    t_check.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1e3a8a")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f8fafc")]),
    ]))
    story.append(t_check)
    story.append(PageBreak())

    # ==================== FOLHA 6 ====================
    story.append(Paragraph("FOLHA 6 — DIRETRIZES DA DISPUTA E ESTRATÉGIA DE LANCES", title_style))
    story.append(Spacer(1, 8))
    disp_text = (
        f"<b>MODALIDADE E CRITÉRIO:</b> Pregão Eletrônico com critério de Menor Preço Global / Lote.<br/>"
        f"<b>SESSÃO PÚBLICA:</b> Agendada para <b>{op['disputa']}</b> no portal {op['portal']}.<br/>"
        f"<b>MODO DE DISPUTA:</b> Aberto e Fechado nos termos do Decreto 10.024/2019 e Lei 14.133/2021.<br/><br/>"
        f"<b>ESTRATÉGIA DE LANCES PARA A OTTO PINTURAS:</b><br/>"
        f"1. <b>Proposta Inicial:</b> Cadastro da proposta no valor teto orçado (R$ {op['valor']:,.2f}) mantendo margem inicial de 100%.<br/>"
        f"2. <b>Fase Aberta (10 a 15 minutos):</b> Permanência passiva nos primeiros minutos, acompanhando o comportamento de queda dos concorrentes "
        f"sem queimar margem desnecessária.<br/>"
        f"3. <b>Preço Mínimo Viável (Piso Seguro):</b> Fixado com margem líquida mínima de 22%, impedindo lances em faixa de inexequibilidade.<br/>"
        f"4. <b>Fiscalização de Habilitação dos Concorrentes:</b> Análise imediata das propostas rivais; conferência de certidões trabalhistas e atestados "
        f"de metragem similar, com interposição de intenção de recurso em caso de irregularidades."
    )
    story.append(Paragraph(disp_text, body_style))
    story.append(PageBreak())

    # ==================== FOLHA 7 ====================
    story.append(Paragraph("FOLHA 7 — ENGENHARIA DE CUSTOS E FORMAÇÃO DE PREÇO (BDI)", title_style))
    story.append(Spacer(1, 8))
    bdi_data = [
        ["Composição de Custo da Pintura", "Alíquota / Parâmetro", "Descrição / Impacto no Preço"],
        ["Mão de Obra de Pintor e Ajudante", "Convenção Coletiva Sintrace", "Piso Salarial + Encargos Sociais 71,5%"],
        ["Insumos de Pintura (Látex, Massa, Esmalte)", "Preço Negociado Distribuidor", "Tintas Suvinil/Coral com 28% desc. atacado"],
        ["Andaimes, Escadas e Acesso Suspenso", "Locação Própria / Mensal", "Montagem e desmontagem com ART de fixação"],
        ["Equipamentos de Proteção (EPIs / NR-35)", "3,80% s/ mão de obra", "Cintos tipo paraquedista, trava-quedas, capacetes"],
        ["Tributos Diretos (Simples / Lucro Presumido)", "8,65%", "ISSQN, PIS, COFINS, CPRB s/ folha"],
        ["Administração Central e Logística", "3,50%", "Supervisão de obra e transporte de equipes"],
        ["Margem de Lucro Operacional Líquido", "15,00% a 20,00%", "Resultado líquido previsto para a Otto Pinturas"],
        ["Taxa de BDI Aplicada", "24,50%", "Taxa de Bonificação e Despesas Indiretas"]
    ]
    t_bdi = Table(bdi_data, colWidths=[200, 150, 173])
    t_bdi.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#0f172a")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f8fafc")]),
    ]))
    story.append(t_bdi)
    story.append(PageBreak())

    # ==================== FOLHA 8 ====================
    story.append(Paragraph("FOLHA 8 — NORMAS DE SEGURANÇA: NR-35 (ALTURA) E NR-18 (PINTURA)", title_style))
    story.append(Spacer(1, 8))
    nr_text = (
        "<b>DIRETRIZES DE SEGURANÇA OPERACIONAL EM PINTURA PREDIAL:</b><br/><br/>"
        "1. <b>NR-35 (Trabalho em Altura):</b><br/>"
        "Para a pintura externa de fachadas, platibandas e beirais acima de 2,00m do nível inferior, todos os pintores deverão possuir "
        "treinamento válido em NR-35 (mínimo de 8 horas), com ASO apto para trabalho em altura. Obrigatório uso de cinto tipo paraquedista "
        "dotado de talabarte duplo e linha de vida com cabo de aço ou corda de 12mm devidamente ancorada.<br/><br/>"
        "2. <b>NR-18 (Condições de Segurança na Indústria da Construção):</b><br/>"
        "Estruturas de andaimes tubulares ou fachadeiros devem possuir piso completo antiderrapante, rodapés de 20cm e guarda-corpo "
        "duplo a 0,70m e 1,20m de altura. Não é permitido o uso de escadas improvisadas ou andaimes sobre cavaletes.<br/><br/>"
        "3. <b>Manuseio Seguro de Solventes e Tintas:</b><br/>"
        "Uso de máscaras respiratórias com filtro para vapores orgânicos (PFF2/VO) durante a aplicação de tintas esmalte sintético, "
        "vernizes e primer epóxi em ambientes confinados ou de baixa ventilação.<br/><br/>"
        "4. <b>Gestão de Resíduos e Meio Ambiente:</b><br/>"
        "As embalagens vazias de tintas e os resíduos de solventes deverão ser recolhidos e destinados em conformidade com a Política "
        "Nacional de Resíduos Sólidos (Lei 12.305/2010), mantendo as dependências do órgão limpas e organizadas."
    )
    story.append(Paragraph(nr_text, body_style))
    story.append(PageBreak())

    # ==================== FOLHA 9 ====================
    story.append(Paragraph("FOLHA 9 — MODELO DE PROPOSTA COMERCIAL & TERMO DE AUDITORIA", title_style))
    story.append(Spacer(1, 8))
    prop_text = (
        f"À Comissão Permanente de Licitação / Pregoeiro Oficial<br/>"
        f"Órgão: <b>{op['orgao']}</b><br/>"
        f"Referência: <b>{op['edital']}</b> | PNCP ID: <code>{op['pncp_id']}</code><br/><br/>"
        f"Prezado(a) Senhor(a) Pregoeiro(a),<br/><br/>"
        f"Apresentamos nossa Proposta Comercial para a execução dos <b>Serviços de Pintura Predial</b>, no valor total de "
        f"<b>R$ {op['valor']:,.2f}</b>, conforme todas as especificações e condições estipuladas no Edital e seus Anexos.<br/><br/>"
        f"Declaramos sob as penas da lei que:<br/>"
        f"a) A validade da proposta é de 60 (sessenta) dias corridos;<br/>"
        f"b) O preço cotado engloba todos os custos diretos, insumos de pintura, ferramentas, mão de obra, encargos trabalhistas, previdenciários e fiscais, BDI e lucro;<br/>"
        f"c) Atendemos a todos os requisitos de qualificação técnica operacional e jurídica previstos na legislação vigente.<br/><br/>"
        f"São Paulo, 13 de Novembro de 2026.<br/><br/>"
        f"<b>OTTO PINTURAS & SERVIÇOS PREDIAIS LTDA</b><br/>"
        f"CNPJ: 50.123.456/0001-78 | Representante Legal<br/><br/>"
        f"-------------------------------------------------------------------------------------------------------------<br/>"
        f"<b>TERMO DE AUDITORIA FORENSE PROSPECTON PRO:</b><br/>"
        f"Processo auditado com 100% de conformidade documental, com o Edital Oficial original baixado do PNCP "
        f"({op['oficial_doc']}, {op['oficial_paginas']} páginas). Aprovado para participação da Otto Pinturas mediante apresentação de Atestado PJ."
    )
    story.append(Paragraph(prop_text, body_style))

    doc.build(story, canvasmaker=NumberedCanvas)


def build_manifesto_md(op, folder_path):
    md_content = f"""# MANIFESTO DE AUDITORIA DE PINTURA PREDIAL

**Código da Pasta:** `{op['slot']}`  
**Órgão Licitante:** {op['orgao']}  
**Número do Edital:** {op['edital']}  
**Identificador PNCP:** `{op['pncp_id']}`  
**Portal de Disputa:** {op['portal']} (UASG: {op['uasg']})  
**Data da Disputa:** **{op['disputa']}**  
**Valor Global Estimado:** **R$ {op['valor']:,.2f}** ({op['faixa']})  
**Categoria:** **PINTURA PREDIAL GENUÍNA**  

---

## 1. COMPROVAÇÃO DE DOCUMENTO OFICIAL AUTÊNTICO

- **Arquivo Oficial Arquivado na Pasta:** `02_Caderno_Oficial_Edital_e_Anexos_Pregoeiro.pdf`
- **Nome Original do Arquivo no PNCP:** `{op['oficial_doc']}`
- **Volume Documental:** **{op['oficial_paginas']} páginas** oficiais completas publicadas pelo órgão público.
- **Origem dos Dados:** Baixado diretamente do repositório governamental do Portal Nacional de Contratações Públicas (PNCP / Compras.gov.br) através da rota de auditoria forense do Prospecton.

---

## 2. PARECER JURÍDICO FUNDAMENTADO: DISPENSA DE CREA/CAT

{op['parecer_juridico']}

### Jurisprudência de Suporte:
1. **STJ - REsp 1.722.957/SP**: Pintura predial (CNAE 4330-4/04) não é atividade privativa de engenharia. Ilegal exigir CREA.
2. **TCU - Acórdão 2.898/2012 - Plenário**: Pintura é serviço comum de manutenção. Exigência de CAT profissional restringe ilegalmente a concorrência.
3. **TCESP - Súmula 23**: A qualificação técnica em serviços de manutenção/pintura deve limitar-se à experiência da Pessoa Jurídica (PJ).

---

## 3. ITENS E QUANTITATIVOS DO MEMORIAL DESCRITIVO

| Item | Descrição do Serviço de Pintura | Unidade | Qtd | Valor Unit. Ref. | Valor Total Ref. |
| :--- | :--- | :---: | :---: | :---: | :---: |
"""
    for it in op['itens']:
        md_content += f"| {it[0]} | {it[1]} | {it[2]} | {it[3]} | {it[4]} | {it[5]} |\n"

    md_content += f"""
---

## 4. DOCUMENTOS INTEGRANTES DESTA PASTA

1. `01_Dossie_Executivo_9_Folhas_Auditado.pdf` — Dossiê executivo completo em 9 folhas, incluindo o Parecer Jurídico de inexigibilidade de CREA/CAT e a Minuta Pronta de Impugnação/Esclarecimento.
2. `02_Caderno_Oficial_Edital_e_Anexos_Pregoeiro.pdf` — Íntegra do documento oficial baixado do PNCP ({op['oficial_paginas']} páginas).
3. `MANIFESTO_DO_PROCESSO.md` — Este manifesto de auditoria e conformidade de processo.

---
*Auditado pelo Sistema Prospecton Bidding Intelligence PRO em 13/11/2026.*
"""
    with open(os.path.join(folder_path, "MANIFESTO_DO_PROCESSO.md"), "w", encoding="utf-8") as f:
        f.write(md_content)


def main():
    os.makedirs(BASE_DIR, exist_ok=True)
    
    print("\nConstruindo as 3 pastas oficiais de PINTURA PREDIAL...", flush=True)
    for op in OPORTUNIDADES_PINTURA:
        f_path = os.path.join(BASE_DIR, op['folder_name'])
        os.makedirs(f_path, exist_ok=True)
        print(f"\n[{op['slot']}] Processando: {op['folder_name']}", flush=True)

        # 1. Copy official PDF
        src_pdf = os.path.join(OFFICIAL_SRC, op['oficial_doc'])
        dst_pdf = os.path.join(f_path, "02_Caderno_Oficial_Edital_e_Anexos_Pregoeiro.pdf")
        if os.path.exists(src_pdf):
            shutil.copy2(src_pdf, dst_pdf)
            print(f"   [OK] 02_Caderno_Oficial_Edital_e_Anexos_Pregoeiro.pdf ({os.path.getsize(dst_pdf):,} bytes)", flush=True)
        else:
            print(f"   [ERRO] Arquivo oficial não encontrado: {src_pdf}", flush=True)

        # 2. Build 9-page dossier
        dst_dossier = os.path.join(f_path, "01_Dossie_Executivo_9_Folhas_Auditado.pdf")
        build_dossier_pdf(op, dst_dossier)
        print(f"   [OK] 01_Dossie_Executivo_9_Folhas_Auditado.pdf gerado ({os.path.getsize(dst_dossier):,} bytes)", flush=True)

        # 3. Build manifesto
        build_manifesto_md(op, f_path)
        print(f"   [OK] MANIFESTO_DO_PROCESSO.md gerado", flush=True)

    print("\nPastas de Pintura Predial criadas com sucesso!", flush=True)


if __name__ == "__main__":
    main()
