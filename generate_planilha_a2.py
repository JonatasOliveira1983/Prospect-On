import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

OUT_DIR = r"C:\Users\jonat\Desktop\Oportunidades\Base_Forte\OBRAS\01 - FCCR Sao Jose dos Campos - Pintura Cine Santana"
os.makedirs(OUT_DIR, exist_ok=True)
PDF_PATH = os.path.join(OUT_DIR, "02_OFICIAL_02_PLANILHA_A2_OFICIAL_PREENCHIMENTO_FCCR.pdf")
XLSX_PATH = os.path.join(OUT_DIR, "02_OFICIAL_02_PLANILHA_A2_OFICIAL_PREENCHIMENTO_FCCR.xlsx")

# Data specification exactly from Fls. 65 to 69 of Edital 018/FCCR/2026
ITEMS = [
    # (item_code, desc, un, qtd, cor, espec, is_header)
    ("1.", "Placa da Obra", "", "", "", "", True),
    ("1.1", "Conforme especificação do TR (7,00 m² - resistente a sol e chuva)", "m²", 7.0, "Conforme modelo FCCR", "Resistente a sol e chuva", False),
    
    ("2.", "Proteção do Piso e Rodapé de ladrilho hidráulico", "", "", "", "", True),
    ("2.1", "Papelão pardo conforme TR (Instalação nos corredores da plateia e reaproveitamento em todos os ambientes)", "m²", 120.0, "Pardo", "Papelão ondulado para piso", False),
    ("2.2", "Lona plástica - 294 m² sendo 2 módulos de 77 m² e 2 módulos de 70 m² (Proteção das poltronas e reaproveitamento)", "Vb", 1.0, "Indiferente", "Lona plástica pesada", False),
    
    ("3.", "Proteção das cortinas e demais elementos", "", "", "", "", True),
    ("3.1", "Cortinas (vestimenta, urdimento, tela de projeção, arandelas, luminárias, caixas de som e equipamentos cênicos)", "Vb", 1.0, "-", "Proteção com invólucro adequado", False),
    
    ("4.", "Recuperação da Parede de Drywall do Palco (Ciclorama)", "", "", "", "", True),
    ("4.1", "Instalação da fita junta e nivelamento da face com gesso", "m²", 5.0, "-", "Fita microperfurada + massa p/ gesso", False),
    
    ("5.", "Remoção e execução do reboco das paredes e impermeabilização onde descrito", "", "", "", "", True),
    ("5.1", "Remoção do reboco (plateia + foyer + adm)", "m²", 81.0, "-", "Demolição manual e raspagem", False),
    ("5.2", "Impermeabilização (plateia + foyer)", "m²", 78.0, "-", "Argamassa polimérica / cristalizante", False),
    ("5.3", "Recomposição do reboco chapiscado riscado geométrico (plateia)", "m²", 75.5, "-", "Traço original c/ acabamento riscado", False),
    ("5.4", "Recomposição do reboco chapiscado sem riscado (palco + foyer + adm)", "m²", 25.5, "-", "Traço convencional desempenado", False),
    
    ("6.", "Impermeabilização das Marquises", "", "", "", "", True),
    ("6.1", "Raspagem, limpeza e desinfecção química das superfícies", "Vb", 1.0, "-", "Limpeza mecânica e bactericida", False),
    ("6.2", "Impermeabilização da Marquise frontal e lateral", "Vb", 1.0, "-", "Manta asfáltica / Membrana PU", False),
    
    ("7.", "Pintura Externa", "", "", "", "", True),
    ("7.1 a 7.3", "Elevação Frontal, Elevações Laterais, Fundos e Marquises Frontal/Lateral Plateia (duas faces)", "m²", 873.0, "Luz Costeira (50YY 83/171) - Coral", "Tinta Acrílica Premium Acetinado", False),
    ("7.4", "Detalhes da Fachada Frontal (Frisos e molduras históricas)", "m²", 14.0, "Colheita Dourada (20YY 28/613) - Coral", "Tinta Acrílica Premium Acetinado", False),
    ("7.5 a 7.8", "Sanitários Plateia (Ext.), Camarim Anexo (Ext.), Muros Perimetrais e Convênio Educação (Ext.)", "m²", 648.0, "Branco Iúca (90YY 83/107) - Coral", "Tinta Acrílica Premium Acetinado", False),
    
    ("8.", "Pintura Interna", "", "", "", "", True),
    ("8.1 a 8.3", "Parede nova sala ADM convênio educação, Anexo Sala Casa de Cultura I e Parede ADM Casa de Cultura", "m²", 43.0, "Azul Petróleo (P067) - Suvinil", "Tinta Acrílica Premium Acetinado", False),
    ("8.4 a 8.8", "Nova sala ADM convênio educação, Anexo interno, Paredes ADM, Bilheteria e Paredes do Foyer", "m²", 370.0, "Branco Iúca (90YY 83/107) - Coral", "Tinta Acrílica Premium Acetinado", False),
    ("8.9 a 8.10", "Ciclorama Drywall sobre o palco e Tetos (ADM, Foyer, Ateliê, Bilheteria, Camarim, Sanitários)", "m²", 455.0, "Branco Iúca (90YY 83/107) - Coral", "Tinta Acrílica Premium Acetinado", False),
    ("8.11 a 8.12", "Paredes Internas do Teatro - Plateia e Paredes da Sala Técnica (2º Piso)", "m²", 1090.0, "Estragão (90YY 07/093) - Coral", "Tinta Acrílica Premium Acetinado", False),
    
    ("9.", "Tinta Esmalte à Base de Água", "", "", "", "", True),
    ("9.1", "Portas Internas em Madeira - Acabamento Branco", "m²", 96.0, "Bianco Sereno (95) - Sherwin Williams", "Esmalte Acetinado à Base de Água", False),
    ("9.2", "Porta Interna Verde", "m²", 31.0, "Estragão (90YY 07/093) - Coral", "Esmalte Acetinado à Base de Água", False),
    ("9.3 a 9.4", "Esquadrias Metálicas, Gradil, Portas de Ferro e Testa/Saia do Palco em Madeira", "m²", 81.0, "Preto Absoluto (R756) - Suvinil", "Esmalte Acetinado à Base de Água", False),
    
    ("10.", "Verniz Marítimo", "", "", "", "", True),
    ("10.1", "Portas Frontais Históricas em Madeira (Externas)", "m²", 51.0, "Incolor - Suvinil", "Verniz Marítimo com Filtro Solar", False),
    
    ("11.", "Fundo Preparador (Estimado para regularização e aderência)", "", "", "", "", True),
    ("11.1", "Drywall - Fundo preparador para gesso acartonado", "m²", 3.0, "Renova Gesso/Drywall", "Fundo Acrílico para Drywall", False),
    ("11.2", "Alvenaria degradada ou com umidade saneada", "m²", 100.0, "Fundo Seca Rápido - Suvinil", "Preparador Fosco à Base de Água", False),
    ("11.3", "Madeira", "m²", 96.0, "Fundo Sintético Nivelador", "Fundo Preparador p/ Madeira", False),
    
    ("12.", "Limpeza Geral e Desmobilização", "", "", "", "", True),
    ("12.1", "Limpeza profunda do corredor externo", "m²", 135.0, "-", "Lavagem sob pressão e desincrustante", False),
    ("12.2", "Descarte adequado com caçambas licenciadas e manifesto ambiental", "Vb", 1.0, "-", "Caçambas e CTR ambiental", False),
    ("12.3", "Limpeza predial fina final e entrega técnica da obra", "Vb", 1.0, "-", "Limpeza completa de entrega", False),
]

def generate_excel():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Planilha A-2 Oficial FCCR"
    
    # Styles
    navy = "002B49"
    soft_blue = "E8F1F5"
    gray_header = "D9E1E8"
    border_thin = Border(
        left=Side(style='thin', color='A0A0A0'),
        right=Side(style='thin', color='A0A0A0'),
        top=Side(style='thin', color='A0A0A0'),
        bottom=Side(style='thin', color='A0A0A0')
    )
    border_section = Border(
        left=Side(style='thin', color='002B49'),
        right=Side(style='thin', color='002B49'),
        top=Side(style='medium', color='002B49'),
        bottom=Side(style='medium', color='002B49')
    )
    
    # Title / Metadata
    ws.merge_cells("A1:J1")
    ws["A1"] = "FUNDAÇÃO CULTURAL CASSIANO RICARDO - FCCR"
    ws["A1"].font = Font(name="Arial", size=13, bold=True, color="FFFFFF")
    ws["A1"].fill = PatternFill(start_color=navy, end_color=navy, fill_type="solid")
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    
    ws.merge_cells("A2:J2")
    ws["A2"] = "PREGÃO ELETRÔNICO Nº 90019/2026 | EDITAL 018/FCCR/2026 | PROCESSO Nº 1086/SG/2026 | UASG: 926019"
    ws["A2"].font = Font(name="Arial", size=10, bold=True, color="002B49")
    ws["A2"].fill = PatternFill(start_color=soft_blue, end_color=soft_blue, fill_type="solid")
    ws["A2"].alignment = Alignment(horizontal="center", vertical="center")
    
    ws.merge_cells("A3:J3")
    ws["A3"] = "PLANILHA A-2 OFICIAL DE SERVIÇOS E MATERIAIS - PROPOSTA COMERCIAL (MODELO OBRIGATÓRIO)"
    ws["A3"].font = Font(name="Arial", size=11, bold=True, color="002B49")
    ws["A3"].alignment = Alignment(horizontal="center", vertical="center")
    
    ws.merge_cells("A4:J4")
    ws["A4"] = "Proponente: BASE FORTE ENGENHARIA E SERVIÇOS LTDA. | CNPJ: 66.646.535/0001-42 | Teto Estimado FCCR: R$ 325.865,24"
    ws["A4"].font = Font(name="Arial", size=9, italic=True)
    ws["A4"].alignment = Alignment(horizontal="center", vertical="center")
    
    # Table Headers
    headers = [
        "Item", 
        "Descrição dos Serviços / Área de Intervenção", 
        "Un", 
        "Qtd", 
        "Cor Cód. (COMPHAC)", 
        "Especificação da Tinta / Insumo", 
        "Valor Unit. M.O. (R$)", 
        "Valor Unit. Mat. (R$)", 
        "BDI (%)", 
        "Valor Total (R$)"
    ]
    
    ws.row_dimensions[6].height = 28
    for col_idx, h in enumerate(headers, 1):
        cell = ws.cell(row=6, column=col_idx, value=h)
        cell.font = Font(name="Arial", size=9, bold=True, color="FFFFFF")
        cell.fill = PatternFill(start_color="1B365D", end_color="1B365D", fill_type="solid")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border_thin
        
    current_row = 7
    total_row_indices = []
    
    for item in ITEMS:
        code, desc, un, qtd, cor, espec, is_header = item
        ws.row_dimensions[current_row].height = 22 if is_header else 26
        
        if is_header:
            ws.merge_cells(start_row=current_row, start_column=1, end_row=current_row, end_column=10)
            cell = ws.cell(row=current_row, column=1, value=f"{code} {desc}")
            cell.font = Font(name="Arial", size=9, bold=True, color="002B49")
            cell.fill = PatternFill(start_color="EAECEE", end_color="EAECEE", fill_type="solid")
            cell.alignment = Alignment(horizontal="left", vertical="center")
            cell.border = border_section
        else:
            total_row_indices.append(current_row)
            
            c1 = ws.cell(row=current_row, column=1, value=code)
            c1.alignment = Alignment(horizontal="center", vertical="center")
            c1.font = Font(name="Arial", size=8, bold=True)
            c1.border = border_thin
            
            c2 = ws.cell(row=current_row, column=2, value=desc)
            c2.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
            c2.font = Font(name="Arial", size=8)
            c2.border = border_thin
            
            c3 = ws.cell(row=current_row, column=3, value=un)
            c3.alignment = Alignment(horizontal="center", vertical="center")
            c3.font = Font(name="Arial", size=8)
            c3.border = border_thin
            
            c4 = ws.cell(row=current_row, column=4, value=qtd)
            c4.alignment = Alignment(horizontal="right", vertical="center")
            c4.font = Font(name="Arial", size=8)
            c4.number_format = "#,##0.00" if isinstance(qtd, float) and not qtd.is_integer() else "#,##0"
            c4.border = border_thin
            
            c5 = ws.cell(row=current_row, column=5, value=cor)
            c5.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
            c5.font = Font(name="Arial", size=8)
            c5.border = border_thin
            
            c6 = ws.cell(row=current_row, column=6, value=espec)
            c6.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
            c6.font = Font(name="Arial", size=8)
            c6.border = border_thin
            
            # User fillable columns
            # G: Unit MO, H: Unit Mat, I: BDI %, J: Total
            c7 = ws.cell(row=current_row, column=7) # Unit MO
            c7.alignment = Alignment(horizontal="right", vertical="center")
            c7.font = Font(name="Arial", size=8, bold=True, color="000080")
            c7.number_format = "R$ #,##0.00"
            c7.border = border_thin
            c7.fill = PatternFill(start_color="FFFFE0", end_color="FFFFE0", fill_type="solid") # light yellow fill for editable
            
            c8 = ws.cell(row=current_row, column=8) # Unit Mat
            c8.alignment = Alignment(horizontal="right", vertical="center")
            c8.font = Font(name="Arial", size=8, bold=True, color="000080")
            c8.number_format = "R$ #,##0.00"
            c8.border = border_thin
            c8.fill = PatternFill(start_color="FFFFE0", end_color="FFFFE0", fill_type="solid")
            
            c9 = ws.cell(row=current_row, column=9) # BDI %
            c9.alignment = Alignment(horizontal="right", vertical="center")
            c9.font = Font(name="Arial", size=8)
            c9.number_format = "0.00%"
            c9.border = border_thin
            c9.fill = PatternFill(start_color="FFFFE0", end_color="FFFFE0", fill_type="solid")
            
            # Formula: = D_row * (G_row + H_row) * (1 + I_row)
            c10 = ws.cell(row=current_row, column=10)
            c10.value = f"=D{current_row}*(G{current_row}+H{current_row})*(1+I{current_row})"
            c10.alignment = Alignment(horizontal="right", vertical="center")
            c10.font = Font(name="Arial", size=8, bold=True)
            c10.number_format = "R$ #,##0.00"
            c10.border = border_thin
            c10.fill = PatternFill(start_color="F2F4F4", end_color="F2F4F4", fill_type="solid")
            
        current_row += 1
        
    # Totals Row
    current_row += 1
    ws.merge_cells(start_row=current_row, start_column=1, end_row=current_row, end_column=6)
    c_tot_label = ws.cell(row=current_row, column=1, value="VALOR GLOBAL TOTAL DA PROPOSTA (R$):")
    c_tot_label.alignment = Alignment(horizontal="right", vertical="center")
    c_tot_label.font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
    c_tot_label.fill = PatternFill(start_color=navy, end_color=navy, fill_type="solid")
    
    # Empty for cols 7, 8, 9
    for c in range(7, 10):
        cell = ws.cell(row=current_row, column=c)
        cell.fill = PatternFill(start_color=navy, end_color=navy, fill_type="solid")
        cell.border = border_thin
        
    sum_formula = "+".join([f"J{r}" for r in total_row_indices])
    c_grand = ws.cell(row=current_row, column=10, value=f"={sum_formula}")
    c_grand.alignment = Alignment(horizontal="right", vertical="center")
    c_grand.font = Font(name="Arial", size=11, bold=True, color="FFFFFF")
    c_grand.number_format = "R$ #,##0.00"
    c_grand.fill = PatternFill(start_color="B03A2E", end_color="B03A2E", fill_type="solid") # Dark red for highlight
    c_grand.border = border_thin
    
    # Signature block
    current_row += 3
    ws.merge_cells(start_row=current_row, start_column=2, end_row=current_row, end_column=5)
    ws.merge_cells(start_row=current_row, start_column=7, end_row=current_row, end_column=9)
    ws.cell(row=current_row, column=2, value="_____________________________________________").alignment = Alignment(horizontal="center")
    ws.cell(row=current_row, column=7, value="_____________________________________________").alignment = Alignment(horizontal="center")
    
    current_row += 1
    ws.merge_cells(start_row=current_row, start_column=2, end_row=current_row, end_column=5)
    ws.merge_cells(start_row=current_row, start_column=7, end_row=current_row, end_column=9)
    ws.cell(row=current_row, column=2, value="BASE FORTE ENGENHARIA E SERVIÇOS LTDA.").alignment = Alignment(horizontal="center")
    ws.cell(row=current_row, column=2).font = Font(name="Arial", size=8, bold=True)
    ws.cell(row=current_row, column=7, value="RESPONSÁVEL TÉCNICO (CREA / CAU)").alignment = Alignment(horizontal="center")
    ws.cell(row=current_row, column=7).font = Font(name="Arial", size=8, bold=True)
    
    # Column widths
    ws.column_dimensions['A'].width = 8
    ws.column_dimensions['B'].width = 38
    ws.column_dimensions['C'].width = 6
    ws.column_dimensions['D'].width = 8
    ws.column_dimensions['E'].width = 24
    ws.column_dimensions['F'].width = 28
    ws.column_dimensions['G'].width = 16
    ws.column_dimensions['H'].width = 16
    ws.column_dimensions['I'].width = 10
    ws.column_dimensions['J'].width = 18
    
    wb.save(XLSX_PATH)
    print(f"Excel saved successfully at: {XLSX_PATH}")

def generate_pdf():
    # Landscape A4 for wide table presentation
    doc = SimpleDocTemplate(
        PDF_PATH,
        pagesize=landscape(A4),
        leftMargin=1.2*cm,
        rightMargin=1.2*cm,
        topMargin=1.2*cm,
        bottomMargin=1.2*cm
    )
    
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        alignment=1,
        textColor=colors.HexColor('#002B49')
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        alignment=1,
        textColor=colors.HexColor('#333333')
    )
    
    cell_hdr = ParagraphStyle(
        'CellHdr',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7,
        leading=9,
        alignment=1,
        textColor=colors.white
    )
    
    cell_desc = ParagraphStyle(
        'CellDesc',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=6.5,
        leading=8.5,
        textColor=colors.black
    )
    
    cell_desc_sec = ParagraphStyle(
        'CellDescSec',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.5,
        leading=9.5,
        textColor=colors.HexColor('#002B49')
    )
    
    cell_center = ParagraphStyle(
        'CellCenter',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=6.5,
        leading=8.5,
        alignment=1,
        textColor=colors.black
    )
    
    cell_right = ParagraphStyle(
        'CellRight',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=6.5,
        leading=8.5,
        alignment=2,
        textColor=colors.black
    )
    
    elements = []
    
    # Header block
    elements.append(Paragraph("FUNDAÇÃO CULTURAL CASSIANO RICARDO - FCCR", title_style))
    elements.append(Paragraph("PREGÃO ELETRÔNICO Nº 90019/2026 | EDITAL 018/FCCR/2026 | PROCESSO Nº 1086/SG/2026 | UASG: 926019", subtitle_style))
    elements.append(Paragraph("<b>PLANILHA A-2 OFICIAL DE SERVIÇOS E MATERIAIS PARA PREENCHIMENTO DA PROPOSTA</b> (Item 12 do TR)", subtitle_style))
    elements.append(Paragraph("Objeto: Pintura Predial Interna e Externa no Espaço Cine Santana (Patrimônio Histórico Municipal) com Tratamento de Reboco e Umidade", subtitle_style))
    elements.append(Paragraph("Proponente: <b>BASE FORTE ENGENHARIA E SERVIÇOS LTDA.</b> | CNPJ: 66.646.535/0001-42 | Valor Máximo Estimado FCCR: R$ 325.865,24", subtitle_style))
    elements.append(Spacer(1, 0.25*cm))
    
    # Table headers
    headers = [
        Paragraph("<b>Item</b>", cell_hdr),
        Paragraph("<b>Descrição dos Serviços / Área de Intervenção</b>", cell_hdr),
        Paragraph("<b>Un</b>", cell_hdr),
        Paragraph("<b>Qtd</b>", cell_hdr),
        Paragraph("<b>Cor Cód. (COMPHAC)</b>", cell_hdr),
        Paragraph("<b>Especificação da Tinta / Insumo</b>", cell_hdr),
        Paragraph("<b>Valor Unit. M.O. (R$)</b>", cell_hdr),
        Paragraph("<b>Valor Unit. Mat. (R$)</b>", cell_hdr),
        Paragraph("<b>BDI (%)</b>", cell_hdr),
        Paragraph("<b>Valor Total (R$)</b>", cell_hdr)
    ]
    
    table_data = [headers]
    table_styles = [
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#002B49')),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#D0D0D0')),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#002B49')),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]
    
    row_num = 1
    for item in ITEMS:
        code, desc, un, qtd, cor, espec, is_header = item
        if is_header:
            row = [
                Paragraph(f"<b>{code}</b>", cell_desc_sec),
                Paragraph(f"<b>{desc.upper()}</b>", cell_desc_sec),
                "", "", "", "", "", "", "", ""
            ]
            table_styles.append(('SPAN', (1, row_num), (9, row_num)))
            table_styles.append(('BACKGROUND', (0, row_num), (-1, row_num), colors.HexColor('#E8EDF2')))
            table_styles.append(('LINEBELOW', (0, row_num), (-1, row_num), 1, colors.HexColor('#002B49')))
        else:
            qtd_str = f"{qtd:,.2f}" if isinstance(qtd, float) and not qtd.is_integer() else f"{qtd:,.0f}"
            row = [
                Paragraph(code, cell_center),
                Paragraph(desc, cell_desc),
                Paragraph(un, cell_center),
                Paragraph(qtd_str, cell_right),
                Paragraph(cor, cell_desc),
                Paragraph(espec, cell_desc),
                Paragraph("[ Preencher ]", cell_center),
                Paragraph("[ Preencher ]", cell_center),
                Paragraph("[ Preencher ]", cell_center),
                Paragraph("[ Preencher ]", cell_center),
            ]
            # Light yellow background for fillable columns (6, 7, 8, 9)
            table_styles.append(('BACKGROUND', (6, row_num), (9, row_num), colors.HexColor('#FFFDE7')))
        
        table_data.append(row)
        row_num += 1
        
    # Summary Row
    summary_row = [
        "",
        Paragraph("<b>VALOR TOTAL GLOBAL DA PROPOSTA (M.O. + MATERIAIS + BDI):</b>", cell_desc_sec),
        "", "", "", "",
        Paragraph("<b>[ Preencher ]</b>", cell_center),
        Paragraph("<b>[ Preencher ]</b>", cell_center),
        Paragraph("<b>[ Preencher ]</b>", cell_center),
        Paragraph("<b>R$ ____________</b>", cell_center)
    ]
    table_styles.append(('SPAN', (1, row_num), (5, row_num)))
    table_styles.append(('BACKGROUND', (0, row_num), (-1, row_num), colors.HexColor('#D4EFDF')))
    table_styles.append(('BOX', (0, row_num), (-1, row_num), 1.5, colors.HexColor('#196F3D')))
    table_data.append(summary_row)
    
    # Column widths (Total width: 27.3 cm)
    col_widths = [1.2*cm, 6.2*cm, 0.9*cm, 1.2*cm, 4.3*cm, 4.7*cm, 2.2*cm, 2.2*cm, 1.6*cm, 2.8*cm]
    
    t = Table(table_data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle(table_styles))
    elements.append(t)
    
    elements.append(Spacer(1, 0.3*cm))
    
    # Declarations and signatures
    sig_p_left = ParagraphStyle('SigLeft', parent=styles['Normal'], fontName='Helvetica', fontSize=7, leading=9, alignment=1)
    sig_p_right = ParagraphStyle('SigRight', parent=styles['Normal'], fontName='Helvetica', fontSize=7, leading=9, alignment=1)
    
    sig_data = [
        [
            Paragraph("____________________________________________________________<br/><b>BASE FORTE ENGENHARIA E SERVIÇOS LTDA.</b><br/>Representante Legal: Jonatas / Diretoria Executiva<br/>CNPJ: 66.646.535/0001-42", sig_p_left),
            Paragraph("____________________________________________________________<br/><b>RESPONSÁVEL TÉCNICO DE ENGENHARIA</b><br/>Engenheiro Civil / Arquiteto e Urbanista<br/>Registro CREA / CAU: ________________________", sig_p_right),
        ]
    ]
    sig_table = Table(sig_data, colWidths=[13.5*cm, 13.5*cm])
    sig_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 10),
    ]))
    
    elements.append(KeepTogether(sig_table))
    
    doc.build(elements)
    print(f"PDF saved successfully at: {PDF_PATH}")

if __name__ == "__main__":
    generate_excel()
    generate_pdf()
