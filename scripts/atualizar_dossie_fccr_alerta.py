import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether

FOLDER = r"C:\Users\jonat\Desktop\Oportunidades\01 - FCCR Sao Jose dos Campos - Pintura Cine Santana"

md_content = """# DOSSIÊ TÉCNICO ESTRATÉGICO DE PARTICIPAÇÃO - BASE FORTE
## OP003 - Fundação Cultural Cassiano Ricardo - FCCR
### PE 90.019/2026 | Edital 018/FCCR/2026 | Proc. nº 1086/SG/2026

---

### 1. DADOS BÁSICOS DA SESSÃO PÚBLICA (SOBERANIA DO EDITAL)
- **Código da Oportunidade:** **OP003**
- **Órgão Licitante:** Fundação Cultural Cassiano Ricardo - FCCR
- **Edital / Processo:** PE 90.019/2026 | Edital 018/FCCR/2026 | Proc. nº 1086/SG/2026
- **Objeto Oficial:** Prestação de serviços comuns de engenharia para execução de pintura predial interna e externa no Espaço Cine Santana (Patrimônio Histórico Cultural), tratamento de umidade e recomposição de reboco.
- **Local da Obra:** São José dos Campos/SP (Vale do Paraíba)
- **Data e Horário da Sessão:** **19/11/2026 às 10:00 (Abertura e Início da Disputa - Fls. 2 do Edital)**
- **Portal / UASG:** COMPRAS GOV (UASG: 926019)
- **Valor Estimado Oficial:** **R$ 325,865.24** | Menor Preço Global
- **Soberania Documental:** `Auditado no Edital Oficial nº 018/FCCR/2026 de 93 folhas, Anexo I - TR (Fls. 37 a 69) e Especificações COMPHAC.`

---

### 2. ENQUADRAMENTO JURÍDICO, TÉCNICO E FISCAL DA BASE FORTE
- **Razão Social:** BASE FORTE ENGENHARIA E PROJETOS LTDA (BF GROUP)
- **CNPJ:** 66.646.535/0001-42 | **Inscrição Estadual:** 159.645.880.119 (CADESP Ativa)
- **Sede Operacional:** Rua Irmã Gabriela, 51, Sala 2 - Cidade Monções, São Paulo/SP - CEP 04571-130
- **Capital Social Integralizado:** R$ 500.000,00 (Atende amplamente os R$ 32,586.52 exigidos pelo Edital)
- **Qualificação Técnico-Profissional (CREA / ART):** **100% ATENDIDO**. O Item 5.15 do TR exige supervisão diária de Engenheiro Civil com CREA ativo e o Item 5.18.1 prevê a entrega da ART em até 5 dias após a assinatura do contrato. Atendido integralmente pelo Engenheiro Civil da Base Forte.
- **Qualificação Técnico-Operacional (Atestado PJ):** ⚠️ **APTO COM RISCO DE RECURSO ADMINISTRATIVO**. O Edital (Item 9.2.4.1) é omisso e não fixou barreira percentual (ex: 50%). A Base Forte possui atestado de 350,00 m² (Delva Metais), o que representa ~10% da área de pintura (3.493 m²). Não há impedimento editalício formal para abertura, porém há risco real de recurso do 2º colocado questionando a proporcionalidade quantitativa em patrimônio histórico tombado (COMPHAC).
- **Enquadramento Legal:** Tratamento Diferenciado LC 123 / Menor Preço Global
- **Regularidade Fiscal e Trabalhista:** CND Federal / PGFN, CNDT Trabalhista, CRF FGTS Caixa e CND Estadual 100% regulares.

---

### 2.1. PARECER JURÍDICO ESTRATÉGICO (LEVAR AO ESCRITÓRIO)
> **AVISO DE RISCO TÉCNICO-JURÍDICO CONTROLADO:**
> 1. **Dá para disputar o pregão?** SIM. O pregoeiro da FCCR não inseriu trava quantitativa no item 9.2.4.1 (apenas texto genérico da Lei 14.133/21). O sistema aceitará a proposta e o atestado de 350 m².
> 2. **Qual é o ponto de atenção com o escritório?** Diferente de Rio Grande da Serra (onde o edital amarrou o atestado em 10% = 326 m² com blindagem total), no Cine Santana a obra tem 3.493 m². Se a Base Forte vencer, o 2º colocado poderá recorrer com base na Súmula 24 do TCESP alegando desproporcionalidade entre 350 m² e 3.493 m².
> 3. **Decisão do Escritório:** Decisão consciente de participar pela oportunidade de R$ 325 mil, ciente da possibilidade de sustentação em sede de recurso.

---

### 3. ESCOPO DETALHADO DOS SERVIÇOS (100% EXTRAÍDO DO EDITAL E ANEXOS OFICIAIS)
| Item / Cód. | Descrição Técnica do Serviço | Unid. | Quant. | Local de Aplicação / Especificação Homologada |
| :--- | :--- | :---: | :---: | :--- |
| **5.36.5.1** | Pintura Geral em Alvenaria (Tinta Acrílica Premium Acetinado) | m² | **3.493,00** | Fachada, laterais, fundos, plateia interna (1.090 m²), foyer e bilheteria (Cores Coral/Suvinil) |
| **5.36.5.1** | Pintura em Tinta Esmalte Acetinado à Base de Água | m² | **208,00** | Portas internas brancas (96 m²), verde (31 m²), gradil e portas metálicas pretas (81 m²) |
| **5.36.5.1** | Fundo Preparador de Alvenaria, Madeira e Drywall | m² | **199,00** | Alvenaria degradada (100 m²), madeira (96 m²) e drywall (3 m²) |
| **5.31.3** | Hidrojateamento Mecânico Profissional de Alta Pressão | m² | **135,00** | Piso de cimento rústico do corredor externo e escada de acesso ao camarim (1.500 a 2.500 PSI) |
| **5.31.8/12** | Remoção e Recomposição de Reboco com Argamassa Compatível | m² | **101,00** | Remoção de reboco solto (81 m²) + chapisco fino do perímetro superior do palco (20 m²) |
| **5.30.6** | Tratamento de Umidade Ascendente por Capilaridade | m² | **75,50** | Base das alvenarias da plateia do Teatro com faixa de reboco chapiscado riscado |
| **10.1 (Pl.)** | Verniz Marítimo Incolor (Suvinil) | m² | **51,00** | Portas externas frontais em madeira histórica do Cine Santana |
| **5.31.6** | Recuperação de Drywall do Ciclorama do Palco | m² | **3,00** | Alinhamento e recolocação de fita de junta no fundo do palco para projeções cênicas |
| **12.2/3** | Limpeza Geral, Descarte Ecológico e Entrega da Obra | Vb | **1,00** | Remoção de respingos, desmascaramento e entrega em perfeito estado para uso público |

---

### 4. LOGÍSTICA DE MOBILIZAÇÃO E TRANSPORTE (ORIGEM -> DESTINO)
- **Origem:** Sede Operacional Base Forte (Rua Irmã Gabriela, 51, Sala 2 - Cidade Monções, São Paulo/SP - CEP 04571-130)
- **Destino da Obra:** São José dos Campos/SP
- **Distância e Rota:** 105 km (Ida) | 210 km (Total) | 1h 25min via Rod. Pres. Dutra
- **Custo Logístico Estimado:** **R$ 380.00**

---

### 5. ESTRUTURA DE CUSTOS E CENÁRIOS DE LUCRO LÍQUIDO (BASE FORTE)
| Cenário de Disputa | Margem Líquida % | Lucro Líquido Previsto |
| :--- | :---: | :---: |
| **Mínimo (-20% Agressivo)** | 20.0% Líquido | **R$ 63,690.28** |
| **Médio (-10% Alvo Recomendado)** | 28.0% Líquido | **R$ 88,832.82** |
| **Máximo (0% Referência do Edital)** | 35.0% Líquido | **R$ 113,975.35** |

---

### 6. DECLARAÇÃO DE CONFORMIDADE E SOBERANIA DO EDITAL
Atestamos sob as penas da lei que todas as informações, metragens, memoriais técnicos e condições constantes deste Dossiê foram auditados e extraídos diretamente do Edital Oficial de Fundação Cultural Cassiano Ricardo - FCCR. O Edital é Soberano.
"""

md_path = os.path.join(FOLDER, "03_Dossie_Completo_Base_Forte.md")
with open(md_path, "w", encoding="utf-8") as f:
    f.write(md_content)
print("MD atualizado com sucesso:", md_path)

# Gerar PDF com ReportLab
pdf_path = os.path.join(FOLDER, "03_Dossie_Completo_Base_Forte.pdf")
doc = SimpleDocTemplate(
    pdf_path,
    pagesize=A4,
    rightMargin=36,
    leftMargin=36,
    topMargin=36,
    bottomMargin=36
)

styles = getSampleStyleSheet()
normal = styles['Normal']

header_style = ParagraphStyle(
    'HeaderStyle',
    parent=normal,
    fontName='Helvetica-Bold',
    fontSize=13,
    leading=16,
    textColor=colors.HexColor('#0F172A'),
    alignment=1
)

sub_header = ParagraphStyle(
    'SubHeader',
    parent=normal,
    fontName='Helvetica',
    fontSize=8.5,
    leading=11.5,
    textColor=colors.HexColor('#475569'),
    alignment=1
)

section_title = ParagraphStyle(
    'SectionTitle',
    parent=normal,
    fontName='Helvetica-Bold',
    fontSize=9.5,
    leading=12.5,
    textColor=colors.HexColor('#1E3A8A'),
    spaceBefore=6,
    spaceAfter=3
)

body_text = ParagraphStyle(
    'BodyText',
    parent=normal,
    fontName='Helvetica',
    fontSize=8,
    leading=10.5,
    textColor=colors.HexColor('#1E293B')
)

alert_text = ParagraphStyle(
    'AlertText',
    parent=normal,
    fontName='Helvetica-Bold',
    fontSize=8,
    leading=10.5,
    textColor=colors.HexColor('#9A3412')
)

table_cell = ParagraphStyle(
    'TableCell',
    parent=normal,
    fontName='Helvetica',
    fontSize=7.5,
    leading=9.5,
    textColor=colors.HexColor('#0F172A')
)

table_header = ParagraphStyle(
    'TableHeader',
    parent=normal,
    fontName='Helvetica-Bold',
    fontSize=7.5,
    leading=9.5,
    textColor=colors.white
)

story = []

# Cabeçalho
story.append(Paragraph("BASE FORTE ENGENHARIA E PROJETOS LTDA", header_style))
story.append(Paragraph("DOSSIÊ TÉCNICO OFICIAL AUDITADO NO EDITAL | CNPJ 66.646.535/0001-42", sub_header))
story.append(Paragraph("<b>DOSSIÊ TÉCNICO ESTRATÉGICO DE PARTICIPAÇÃO - BASE FORTE</b>", header_style))
story.append(Paragraph("OP003: FUNDAÇÃO CULTURAL CASSIANO RICARDO - FCCR", sub_header))
story.append(Paragraph("PE 90.019/2026 | Edital 018/FCCR/2026 | Proc. nº 1086/SG/2026 • <b>Sessão: 19/11/2026 às 10:00</b>", sub_header))
story.append(Spacer(1, 6))
story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#1E3A8A'), spaceAfter=6))

# 1. Dados Básicos
t1_data = [
    [Paragraph("<b>Órgão Licitante:</b>", body_text), Paragraph("Fundação Cultural Cassiano Ricardo - FCCR", body_text)],
    [Paragraph("<b>Objeto Oficial:</b>", body_text), Paragraph("Pintura predial interna e externa no Espaço Cine Santana (Patrimônio Histórico), umidade e reboco.", body_text)],
    [Paragraph("<b>Local da Obra:</b>", body_text), Paragraph("São José dos Campos/SP (Vale do Paraíba - 105 km)", body_text)],
    [Paragraph("<b>Sessão / Portal:</b>", body_text), Paragraph("<b>19/11/2026 às 10:00 via COMPRAS GOV (UASG: 926019)</b>", body_text)],
    [Paragraph("<b>Valor Estimado:</b>", body_text), Paragraph("<b>R$ 325.865,24</b> (Menor Preço Global)", body_text)],
    [Paragraph("<b>Soberania do Edital:</b>", body_text), Paragraph("Auditado no Edital Oficial nº 018/FCCR/2026 de 93 folhas, TR (Fls. 37 a 69) e COMPHAC.", body_text)]
]
t1 = Table(t1_data, colWidths=[110, 410])
t1.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
    ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
    ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
    ('TOPPADDING', (0,0), (-1,-1), 2),
    ('BOTTOMPADDING', (0,0), (-1,-1), 2),
]))
story.append(t1)
story.append(Spacer(1, 6))

# 2. Enquadramento e Alerta Técnico
story.append(Paragraph("2. ENQUADRAMENTO JURÍDICO, TÉCNICO E AVALIAÇÃO DE RISCO CONTROLADO", section_title))
t2_data = [
    [Paragraph("<b>Razão Social:</b>", body_text), Paragraph("BASE FORTE ENGENHARIA E PROJETOS LTDA", body_text),
     Paragraph("<b>CNPJ:</b>", body_text), Paragraph("66.646.535/0001-42", body_text)],
    [Paragraph("<b>Capital Social:</b>", body_text), Paragraph("R$ 500.000,00 (Exigido: R$ 32.586,52)", body_text),
     Paragraph("<b>Porte:</b>", body_text), Paragraph("EPP (LC 123/2006)", body_text)],
    [Paragraph("<b>RT / CREA:</b>", body_text), Paragraph("<b>100% ATENDIDO</b> (Engenheiro Civil da Base Forte emite ART de execução - Item 5.15 do TR)", body_text),
     Paragraph("<b>Atestado:</b>", body_text), Paragraph("<b>350 m² (Delva Metais)</b> vs Obra 3.493 m²", body_text)]
]
t2 = Table(t2_data, colWidths=[80, 180, 70, 190])
t2.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
    ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
    ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
    ('TOPPADDING', (0,0), (-1,-1), 2),
    ('BOTTOMPADDING', (0,0), (-1,-1), 2),
]))
story.append(t2)
story.append(Spacer(1, 4))

# Caixa de Alerta Estratégico
alerta_data = [[
    Paragraph(
        "<b>PARECER TÉCNICO-JURÍDICO AO ESCRITÓRIO (RISCO CONTROLADO DE RECURSO):</b><br/>"
        "• <b>Exigência de RT:</b> Exige supervisão diária de Engenheiro Civil e ART no CREA (Itens 5.15 e 5.18.1 do TR) - <b>100% Suprido</b>.<br/>"
        "• <b>Exigência de Metragem:</b> O Edital (Item 9.2.4.1) <b>NÃO impôs trava quantitativa de 50%</b>. A proposta e atestado de 350 m² entram no sistema sem barreira. "
        "Contudo, por ser obra de 3.493 m² em patrimônio histórico (COMPHAC), <b>existe risco moderado de o 2º colocado entrar com recurso questionando a proporcionalidade quantitativa</b>. "
        "A participação deve ser uma decisão consciente de disputa pelo valor de R$ 325k.",
        alert_text
    )
]]
t_alerta = Table(alerta_data, colWidths=[520])
t_alerta.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#FFF7ED')),
    ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#EA580C')),
    ('TOPPADDING', (0,0), (-1,-1), 4),
    ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ('LEFTPADDING', (0,0), (-1,-1), 6),
    ('RIGHTPADDING', (0,0), (-1,-1), 6),
]))
story.append(t_alerta)
story.append(Spacer(1, 6))

# 3. Escopo Detalhado
story.append(Paragraph("3. ESCOPO DETALHADO DOS SERVIÇOS (100% EXTRAÍDO DO EDITAL E ANEXOS OFICIAIS)", section_title))
itens_data = [
    [Paragraph("<b>Item / Cód.</b>", table_header),
     Paragraph("<b>Descrição Técnica do Serviço</b>", table_header),
     Paragraph("<b>Unid.</b>", table_header),
     Paragraph("<b>Quant.</b>", table_header),
     Paragraph("<b>Local de Aplicação / Especificação Homologada</b>", table_header)],
    [Paragraph("5.36.5.1", table_cell), Paragraph("Pintura Geral Alvenaria (Acrílica Premium)", table_cell), Paragraph("m²", table_cell), Paragraph("<b>3.493,00</b>", table_cell), Paragraph("Fachada, laterais, plateia interna (1.090 m²) e bilheteria", table_cell)],
    [Paragraph("5.36.5.1", table_cell), Paragraph("Pintura em Esmalte Acetinado à Base de Água", table_cell), Paragraph("m²", table_cell), Paragraph("208,00", table_cell), Paragraph("Portas internas (96 m²), verde (31 m²) e gradis (81 m²)", table_cell)],
    [Paragraph("5.36.5.1", table_cell), Paragraph("Fundo Preparador Alvenaria, Madeira e Drywall", table_cell), Paragraph("m²", table_cell), Paragraph("199,00", table_cell), Paragraph("Alvenaria degradada (100 m²), madeira e drywall", table_cell)],
    [Paragraph("5.31.3", table_cell), Paragraph("Hidrojateamento Mecânico Alta Pressão", table_cell), Paragraph("m²", table_cell), Paragraph("135,00", table_cell), Paragraph("Piso de cimento rústico e escada ao camarim (1.500-2.500 PSI)", table_cell)],
    [Paragraph("5.31.8/12", table_cell), Paragraph("Remoção e Recomposição de Reboco", table_cell), Paragraph("m²", table_cell), Paragraph("101,00", table_cell), Paragraph("Remoção reboco solto (81 m²) + chapisco superior palco (20 m²)", table_cell)],
    [Paragraph("5.30.6", table_cell), Paragraph("Tratamento Umidade Ascendente Capilaridade", table_cell), Paragraph("m²", table_cell), Paragraph("75,50", table_cell), Paragraph("Base alvenarias da plateia com reboco chapiscado riscado", table_cell)],
    [Paragraph("10.1 (Pl.)", table_cell), Paragraph("Verniz Marítimo Incolor (Suvinil)", table_cell), Paragraph("m²", table_cell), Paragraph("51,00", table_cell), Paragraph("Portas externas frontais em madeira histórica", table_cell)],
    [Paragraph("5.31.6", table_cell), Paragraph("Recuperação Drywall Ciclorama do Palco", table_cell), Paragraph("m²", table_cell), Paragraph("3,00", table_cell), Paragraph("Alinhamento e recolocação de fita de junta no palco", table_cell)],
    [Paragraph("12.2/3", table_cell), Paragraph("Limpeza Geral, Descarte e Entrega da Obra", table_cell), Paragraph("Vb", table_cell), Paragraph("1,00", table_cell), Paragraph("Remoção de respingos, desmascaramento e entrega", table_cell)]
]
t_itens = Table(itens_data, colWidths=[45, 175, 30, 45, 225])
t_itens.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E3A8A')),
    ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#1E3A8A')),
    ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
    ('TOPPADDING', (0,0), (-1,-1), 2),
    ('BOTTOMPADDING', (0,0), (-1,-1), 2),
]))
story.append(t_itens)
story.append(Spacer(1, 6))

# 4. Logística e Cenários de Lucro
story.append(Paragraph("4. LOGÍSTICA & CENÁRIOS DE LUCRO LÍQUIDO (BASE FORTE)", section_title))
t_lucro_data = [
    [Paragraph("<b>Logística Operacional:</b>", body_text), Paragraph("Distância: 105 km (1h 25min via Rod. Pres. Dutra) | Custo de Transporte: R$ 380,00", body_text)],
    [Paragraph("<b>Cenário Mínimo (-20%):</b>", body_text), Paragraph("Margem: <b>20.0% Líquido</b> | Lucro Líquido Previsto: <b>R$ 63.690,28</b>", body_text)],
    [Paragraph("<b>Cenário Médio (-10%):</b>", body_text), Paragraph("Margem: <b>28.0% Líquido</b> | Lucro Líquido Previsto: <b>R$ 88.832,82</b>", body_text)],
    [Paragraph("<b>Cenário Máximo (0%):</b>", body_text), Paragraph("Margem: <b>35.0% Líquido</b> | Lucro Líquido Previsto: <b>R$ 113.975,35</b>", body_text)]
]
t_lucro = Table(t_lucro_data, colWidths=[130, 390])
t_lucro.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
    ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
    ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
    ('TOPPADDING', (0,0), (-1,-1), 2),
    ('BOTTOMPADDING', (0,0), (-1,-1), 2),
]))
story.append(t_lucro)
story.append(Spacer(1, 6))

story.append(Paragraph(
    "<b>DECLARAÇÃO DE CONFORMIDADE E SOBERANIA DO EDITAL:</b> Todas as informações, quantidades, especificações técnicas e prazos foram 100% auditados nos documentos oficiais da Fundação Cultural Cassiano Ricardo - FCCR. O Edital é Soberano.",
    sub_header
))

doc.build(story)
print("PDF gerado com sucesso:", pdf_path)
