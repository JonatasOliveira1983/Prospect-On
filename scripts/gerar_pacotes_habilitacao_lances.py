import os
import json
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether

# Definição das pastas oficiais
OPORTUNIDADES = {
    "OP003": {
        "folder": r"C:\Users\jonat\Desktop\Oportunidades\Base_Forte\OBRAS\01 - FCCR Sao Jose dos Campos - Pintura Cine Santana",
        "codigo": "OP003",
        "orgao": "Fundação Cultural Cassiano Ricardo - FCCR",
        "edital": "PE 90.019/2026 | Edital 018/FCCR/2026 | Proc. nº 1086/SG/2026",
        "objeto": "Prestação de serviços comuns de engenharia para execução de pintura predial interna e externa no Espaço Cine Santana (Patrimônio Histórico Cultural), tratamento de umidade e recomposição de reboco.",
        "sessao": "19/11/2026 às 09:00",
        "portal": "COMPRAS GOV (UASG: 926019)",
        "valor_ref": 325865.24,
        "lance_abertura": 325000.00,
        "lance_alvo": 234622.97, # -28%
        "lucro_alvo": 88832.82,
        "lance_piso": 208553.75, # -36%
        "lucro_piso": 63690.28,
        "art_clausula": "Item 5.15 do Termo de Referência (Supervisão de Engenheiro Civil com ART ativa no CREA)",
        "vistoria_clausula": "Item 5.18 do Termo de Referência (Visita Técnica de Alinhamento a ser realizada APÓS a contratação)",
        "anexo_declaracao": "Anexo II do Edital 018/FCCR/2026 (Declaração Unificada de Habilitação)"
    },
    "OP001": {
        "folder": r"C:\Users\jonat\Desktop\Oportunidades\Base_Forte\OBRAS\03 - Camara Rio Grande da Serra - Pintura e Manutencao de Fachada",
        "codigo": "OP001",
        "orgao": "Câmara Municipal de Rio Grande da Serra",
        "edital": "Pregão Eletrônico nº 003/2026 | Edital PE 040/2025 | Proc. Legislativo 040/2025",
        "objeto": "Contratação de empresa especializada para prestação de serviços de pintura predial interna e externa, impermeabilização completa da cobertura e manutenção predial do Legislativo.",
        "sessao": "23/11/2026 às 10:00",
        "portal": "COMPRAS GOV (UASG: 926955)",
        "valor_ref": 276182.77,
        "lance_abertura": 276000.00,
        "lance_alvo": 193327.94, # -30%
        "lucro_alvo": 82854.83,
        "lance_piso": 171233.32, # -38%
        "lucro_piso": 60760.21,
        "art_clausula": "Item 9.2.1.1 'c' e Item 9.2.1.4 (Responsabilidade Técnica de Engenheiro Civil para Impermeabilização)",
        "vistoria_clausula": "Declaração de Pleno Conhecimento das Condições e Dispensa de Vistoria Prévia",
        "anexo_declaracao": "Item 9.2.2 do Edital PE 040/2025 (Declaração Unificada TCESP)"
    },
    "OP002": {
        "folder": r"C:\Users\jonat\Desktop\Oportunidades\Base_Forte\OBRAS\11 - CDP Potim - Manutencao Predial e Pintura Pavilhoes Administrativos",
        "codigo": "OP002",
        "orgao": "Câmara Municipal de Potim",
        "edital": "Aviso de Contratação nº 16/2026 | Processo Administrativo nº 21/2026",
        "objeto": "Contratação de empresa especializada para execução de serviços de revitalização e pintura institucional do plenário da Câmara Municipal de Potim/SP.",
        "sessao": "25/11/2026 às 09:00",
        "portal": "COMPRAS GOV (UASG: 930269)",
        "valor_ref": 18809.64,
        "lance_abertura": 18800.00,
        "lance_alvo": 15047.71, # -20% (Custo Direto SINAPI)
        "lucro_alvo": 6019.08,
        "lance_piso": 13500.00, # -28%
        "lucro_piso": 4702.41,
        "art_clausula": "Dispensa de ART no certame (Serviço comum de pintura operacional com atestado 350 m²)",
        "vistoria_clausula": "Item 8.3.1 do Termo de Referência (Vistoria estritamente facultativa)",
        "anexo_declaracao": "Item 8.2.1 do Termo de Referência (Habilitação Jurídica, Fiscal e ME/EPP)"
    },
    "OP004": {
        "folder": r"C:\Users\jonat\Desktop\Oportunidades\Base_Forte\OBRAS\OP011 - SSP SP - Pintura Predial Interna 40 BPMI",
        "codigo": "OP004",
        "orgao": "Secretaria da Segurança Pública SP - 40º BPM/I",
        "edital": "Pregão Eletrônico nº 81/2026 | Proc. SSP nº 057.00523110/2026-81",
        "objeto": "Contratação de empresa especializada para execução de serviços de pintura predial de paredes e tetos internos do 1º e 2º pavimentos do Quartel do 40º BPM/I.",
        "sessao": "26/11/2026 às 09:00",
        "portal": "COMPRAS GOV (UASG: 180295)",
        "valor_ref": 65928.99,
        "lance_abertura": 65500.00,
        "lance_alvo": 47468.87, # -28%
        "lucro_alvo": 18460.12,
        "lance_piso": 42194.55, # -36%
        "lucro_piso": 14834.02,
        "art_clausula": "Item 8.26 do Caderno Oficial (Responsabilidade Técnica de Engenheiro Civil no CREA)",
        "vistoria_clausula": "Item 8.25.1 do Caderno Oficial (Declaração Formal subscrita pelo Responsável Técnico)",
        "anexo_declaracao": "Item 8.28 do Caderno Oficial (Declarações de Saúde, Decretos Estaduais e Amianto)"
    }
}

EMPRESA = {
    "razao_social": "BASE FORTE ENGENHARIA E PROJETOS LTDA",
    "nome_fantasia": "BF GROUP",
    "cnpj": "66.646.535/0001-42",
    "ie": "159.645.880.119",
    "im": "Cadastrada no Município de São Paulo/SP",
    "endereco": "Rua Irmã Gabriela, 51, Sala 2 - Cidade Monções, São Paulo/SP - CEP 04571-130",
    "socio": "João Victor Sanches Yarid",
    "cpf_socio": "470.056.898-44",
    "capital_social": "R$ 500.000,00",
    "porte": "EPP (Empresa de Pequeno Porte - LC 123/2006)"
}

def gerar_markdown(op_data):
    md = f"""# PACOTE OFICIAL DE HABILITAÇÃO & ESTRATÉGIA DE LANCES - BASE FORTE
## {op_data['codigo']} - {op_data['orgao']}
### {op_data['edital']}

---

### 1. DADOS CADASTRAIS DA PROPONENTE
- **Razão Social:** {EMPRESA['razao_social']} ({EMPRESA['nome_fantasia']})
- **CNPJ:** {EMPRESA['cnpj']} | **Inscrição Estadual:** {EMPRESA['ie']}
- **Sede Operacional:** {EMPRESA['endereco']}
- **Representante Legal:** {EMPRESA['socio']} (CPF: {EMPRESA['cpf_socio']})
- **Capital Social Integralizado:** {EMPRESA['capital_social']} (Balanço de Abertura 2026 - CRC 1SP230262/O-4)
- **Porte Empresarial:** {EMPRESA['porte']}

---

### 2. DECLARAÇÃO UNIFICADA DE HABILITAÇÃO & REGULARIDADE LEGAL
A empresa **{EMPRESA['razao_social']}**, por intermédio de seu representante legal, declara sob as penas da lei:
1. **Inexistência de Fatos Impeditivos:** Que até a presente data inexistem fatos impeditivos para sua habilitação ou contratação com a Administração Pública.
2. **Cumprimento do Art. 7º, XXXIII da CF:** Que não emprega menor de 18 anos em trabalho noturno, perigoso ou insalubre, e não emprega menor de 16 anos, salvo na condição de aprendiz a partir de 14 anos.
3. **Trabalho Digno:** Que não submete trabalhadores a condições análogas à de escravo ou trabalho degradante.
4. **Reserva Legal de Cargos:** Que cumpre as exigências legais relativas à reserva de cargos para pessoas com deficiência e reabilitados da Previdência Social.
5. **Enquadramento LC 123/2006:** Que cumpre os requisitos legais para a qualificação como Empresa de Pequeno Porte (EPP), não estando enquadrada em qualquer das vedações do § 4º do art. 3º da LC 123/2006.
6. **LGPD & Anticorrupção:** Que cumpre integralmente os preceitos da Lei nº 13.709/2018 (LGPD) e da Lei nº 12.846/2013 (Lei Anticorrupção).

---

### 3. DECLARAÇÃO DE PLENO CONHECIMENTO & VISTORIA TÉCNICA
- **Base Legal:** {op_data['vistoria_clausula']}.
- **Teor:** Declaramos para os devidos fins que temos pleno conhecimento das condições locais, peculiaridades operacionais, especificações técnicas, memoriais descritivos e prazos de execução para cumprimento integral do objeto licitado, assumindo total responsabilidade pela perfeita execução dos serviços no valor cotado, dispensando alegações futuras de desconhecimento.

---

### 4. DECLARAÇÃO DE DISPONIBILIDADE DE RESPONSÁVEL TÉCNICO (ART / CREA)
- **Base Legal:** {op_data['art_clausula']}.
- **Teor:** A **{EMPRESA['razao_social']}** declara que dispõe de Engenheiro Civil legalmente habilitado e registrado no Conselho Regional de Engenharia e Agronomia (CREA), detentor de competência técnica para assumir a Responsabilidade Técnica (RT) pela execução das obras e serviços, responsabilizando-se pela tempestiva emissão e recolhimento da Anotação de Responsabilidade Técnica (ART de Execução) perante o CREA-SP.

---

### 5. MATRIZ TÁTICA DE LANCES & PARÂMETROS FINANCEIROS (SESSÃO PÚBLICA)
| Parâmetro de Disputa | Valor em Reais (R$) | Desconto s/ Edital | Margem Líquida % | Lucro Líquido Previsto |
| :--- | :---: | :---: | :---: | :---: |
| **Valor Estimado Oficial** | **R$ {op_data['valor_ref']:,.2f}** | 0.0% | 35.0% | Referência do Edital |
| **Lance de Abertura** | **R$ {op_data['lance_abertura']:,.2f}** | ~0.3% | 35.0% | Entrada no Sistema |
| **Lance Alvo (Meta de Fechamento)** | **R$ {op_data['lance_alvo']:,.2f}** | **28% a 30%** | **28.0% a 30.0%** | **R$ {op_data['lucro_alvo']:,.2f}** |
| **Lance Piso (Limite Máximo de Stop)** | **R$ {op_data['lance_piso']:,.2f}** | **36% a 38%** | **20.0% a 22.5%** | **R$ {op_data['lucro_piso']:,.2f}** |

> **Instrução Tática ao Operador do Pregão:**
> - Jamais ofertar lances abaixo de **R$ {op_data['lance_piso']:,.2f}** (Piso Absoluto).
> - Buscar a fixação do preço na faixa do **Lance Alvo (R$ {op_data['lance_alvo']:,.2f})**, garantindo a margem líquida homologada pela diretoria.

---

São Paulo/SP, 18 de novembro de 2026.

______________________________________________________
**{EMPRESA['razao_social']}**
{EMPRESA['socio']} • Sócio-Administrador
CPF: {EMPRESA['cpf_socio']}
"""
    return md

def gerar_pdf(op_data, output_path):
    doc = SimpleDocTemplate(
        output_path,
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
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#475569'),
        alignment=1
    )
    
    section_title = ParagraphStyle(
        'SectionTitle',
        parent=normal,
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=13,
        textColor=colors.HexColor('#1E3A8A'),
        spaceBefore=8,
        spaceAfter=4
    )
    
    body_text = ParagraphStyle(
        'BodyText',
        parent=normal,
        fontName='Helvetica',
        fontSize=8.5,
        leading=11.5,
        textColor=colors.HexColor('#1E293B')
    )
    
    table_cell = ParagraphStyle(
        'TableCell',
        parent=normal,
        fontName='Helvetica',
        fontSize=8,
        leading=10,
        textColor=colors.HexColor('#0F172A')
    )
    
    table_header = ParagraphStyle(
        'TableHeader',
        parent=normal,
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10,
        textColor=colors.white
    )

    story = []
    
    # Cabeçalho
    story.append(Paragraph("BASE FORTE ENGENHARIA E PROJETOS LTDA", header_style))
    story.append(Paragraph("CNPJ: 66.646.535/0001-42 • Inscrição Estadual: 159.645.880.119 • Sede: São Paulo/SP", sub_header))
    story.append(Paragraph(f"<b>PACOTE OFICIAL DE HABILITAÇÃO & ESTRATÉGIA TÁTICA DE LANCES</b>", header_style))
    story.append(Paragraph(f"Certame: {op_data['codigo']} — {op_data['orgao']}", sub_header))
    story.append(Paragraph(f"{op_data['edital']} • Sessão: {op_data['sessao']} ({op_data['portal']})", sub_header))
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#1E3A8A'), spaceAfter=8))
    
    # 1. Objeto & Dados da Proponente
    story.append(Paragraph("1. DADOS CADASTRAIS DA PROPONENTE & OBJETO DA LICITAÇÃO", section_title))
    prop_data = [
        [Paragraph(f"<b>Proponente:</b> {EMPRESA['razao_social']} ({EMPRESA['nome_fantasia']})", body_text),
         Paragraph(f"<b>CNPJ:</b> {EMPRESA['cnpj']}", body_text)],
        [Paragraph(f"<b>Representante Legal:</b> {EMPRESA['socio']} (CPF: {EMPRESA['cpf_socio']})", body_text),
         Paragraph(f"<b>Porte:</b> {EMPRESA['porte']}", body_text)],
        [Paragraph(f"<b>Capital Social:</b> {EMPRESA['capital_social']} (Balanço de Abertura 2026)", body_text),
         Paragraph(f"<b>Sede:</b> {EMPRESA['endereco']}", body_text)]
    ]
    t_prop = Table(prop_data, colWidths=[280, 240])
    t_prop.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
        ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(t_prop)
    story.append(Spacer(1, 6))

    # 2. Declaração Unificada de Habilitação
    story.append(Paragraph("2. DECLARAÇÃO UNIFICADA DE HABILITAÇÃO & REGULARIDADE LEGAL", section_title))
    dec_text = (
        f"A empresa <b>{EMPRESA['razao_social']}</b> declara sob as penas da lei que: "
        f"<b>a)</b> Inexistem fatos impeditivos para sua habilitação ou contratação com a Administração Pública; "
        f"<b>b)</b> Não emprega menores de 18 anos em trabalho noturno, perigoso ou insalubre, nem menores de 16 anos em qualquer trabalho, salvo aprendiz (Art. 7º, XXXIII da CF); "
        f"<b>c)</b> Não submete trabalhadores a trabalho análogo ao escravo ou degradante; "
        f"<b>d)</b> Cumpre a reserva legal de cargos para pessoas com deficiência e reabilitados; "
        f"<b>e)</b> Cumpre integralmente os requisitos de enquadramento como Empresa de Pequeno Porte (EPP - LC 123/2006); "
        f"<b>f)</b> Encontra-se em conformidade com as normas da LGPD (Lei 13.709/2018) e Lei Anticorrupção (Lei 12.846/2013)."
    )
    story.append(Paragraph(dec_text, body_text))
    story.append(Spacer(1, 6))

    # 3. Vistoria e Condições Locais
    story.append(Paragraph("3. DECLARAÇÃO DE PLENO CONHECIMENTO & CONDIÇÕES LOCAIS", section_title))
    vis_text = (
        f"Em conformidade com <b>{op_data['vistoria_clausula']}</b>, declaramos que tomamos conhecimento pleno "
        f"de todas as condições locais, especificações técnicas, memoriais descritivos e peculiaridades operacionais da execução "
        f"do objeto, assumindo total responsabilidade pelo cumprimento fiel de todas as obrigações e prazos nos preços cotados."
    )
    story.append(Paragraph(vis_text, body_text))
    story.append(Spacer(1, 6))

    # 4. Responsabilidade Técnica de Engenheiro Civil (ART)
    story.append(Paragraph("4. DECLARAÇÃO DE DISPONIBILIDADE DE ENGENHEIRO CIVIL (ART / CREA)", section_title))
    art_text = (
        f"Em atendimento a <b>{op_data['art_clausula']}</b>, declaramos que dispomos de <b>Engenheiro Civil devidamente registrado e regular perante o CREA</b>, "
        f"com competência legal para assumir a Responsabilidade Técnica (RT) pela execução dos serviços de engenharia civil, "
        f"comprometendo-se a emitir e recolher a devida Anotação de Responsabilidade Técnica (ART de Execução) no CREA-SP."
    )
    story.append(Paragraph(art_text, body_text))
    story.append(Spacer(1, 8))

    # 5. Estratégia de Lances
    story.append(Paragraph("5. MATRIZ TÁTICA DE LANCES & PARÂMETROS FINANCEIROS (SESSÃO PÚBLICA)", section_title))
    lances_table_data = [
        [Paragraph("<b>Parâmetro de Disputa</b>", table_header),
         Paragraph("<b>Valor (R$)</b>", table_header),
         Paragraph("<b>Desconto</b>", table_header),
         Paragraph("<b>Margem Líq.</b>", table_header),
         Paragraph("<b>Lucro Previsto</b>", table_header)],
        [Paragraph("<b>Valor Estimado Oficial</b>", table_cell),
         Paragraph(f"R$ {op_data['valor_ref']:,.2f}", table_cell),
         Paragraph("0.0%", table_cell),
         Paragraph("35.0%", table_cell),
         Paragraph("Referência Edital", table_cell)],
        [Paragraph("<b>Lance de Abertura</b>", table_cell),
         Paragraph(f"R$ {op_data['lance_abertura']:,.2f}", table_cell),
         Paragraph("~0.3%", table_cell),
         Paragraph("35.0%", table_cell),
         Paragraph("Entrada Sistema", table_cell)],
        [Paragraph("<b>Lance Alvo (Meta)</b>", table_cell),
         Paragraph(f"<b>R$ {op_data['lance_alvo']:,.2f}</b>", table_cell),
         Paragraph("<b>28% a 30%</b>", table_cell),
         Paragraph("<b>28% a 30%</b>", table_cell),
         Paragraph(f"<b>R$ {op_data['lucro_alvo']:,.2f}</b>", table_cell)],
        [Paragraph("<b>Lance Piso (STOP LIMIT)</b>", table_cell),
         Paragraph(f"<b>R$ {op_data['lance_piso']:,.2f}</b>", table_cell),
         Paragraph("<b>36% a 38%</b>", table_cell),
         Paragraph("<b>20% a 22.5%</b>", table_cell),
         Paragraph(f"<b>R$ {op_data['lucro_piso']:,.2f}</b>", table_cell)]
    ]
    t_lances = Table(lances_table_data, colWidths=[150, 100, 70, 80, 120])
    t_lances.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E3A8A')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#1E3A8A')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('BACKGROUND', (0,3), (-1,3), colors.HexColor('#ECFDF5')), # Destaque Alvo
        ('BACKGROUND', (0,4), (-1,4), colors.HexColor('#FEF2F2')), # Destaque Piso
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_lances)
    story.append(Spacer(1, 10))

    # Assinatura
    story.append(KeepTogether([
        Paragraph("São Paulo/SP, 18 de novembro de 2026.", sub_header),
        Spacer(1, 15),
        Paragraph("____________________________________________________________", sub_header),
        Paragraph(f"<b>{EMPRESA['razao_social']}</b>", sub_header),
        Paragraph(f"{EMPRESA['socio']} • Sócio-Administrador (CPF: {EMPRESA['cpf_socio']})", sub_header)
    ]))

    doc.build(story)
    print(f"Gerado PDF: {output_path}")

def main():
    for cod, data in OPORTUNIDADES.items():
        folder = data['folder']
        os.makedirs(folder, exist_ok=True)
        
        # 1. Gerar Markdown
        md_content = gerar_markdown(data)
        md_path = os.path.join(folder, "04_Pacote_Habilitacao_e_Lances_Base_Forte.md")
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md_content)
        print(f"Gerado MD: {md_path}")
        
        # 2. Gerar PDF
        pdf_path = os.path.join(folder, "04_Pacote_Habilitacao_e_Lances_Base_Forte.pdf")
        gerar_pdf(data, pdf_path)

if __name__ == "__main__":
    main()
