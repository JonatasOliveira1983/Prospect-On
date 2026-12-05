import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def generate_dossie_rio_grande():
    folder = r"C:\Users\jonat\Desktop\Oportunidades\Base_Forte\OBRAS\03 - Camara Rio Grande da Serra - Pintura e Manutencao de Fachada"
    pdf_path = os.path.join(folder, "03_Dossie_Completo_Base_Forte.pdf")
    md_path = os.path.join(folder, "03_Dossie_Completo_Base_Forte.md")
    
    # 1. Generate Markdown
    md_content = """# DOSSIÊ TÉCNICO ESTRATÉGICO DE PARTICIPAÇÃO - BASE FORTE
## OP001: CÂMARA MUNICIPAL DE RIO GRANDE DA SERRA
### Pregão Eletrônico nº 003/2026 | Edital PE 040/2025 | Proc. Legislativo nº 040/2025

---

### 1. DADOS BÁSICOS DA SESSÃO PÚBLICA (SOBERANIA DO EDITAL)
- **Código:** OP001
- **Órgão Licitante:** Câmara Municipal de Rio Grande da Serra
- **Edital Oficial:** Pregão Eletrônico nº 003/2026 | Edital PE 040/2025
- **Processo:** Processo Legislativo nº 040/2025
- **Objeto Oficial:** Contratação de empresa especializada para prestação de serviços de pintura predial (áreas internas e externas) e impermeabilização completa da cobertura na sede da Câmara Municipal.
- **Local:** Rua do Progresso, 251 - Centro, Rio Grande da Serra/SP
- **Data e Horário da Sessão:** **23/11/2026 às 10:00**
- **Portal / UASG:** COMPRAS GOV (UASG: 926955) | PNCP
- **Valor Máximo Estimado:** **R$ 276.182,77**
- **Critério de Julgamento:** Menor Preço Global

---

### 2. PLANILHA ORÇAMENTÁRIA OFICIAL (100% EXTRAÍDA DAS FLS. 106 E 107 DO EDITAL)

| Item | Descrição Exata do Serviço (Edital Fls. 106-107) | Un | Quantidade Oficial | Base Técnica / Especificação |
| :---: | :--- | :---: | :---: | :--- |
| **1** | **Demolição de Argamassa de Regularização (esp. média 30mm)** | m² | **537,00** | Retirada da camada antiga deteriorada da laje (SIURB 05-050-015) |
| **2** | **Regularização com Argamassa de Cimento e Areia Traço 1:3 (esp. 30mm)** | m² | **537,00** | Regularização com caimento para ralos (SIURB 05-001-040) |
| **3** | **Manta Asfáltica espessura 4mm com véu de poliéster colada a maçarico** | m² | **537,00** | Impermeabilização total da cobertura conforme NBR 9952 (SIURB 05-003-009) |
| **4** | **Remoção de entulho com caçamba metálica e bota-fora licenciado** | m³ | **20,94** | Transporte e descarte de resíduos com CTR ambiental (SIURB 01-001-007) |
| **5** | **Limpeza de superfícies com hidrojateamento** | m² | **1.500,00** | Lavagem mecânica de fachadas e muros para ancoragem de tinta (SIURB 03-040-005) |
| **6** | **Esmalte sintético em esquadrias e peças de serralheria** | m² | **300,00** | Pintura protetiva e anticorrosiva em grades e portões (SIURB 15-003-010) |
| **7** | **PVA (LÁTEX) – Repintura de Alvenaria e Concreto com retoques de massa** | m² | **3.261,00** | Repintura interna e externa do plenário, gabinetes e fachadas (SIURB 15-080-001) |
| **8** | **Andaimes metálicos – Fornecimento (locação)** | m³xmês | **100,00** | Meios de acesso tubular para trabalho em altura com NR-35 (SIURB 17-045-001) |
| **9** | **Andaimes metálicos – Montagem e desmontagem** | m³ | **50,00** | Montagem com linha de vida e desmontagem com segurança (SIURB 17-045-002) |

---

### 3. AUDITORIA FORENSE DA QUALIFICAÇÃO TÉCNICA (CONFRONTO COM BASE FORTE)
- **Exigência da Pintura (Item 9.2.1.1, Fls. 17):** Exige no mínimo 10% da área de pintura em alvenaria = **326,10 m²**, aceitando direito privado e somatório.
  * *Situação Base Forte:* Atestado Delva Metais comprova **350,00 m²** de pintura e emassamento. **(ATENDE: 350 m² >= 326,10 m²)**.
- **Exigência da Impermeabilização (Item 9.2.1.1 "c", Fls. 17):** O edital dispensa atestado operacional de impermeabilização para a empresa.
- **ALERTA CRÍTICO DO ESCRITÓRIO (Item 4.2 "A" Fls. 65 e Item 19.5.1 Fls. 39):** A Contratada é obrigada a dispor de **Engenheiro Civil ou Arquiteto habilitado com ART/RRT** para assinar a responsabilidade técnica da manta asfáltica (537 m²) e andaimes. Sem responsável técnico habilitado, a empresa não pode assinar o contrato.
"""
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write(md_content)

    # 2. Generate PDF using ReportLab
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        leftMargin=1.5*cm,
        rightMargin=1.5*cm,
        topMargin=1.2*cm,
        bottomMargin=1.2*cm
    )
    styles = getSampleStyleSheet()
    
    t_title = ParagraphStyle('TTitle', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=11, leading=14, alignment=1, textColor=colors.HexColor('#002B49'))
    t_sub = ParagraphStyle('TSub', parent=styles['Normal'], fontName='Helvetica', fontSize=8, leading=11, alignment=1, textColor=colors.HexColor('#555555'))
    t_sec = ParagraphStyle('TSec', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=8.5, leading=11, textColor=colors.HexColor('#002B49'))
    t_cell_hdr = ParagraphStyle('TCellHdr', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=7, leading=9, alignment=1, textColor=colors.white)
    t_cell = ParagraphStyle('TCell', parent=styles['Normal'], fontName='Helvetica', fontSize=6.5, leading=8.5, textColor=colors.black)
    t_cell_b = ParagraphStyle('TCellB', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=6.5, leading=8.5, textColor=colors.black)
    t_cell_center = ParagraphStyle('TCellCenter', parent=styles['Normal'], fontName='Helvetica', fontSize=6.5, leading=8.5, alignment=1, textColor=colors.black)
    t_cell_right = ParagraphStyle('TCellRight', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=6.5, leading=8.5, alignment=2, textColor=colors.black)
    
    elements = []
    
    elements.append(Paragraph("<b>DOSSIÊ TÉCNICO OFICIAL AUDITADO NO EDITAL</b> | CNPJ 66.646.535/0001-42", t_sub))
    elements.append(Spacer(1, 0.15*cm))
    elements.append(Paragraph("<b>DOSSIÊ TÉCNICO ESTRATÉGICO DE PARTICIPAÇÃO - BASE FORTE</b>", t_title))
    elements.append(Paragraph("<b>OP001: CÂMARA MUNICIPAL DE RIO GRANDE DA SERRA</b><br/>Pregão Eletrônico nº 003/2026 | Edital PE 040/2025 | SESSÃO: 23/11/2026 às 10:00", t_sub))
    elements.append(Spacer(1, 0.2*cm))
    
    # Header Info Table
    info_data = [
        [Paragraph("<b>Órgão Licitante:</b>", t_cell_b), Paragraph("Câmara Municipal de Rio Grande da Serra", t_cell), Paragraph("<b>Sessão / Portal:</b>", t_cell_b), Paragraph("23/11/2026 às 10:00 via COMPRAS GOV", t_cell)],
        [Paragraph("<b>Objeto Oficial:</b>", t_cell_b), Paragraph("Pintura predial (áreas internas e externas) e impermeabilização da cobertura.", t_cell), Paragraph("<b>Valor Estimado:</b>", t_cell_b), Paragraph("<b>R$ 276.182,77</b> (Menor Preço Global)", t_cell)],
        [Paragraph("<b>Local da Obra:</b>", t_cell_b), Paragraph("Rua do Progresso, 251 - Centro, Rio Grande da Serra/SP", t_cell), Paragraph("<b>Atestado Base Forte:</b>", t_cell_b), Paragraph("<b>350,00 m²</b> (Delva Metais - Direito Privado)", t_cell)]
    ]
    t_info = Table(info_data, colWidths=[2.8*cm, 6.2*cm, 3.2*cm, 5.8*cm])
    t_info.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    elements.append(t_info)
    elements.append(Spacer(1, 0.25*cm))
    
    # Official Planilha Table (Fls. 106-107)
    elements.append(Paragraph("<b>ESCOPO OFICIAL DETALHADO (100% EXTRAÍDO DAS FLS. 106 E 107 DO EDITAL)</b>", t_sec))
    elements.append(Spacer(1, 0.1*cm))
    
    planilha_hdr = [
        Paragraph("<b>Item</b>", t_cell_hdr),
        Paragraph("<b>Descrição Exata dos Serviços (Edital Fls. 106-107)</b>", t_cell_hdr),
        Paragraph("<b>Un</b>", t_cell_hdr),
        Paragraph("<b>Qtd Oficial</b>", t_cell_hdr),
        Paragraph("<b>Base / Especificação Técnica Soberana</b>", t_cell_hdr)
    ]
    
    planilha_rows = [
        planilha_hdr,
        # Impermeabilização
        [Paragraph("<b>1</b>", t_cell_center), Paragraph("Demolição de Argamassa de Regularização (esp. média 30mm)", t_cell), Paragraph("m²", t_cell_center), Paragraph("<b>537,00</b>", t_cell_right), Paragraph("SIURB 05-050-015 - Retirada de argamassa deteriorada", t_cell)],
        [Paragraph("<b>2</b>", t_cell_center), Paragraph("Regularização c/ Argamassa de Cimento e Areia Traço 1:3 (esp. 30mm)", t_cell), Paragraph("m²", t_cell_center), Paragraph("<b>537,00</b>", t_cell_right), Paragraph("SIURB 05-001-040 - Regularização para caimento pluvial", t_cell)],
        [Paragraph("<b>3</b>", t_cell_center), Paragraph("Manta Asfáltica espessura 4mm com véu de poliéster colada a maçarico", t_cell), Paragraph("m²", t_cell_center), Paragraph("<b>537,00</b>", t_cell_right), Paragraph("SIURB 05-003-009 - Impermeabilização NBR 9952", t_cell)],
        [Paragraph("<b>4</b>", t_cell_center), Paragraph("Remoção de entulho com caçamba metálica e descarga em bota-fora", t_cell), Paragraph("m³", t_cell_center), Paragraph("<b>20,94</b>", t_cell_right), Paragraph("SIURB 01-001-007 - Transporte e descarte com CTR ambiental", t_cell)],
        # Pintura
        [Paragraph("<b>5</b>", t_cell_center), Paragraph("Limpeza de superfícies com hidrojateamento", t_cell), Paragraph("m²", t_cell_center), Paragraph("<b>1.500,00</b>", t_cell_right), Paragraph("SIURB 03-040-005 - Lavagem mecânica de fachadas e muros", t_cell)],
        [Paragraph("<b>6</b>", t_cell_center), Paragraph("Esmalte sintético em esquadrias e peças de serralheria", t_cell), Paragraph("m²", t_cell_center), Paragraph("<b>300,00</b>", t_cell_right), Paragraph("SIURB 15-003-010 - Grades, portões e esquadrias de ferro", t_cell)],
        [Paragraph("<b>7</b>", t_cell_center), Paragraph("PVA (LÁTEX) – Repintura de Alvenaria e Concreto com retoques de massa", t_cell), Paragraph("m²", t_cell_center), Paragraph("<b>3.261,00</b>", t_cell_right), Paragraph("SIURB 15-080-001 - Plenário, gabinetes e fachadas", t_cell)],
        [Paragraph("<b>8</b>", t_cell_center), Paragraph("Andaimes metálicos – Fornecimento (locação)", t_cell), Paragraph("m³xmês", t_cell_center), Paragraph("<b>100,00</b>", t_cell_right), Paragraph("SIURB 17-045-001 - Meios de acesso com segurança NR-35", t_cell)],
        [Paragraph("<b>9</b>", t_cell_center), Paragraph("Andaimes metálicos – Montagem e desmontagem", t_cell), Paragraph("m³", t_cell_center), Paragraph("<b>50,00</b>", t_cell_right), Paragraph("SIURB 17-045-002 - Montagem e desmontagem com linha de vida", t_cell)],
    ]
    
    t_planilha = Table(planilha_rows, colWidths=[1.1*cm, 7.3*cm, 1.2*cm, 2.2*cm, 6.2*cm])
    t_planilha.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#002B49')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#002B49')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('BACKGROUND', (0,1), (-1,4), colors.HexColor('#F0F7FF')), # Impermeabilização soft blue
        ('BACKGROUND', (0,5), (-1,9), colors.white),
    ]))
    elements.append(t_planilha)
    elements.append(Spacer(1, 0.25*cm))
    
    # Audit comparison box
    elements.append(Paragraph("<b>PARECER FORENSE: ATESTADO DELVA METAIS (350 M²) VS EXIGÊNCIA DO EDITAL</b>", t_sec))
    elements.append(Spacer(1, 0.1*cm))
    
    audit_data = [
        [
            Paragraph("<b>Frente de Pintura (Item 7 - 3.261 m²):</b><br/>O Item 9.2.1.1 (Fls. 17) exige 10% da área de pintura em alvenaria = <b>326,10 m²</b>.<br/>O Atestado Delva Metais comprova <b>350,00 m²</b> de pintura.<br/><b>STATUS: 100% APTO MATEMATICAMENTE (350 m² >= 326,10 m²).</b>", t_cell),
            Paragraph("<b>Frente de Impermeabilização (Itens 1 a 3 - 537 m²):</b><br/>O Item 9.2.1.1 'c' (Fls. 17) <b>dispensa atestado técnico da empresa para impermeabilização</b>.<br/><b>PORÉM</b>, o Item 4.2 'A' (Fls. 65) e Item 19.5.1 exigem <b>Engenheiro Civil com ART/RRT de execução</b>.<br/><b>ALERTA DO ESCRITÓRIO:</b> A empresa deve ter RT com CREA para assinar a ART da obra.", t_cell)
        ]
    ]
    t_audit = Table(audit_data, colWidths=[9.0*cm, 9.0*cm])
    t_audit.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,0), colors.HexColor('#ECFDF5')), # green
        ('BOX', (0,0), (0,0), 1, colors.HexColor('#10B981')),
        ('BACKGROUND', (1,0), (1,0), colors.HexColor('#FFFBEB')), # yellow
        ('BOX', (1,0), (1,0), 1, colors.HexColor('#F59E0B')),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    elements.append(t_audit)
    
    doc.build(elements)
    print(f"Regenerated Rio Grande da Serra Dossier PDF: {pdf_path}")

def generate_dossie_potim():
    folder = r"C:\Users\jonat\Desktop\Oportunidades\Base_Forte\OBRAS\11 - CDP Potim - Manutencao Predial e Pintura Pavilhoes Administrativos"
    pdf_path = os.path.join(folder, "03_Dossie_Completo_Base_Forte.pdf")
    md_path = os.path.join(folder, "03_Dossie_Completo_Base_Forte.md")
    
    # 1. Generate Markdown
    md_content = """# DOSSIÊ TÉCNICO ESTRATÉGICO DE PARTICIPAÇÃO - BASE FORTE
## OP002: CÂMARA MUNICIPAL DE POTIM
### Aviso de Contratação Direta nº 16/2026 | Termo de Referência nº 21/2026 | Processo nº 21/2026

---

### 1. DADOS BÁSICOS DA SESSÃO PÚBLICA (SOBERANIA DO EDITAL)
- **Código:** OP002
- **Órgão Licitante:** Câmara Municipal de Potim/SP
- **Processo Administrativo:** Processo nº 21/2026 | Termo de Referência nº 21/2026
- **Aviso Oficial:** Aviso de Contratação Direta nº 16/2026
- **Objeto Oficial:** Contratação de empresa especializada para execução de serviços de revitalização e pintura institucional do plenário da Câmara Municipal de Potim/SP, compreendendo preparação das superfícies, aplicação de massa corrida, fundo selador, pintura acrílica premium acetinada, andaimes, materiais de proteção e limpeza final.
- **Local:** Av. Juvenal Antunes da Proença, 89 - Jardim Cidade Nova, Potim/SP
- **Data e Horário da Sessão:** **25/11/2026 às 09:00**
- **Portal / UASG:** COMPRAS GOV (UASG: 930269) | PNCP
- **Valor Máximo Oficial Estimado:** **R$ 18.809,64** (Base SINAPI: Custo Direto R$ 15.047,71 + BDI 25% = R$ 18.809,64)
- **Critério de Julgamento:** Menor Preço Global

---

### 2. PLANILHA ORÇAMENTÁRIA OFICIAL (100% EXTRAÍDA DAS FLS. 21 DO MEMORIAL SINAPI)

| Item | Descrição Exata do Serviço (Memorial SINAPI Fls. 21) | Un | Qtd Oficial | Preço Unit. (R$) | Valor Total (R$) |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **1** | **Andaime tubular fachadeiro para pé-direito alto (>3m)** | m | **5,00** | R$ 35,81 | R$ 179,05 |
| **2** | **Preparação de superfície e aplicação de massa corrida (02 demãos)** | m² | **255,37** | R$ 23,20 | R$ 5.924,58 |
| **3** | **Aplicação de fundo selador acrílico em paredes internas** | m² | **255,37** | R$ 6,10 | R$ 1.557,75 |
| **4** | **Pintura acrílica premium acetinada (02 demãos) - Branco Gelo Suvinil/Coral** | m² | **255,37** | R$ 19,80 | R$ 5.056,33 |
| **5** | **Adicional de mão de obra para trabalho em altura (Pé-direito > 3m)** | vb | **1,00** | R$ 1.350,00 | R$ 1.350,00 |
| **6** | **Materiais de proteção (lonas, fitas, papel kraft e limpeza pós-obra)** | vb | **1,00** | R$ 980,00 | R$ 980,00 |
| -- | **SUBTOTAL (CUSTO DIRETO SINAPI)** | -- | -- | -- | **R$ 15.047,71** |
| -- | **BDI APLICADO (25,00%)** | -- | -- | -- | **R$ 3.761,93** |
| **TOTAL** | **VALOR MÁXIMO GLOBAL OFICIAL** | -- | -- | -- | **R$ 18.809,64** |

---

### 3. AUDITORIA FORENSE DA QUALIFICAÇÃO TÉCNICA (CONFRONTO COM BASE FORTE)
- **Exigência do Edital (Item 8.4, Fls. 27):** Exige comprovação de no mínimo 50% do objeto (Súmula 24 do TCESP), emitido por pessoa jurídica de **direito público ou privado**.
  * Como a área total é de **255,37 m²**, a exigência de 50% é de **127,68 m²**.
- **Atestado Base Forte (Delva Metais):** Comprova **350,00 m² de pintura, emassamento e lixamento**.
- **STATUS:** **100% APTO E BLINDADO**. O atestado de 350 m² cobre **274%** do que o edital exige ($350{,}00\text{ m²} \ge 127{,}68\text{ m²}$). Sem exigência de impermeabilização pesada e sem exigência de CREA para a dispensa.
"""
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write(md_content)

    # 2. Generate PDF using ReportLab
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        leftMargin=1.5*cm,
        rightMargin=1.5*cm,
        topMargin=1.2*cm,
        bottomMargin=1.2*cm
    )
    styles = getSampleStyleSheet()
    
    t_title = ParagraphStyle('TTitle', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=11, leading=14, alignment=1, textColor=colors.HexColor('#002B49'))
    t_sub = ParagraphStyle('TSub', parent=styles['Normal'], fontName='Helvetica', fontSize=8, leading=11, alignment=1, textColor=colors.HexColor('#555555'))
    t_sec = ParagraphStyle('TSec', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=8.5, leading=11, textColor=colors.HexColor('#002B49'))
    t_cell_hdr = ParagraphStyle('TCellHdr', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=7, leading=9, alignment=1, textColor=colors.white)
    t_cell = ParagraphStyle('TCell', parent=styles['Normal'], fontName='Helvetica', fontSize=6.5, leading=8.5, textColor=colors.black)
    t_cell_b = ParagraphStyle('TCellB', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=6.5, leading=8.5, textColor=colors.black)
    t_cell_center = ParagraphStyle('TCellCenter', parent=styles['Normal'], fontName='Helvetica', fontSize=6.5, leading=8.5, alignment=1, textColor=colors.black)
    t_cell_right = ParagraphStyle('TCellRight', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=6.5, leading=8.5, alignment=2, textColor=colors.black)
    
    elements = []
    
    elements.append(Paragraph("<b>DOSSIÊ TÉCNICO OFICIAL AUDITADO NO EDITAL</b> | CNPJ 66.646.535/0001-42", t_sub))
    elements.append(Spacer(1, 0.15*cm))
    elements.append(Paragraph("<b>DOSSIÊ TÉCNICO ESTRATÉGICO DE PARTICIPAÇÃO - BASE FORTE</b>", t_title))
    elements.append(Paragraph("<b>OP002: CÂMARA MUNICIPAL DE POTIM</b><br/>Aviso de Contratação Direta nº 16/2026 | TR nº 21/2026 | SESSÃO: 25/11/2026 às 09:00", t_sub))
    elements.append(Spacer(1, 0.2*cm))
    
    # Header Info Table
    info_data = [
        [Paragraph("<b>Órgão Licitante:</b>", t_cell_b), Paragraph("Câmara Municipal de Potim / SP", t_cell), Paragraph("<b>Sessão / Portal:</b>", t_cell_b), Paragraph("25/11/2026 às 09:00 via COMPRAS GOV", t_cell)],
        [Paragraph("<b>Objeto Oficial:</b>", t_cell_b), Paragraph("Pintura institucional e revitalização do plenário da Câmara.", t_cell), Paragraph("<b>Valor Estimado:</b>", t_cell_b), Paragraph("<b>R$ 18.809,64</b> (SINAPI + BDI 25%)", t_cell)],
        [Paragraph("<b>Área Total de Pintura:</b>", t_cell_b), Paragraph("<b>255,37 m²</b> (Paredes e tetos internos)", t_cell), Paragraph("<b>Atestado Base Forte:</b>", t_cell_b), Paragraph("<b>350,00 m²</b> (Delva Metais - Direito Privado)", t_cell)]
    ]
    t_info = Table(info_data, colWidths=[2.8*cm, 6.2*cm, 3.2*cm, 5.8*cm])
    t_info.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    elements.append(t_info)
    elements.append(Spacer(1, 0.25*cm))
    
    # Official Planilha Table (Fls. 21)
    elements.append(Paragraph("<b>PLANILHA OFICIAL DE SERVIÇOS (100% EXTRAÍDA DAS FLS. 21 DO MEMORIAL SINAPI)</b>", t_sec))
    elements.append(Spacer(1, 0.1*cm))
    
    planilha_hdr = [
        Paragraph("<b>Item</b>", t_cell_hdr),
        Paragraph("<b>Descrição Exata do Serviço (Memorial SINAPI Fls. 21)</b>", t_cell_hdr),
        Paragraph("<b>Un</b>", t_cell_hdr),
        Paragraph("<b>Qtd Oficial</b>", t_cell_hdr),
        Paragraph("<b>Preço Unit. (R$)</b>", t_cell_hdr),
        Paragraph("<b>Valor Total (R$)</b>", t_cell_hdr)
    ]
    
    planilha_rows = [
        planilha_hdr,
        [Paragraph("<b>1</b>", t_cell_center), Paragraph("Andaime tubular fachadeiro para pé-direito alto (>3m)", t_cell), Paragraph("m", t_cell_center), Paragraph("5,00", t_cell_center), Paragraph("R$ 35,81", t_cell_right), Paragraph("R$ 179,05", t_cell_right)],
        [Paragraph("<b>2</b>", t_cell_center), Paragraph("Preparação de superfície e aplicação de massa corrida (02 demãos)", t_cell), Paragraph("m²", t_cell_center), Paragraph("255,37", t_cell_center), Paragraph("R$ 23,20", t_cell_right), Paragraph("R$ 5.924,58", t_cell_right)],
        [Paragraph("<b>3</b>", t_cell_center), Paragraph("Aplicação de fundo selador acrílico em paredes internas", t_cell), Paragraph("m²", t_cell_center), Paragraph("255,37", t_cell_center), Paragraph("R$ 6,10", t_cell_right), Paragraph("R$ 1.557,75", t_cell_right)],
        [Paragraph("<b>4</b>", t_cell_center), Paragraph("Pintura acrílica premium acetinada (02 demãos) - Branco Gelo Suvinil", t_cell), Paragraph("m²", t_cell_center), Paragraph("255,37", t_cell_center), Paragraph("R$ 19,80", t_cell_right), Paragraph("R$ 5.056,33", t_cell_right)],
        [Paragraph("<b>5</b>", t_cell_center), Paragraph("Adicional de mão de obra para trabalho em altura (Pé-direito > 3m)", t_cell), Paragraph("vb", t_cell_center), Paragraph("1,00", t_cell_center), Paragraph("R$ 1.350,00", t_cell_right), Paragraph("R$ 1.350,00", t_cell_right)],
        [Paragraph("<b>6</b>", t_cell_center), Paragraph("Materiais de proteção (lonas, fitas, papel kraft e limpeza pós-obra)", t_cell), Paragraph("vb", t_cell_center), Paragraph("1,00", t_cell_center), Paragraph("R$ 980,00", t_cell_right), Paragraph("R$ 980,00", t_cell_right)],
        [Paragraph("<b>--</b>", t_cell_center), Paragraph("<b>SUBTOTAL (CUSTO DIRETO SINAPI)</b>", t_cell_b), Paragraph("--", t_cell_center), Paragraph("--", t_cell_center), Paragraph("--", t_cell_right), Paragraph("<b>R$ 15.047,71</b>", t_cell_right)],
        [Paragraph("<b>--</b>", t_cell_center), Paragraph("<b>BDI ADOTADO PELA ADMINISTRAÇÃO (25,00%)</b>", t_cell_b), Paragraph("--", t_cell_center), Paragraph("--", t_cell_center), Paragraph("--", t_cell_right), Paragraph("<b>R$ 3.761,93</b>", t_cell_right)],
        [Paragraph("<b>TOTAL</b>", t_cell_center), Paragraph("<b>VALOR TOTAL MÁXIMO ESTIMADO DA CONTRATAÇÃO</b>", t_cell_b), Paragraph("--", t_cell_center), Paragraph("--", t_cell_center), Paragraph("--", t_cell_right), Paragraph("<b>R$ 18.809,64</b>", t_cell_right)],
    ]
    
    t_planilha = Table(planilha_rows, colWidths=[1.1*cm, 7.7*cm, 1.1*cm, 1.8*cm, 2.8*cm, 3.5*cm])
    t_planilha.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#002B49')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#002B49')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
        ('BACKGROUND', (0,-3), (-1,-1), colors.HexColor('#F8FAFC')),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor('#D1FAE5')), # green highlight for total
    ]))
    elements.append(t_planilha)
    elements.append(Spacer(1, 0.25*cm))
    
    # Audit comparison box
    elements.append(Paragraph("<b>PARECER FORENSE: ATESTADO DELVA METAIS (350 M²) VS EXIGÊNCIA DO EDITAL</b>", t_sec))
    elements.append(Spacer(1, 0.1*cm))
    
    audit_data = [
        [
            Paragraph("<b>Conformidade de Quantitativo (Item 8.4, Fls. 27):</b><br/>O edital exige comprovar no mínimo 50% do objeto = <b>127,68 m²</b> de pintura.<br/>O Atestado Delva Metais comprova <b>350,00 m²</b> de pintura e emassamento.<br/><b>STATUS: 100% APTO E COBRE 274% DA EXIGÊNCIA (350 m² >= 127,68 m²).</b>", t_cell),
            Paragraph("<b>Conformidade Jurídica e Operacional:</b><br/>O edital aceita expressamente atestado emitido por pessoa jurídica de <b>direito público ou privado</b>.<br/>Não exige impermeabilização de laje e não exige registro de pessoa jurídica no CREA para a dispensa.<br/><b>RISCO ZERO DE QUESTIONAMENTO OU RECURSO.</b>", t_cell)
        ]
    ]
    t_audit = Table(audit_data, colWidths=[9.0*cm, 9.0*cm])
    t_audit.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,0), colors.HexColor('#ECFDF5')), # green
        ('BOX', (0,0), (0,0), 1, colors.HexColor('#10B981')),
        ('BACKGROUND', (1,0), (1,0), colors.HexColor('#ECFDF5')), # green
        ('BOX', (1,0), (1,0), 1, colors.HexColor('#10B981')),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    elements.append(t_audit)
    
    doc.build(elements)
    print(f"Regenerated Potim Dossier PDF: {pdf_path}")

if __name__ == "__main__":
    generate_dossie_rio_grande()
    generate_dossie_potim()
