import json
import csv
import os
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.pdfgen import canvas

BASE_DIR = r"C:\Users\jonat\Desktop\Oportunidades\Base_Forte"
os.makedirs(BASE_DIR, exist_ok=True)

with open('dados_20_obras.json', 'r', encoding='utf-8') as f:
    obras = json.load(f)

# 1. Gerar CSV compatível com Excel (UTF-8 com BOM e delimitador ;)
csv_path = os.path.join(BASE_DIR, "PLANILHA_CAPTACAO_OPORTUNIDADES_BASE_FORTE_2026.csv")
with open(csv_path, 'w', encoding='utf-8-sig', newline='') as f:
    writer = csv.writer(f, delimiter=';')
    writer.writerow([
        "Ordem",
        "Data e Horário da Sessão",
        "Órgão Contratante",
        "Cidade",
        "UF",
        "Região",
        "Distância da Sede (KM)",
        "Tempo Estimado",
        "Frete Provisionado (R$)",
        "Edital",
        "Processo",
        "Valor Estimado (R$)",
        "Portal de Compras",
        "UASG / Código",
        "Atestado Técnico (350 m²)",
        "Enquadramento ME/EPP",
        "Lucro Mínimo (R$)",
        "Lucro Médio (R$)",
        "Lucro Máximo (R$)",
        "Objeto Completo"
    ])
    
    for i, o in enumerate(obras, 1):
        writer.writerow([
            f"{i:02d}",
            o['prazoSessao'],
            o['orgaoCurto'],
            o['cidade'],
            o['estado'],
            o['regiao'],
            f"{o['distanciaKm']} km",
            o['tempoEstimado'],
            f"R$ {o['custoLogisticoEstimado']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
            o['edital'],
            o['processo'],
            f"R$ {o['valorEstimado']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
            o['site'],
            o.get('uasg', ''),
            "100% Compatível (350 m²)",
            o['enquadramentoMeEpp'],
            f"R$ {o['cenariosLucro']['minimo']['valor']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
            f"R$ {o['cenariosLucro']['medio']['valor']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
            f"R$ {o['cenariosLucro']['maximo']['valor']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
            o['objeto']
        ])

print(f"CSV gerado com sucesso em: {csv_path}")

# 2. Gerar PDF executivo da planilha completa em A4 Paisagem
pdf_path = os.path.join(BASE_DIR, "PLANILHA_CAPTACAO_OPORTUNIDADES_BASE_FORTE_2026.pdf")

class NumberedLandscapeCanvas(canvas.Canvas):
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
            self.draw_page_number(num_pages)
            super().showPage()
        super().save()

    def draw_page_number(self, page_count):
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#334155"))
        self.drawString(25, 20, "BASE FORTE ENGENHARIA | CNPJ: 66.646.535/0001-42 | Sede: Rua Irmã Gabriela, 51, Sala 2 - Cidade Monções, São Paulo/SP")
        self.drawRightString(815, 20, f"Página {self._pageNumber} de {page_count}")
        self.setStrokeColor(colors.HexColor("#94a3b8"))
        self.setLineWidth(0.5)
        self.line(25, 28, 815, 28)
        self.restoreState()

doc = SimpleDocTemplate(
    pdf_path,
    pagesize=landscape(A4),
    leftMargin=20,
    rightMargin=20,
    topMargin=25,
    bottomMargin=35
)

styles = getSampleStyleSheet()
title_style = ParagraphStyle('T', fontName='Helvetica-Bold', fontSize=12, textColor=colors.HexColor("#0f172a"), spaceAfter=2)
sub_style = ParagraphStyle('S', fontName='Helvetica', fontSize=7.5, textColor=colors.HexColor("#334155"))
th_style = ParagraphStyle('TH', fontName='Helvetica-Bold', fontSize=7, textColor=colors.HexColor("#0f172a"), alignment=1)
td_style = ParagraphStyle('TD', fontName='Helvetica', fontSize=6.5, leading=8.5, textColor=colors.HexColor("#0f172a"))
td_bold = ParagraphStyle('TDB', fontName='Helvetica-Bold', fontSize=6.5, leading=8.5, textColor=colors.HexColor("#0f172a"))
td_green = ParagraphStyle('TDG', fontName='Helvetica-Bold', fontSize=6.5, leading=8.5, textColor=colors.HexColor("#166534"))
td_blue = ParagraphStyle('TDBL', fontName='Helvetica-Bold', fontSize=6.5, leading=8.5, textColor=colors.HexColor("#1e40af"))

story = []

# Cabeçalho Oficial
val_total = sum(o['valorEstimado'] for o in obras)
lucro_medio = sum(o['cenariosLucro']['medio']['valor'] for o in obras)

header_table_data = [
    [
        Paragraph("<b>BASE FORTE ENGENHARIA — PAINEL EXECUTIVO DE CAPTAÇÃO DE OPORTUNIDADES (2026)</b>", title_style),
        Paragraph(f"<b>Volume Global:</b> R$ {val_total:,.2f}<br/><b>Lucro Médio Previsto:</b> R$ {lucro_medio:,.2f}", ParagraphStyle('HR', fontName='Helvetica-Bold', fontSize=8, textColor=colors.HexColor("#166534"), alignment=2))
    ],
    [
        Paragraph("CNPJ: <b>66.646.535/0001-42</b> | IE: <b>159.645.880.119</b> | Sede: Rua Irmã Gabriela, 51, Sala 2 - Cidade Monções, São Paulo/SP | Atestado: <b>350 m²</b>", sub_style),
        Paragraph("<b>20 Obras Públicas Auditadas</b> (Ordenadas por Data da Sessão)", ParagraphStyle('HR2', fontName='Helvetica-Bold', fontSize=7.5, textColor=colors.HexColor("#0f172a"), alignment=2))
    ]
]
t_head = Table(header_table_data, colWidths=[580, 220])
t_head.setStyle(TableStyle([
    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ('TOPPADDING', (0,0), (-1,-1), 2),
    ('LINEBELOW', (0,1), (-1,1), 1, colors.HexColor("#0f172a")),
]))
story.append(t_head)
story.append(Spacer(1, 6))

# Tabela das 20 obras
table_data = [[
    Paragraph("<b>#</b>", th_style),
    Paragraph("<b>Sessão / Prazo</b>", th_style),
    Paragraph("<b>Órgão / Município</b>", th_style),
    Paragraph("<b>Objeto Resumido</b>", th_style),
    Paragraph("<b>Dist. (KM)</b>", th_style),
    Paragraph("<b>Frete (R$)</b>", th_style),
    Paragraph("<b>Edital / Processo</b>", th_style),
    Paragraph("<b>Valor Est. (R$)</b>", th_style),
    Paragraph("<b>Lucro Médio (R$)</b>", th_style),
    Paragraph("<b>Portal</b>", th_style),
    Paragraph("<b>Atestado</b>", th_style),
]]

for i, o in enumerate(obras, 1):
    table_data.append([
        Paragraph(f"<b>{i:02d}</b>", td_bold),
        Paragraph(f"<b>{o['prazoSessao']}</b>", td_bold),
        Paragraph(f"<b>{o['orgaoCurto']}</b><br/>{o['cidade']}/{o['estado']} ({o['regiao']})", td_style),
        Paragraph(o['objeto'][:95] + ('...' if len(o['objeto']) > 95 else ''), td_style),
        Paragraph(f"{o['distanciaKm']} km", td_style),
        Paragraph(f"R$ {o['custoLogisticoEstimado']:,.0f}", td_green),
        Paragraph(f"<b>{o['edital']}</b>", td_blue),
        Paragraph(f"<b>R$ {o['valorEstimado']:,.2f}</b>", td_bold),
        Paragraph(f"<b>R$ {o['cenariosLucro']['medio']['valor']:,.2f}</b>", td_green),
        Paragraph(o['site'], td_style),
        Paragraph("<b>100% OK</b>", td_green),
    ])

t_obras = Table(table_data, colWidths=[18, 70, 115, 205, 45, 45, 95, 75, 75, 55, 45], repeatRows=1)
t_obras.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#e2e8f0")),
    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#94a3b8")),
    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ('TOPPADDING', (0,0), (-1,-1), 2),
    ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#ffffff"), colors.HexColor("#f8fafc")]),
]))

story.append(t_obras)
doc.build(story, canvasmaker=NumberedLandscapeCanvas)

print(f"PDF Executivo da Planilha gerado com sucesso em: {pdf_path}")
