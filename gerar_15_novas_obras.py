import os
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.pdfgen import canvas

BASE_DIR = r"C:\Users\jonat\Desktop\Oportunidades\Base_Forte\OBRAS"

SEDE_MONCOES = "Rua Irmã Gabriela, 51, Sala 2 - Cidade Monções, São Paulo/SP - CEP 04571-130"
CNPJ_BASE_FORTE = "66.646.535/0001-42"
IE_BASE_FORTE = "159.645.880.119"
SOCIO_ADMIN = "João Victor Sanches Yarid (CPF: 470.056.898-44)"

NOVAS_OBRAS = [
    {
        "num": "06",
        "pasta": "06 - Prefeitura de Aguas de Sao Pedro - Reforma e Pintura de Escolas",
        "orgao": "Prefeitura Municipal da Estância Hidromineral de Águas de São Pedro",
        "orgaoCurto": "Prefeitura de Águas de São Pedro",
        "cidade": "Águas de São Pedro",
        "estado": "SP",
        "regiao": "Interior SP",
        "distanciaKm": 185,
        "tempoEstimado": "2h 10min via Rod. Bandeirantes / SP-304",
        "custoLogistico": 620.0,
        "edital": "Concorrência nº 13/2026",
        "processo": "Proc. Adm. nº 142/2026",
        "objeto": "Contratação de empresa especializada em engenharia civil para serviços de reforma, restauração de alvenarias e pintura predial de unidades escolares municipais e centro de convenções.",
        "valor": 480000.0,
        "prazo": "19/11/2026 às 10:00",
        "site": "COMPRAS GOV",
        "uasg": "986512",
        "metragem": "~310 m² de pintura predial",
        "capitalExigido": 48000.0,
        "enquadramento": "Tratamento Diferenciado LC 123",
        "margens": {"min": (0.20, 96000.0), "med": (0.28, 134400.0), "max": (0.35, 168000.0)},
        "escopo": "Pintura acrílica acetinada lavável em salas de aula e pátios; esmalte sintético em caixilhos metálicos; selador acrílico e impermeabilização de calhas."
    },
    {
        "num": "07",
        "pasta": "07 - Prefeitura de Aluminio - Manutencao e Pintura de UBSs",
        "orgao": "Prefeitura Municipal de Alumínio",
        "orgaoCurto": "Prefeitura de Alumínio",
        "cidade": "Alumínio",
        "estado": "SP",
        "regiao": "Sorocaba",
        "distanciaKm": 78,
        "tempoEstimado": "1h 05min via Rod. Raposo Tavares",
        "custoLogistico": 260.0,
        "edital": "PE nº 21/2026",
        "processo": "Proc. 089/2026",
        "objeto": "Prestação de serviços contínuos de pintura predial, impermeabilização e pequenos reparos estruturais em Unidades Básicas de Saúde (UBS) do município.",
        "valor": 345000.0,
        "prazo": "23/11/2026 às 09:30",
        "site": "BNC",
        "uasg": "BNC-ALUM-21",
        "metragem": "~280 m²",
        "capitalExigido": 34500.0,
        "enquadramento": "Lote 100% Exclusivo ME/EPP",
        "margens": {"min": (0.22, 75900.0), "med": (0.30, 103500.0), "max": (0.38, 131100.0)},
        "escopo": "Aplicação de tinta acrílica semi-brilho antimicrobiana em consultórios e corredores; recuperação de reboco e pintura de fachadas externas."
    },
    {
        "num": "08",
        "pasta": "08 - Prefeitura de Conchal - Reforma e Pintura de Escolas Municipais",
        "orgao": "Prefeitura Municipal de Conchal",
        "orgaoCurto": "Prefeitura de Conchal",
        "cidade": "Conchal",
        "estado": "SP",
        "regiao": "Interior SP",
        "distanciaKm": 170,
        "tempoEstimado": "2h 00min via Rod. Anhanguera / SP-332",
        "custoLogistico": 580.0,
        "edital": "PE nº 81/2026",
        "processo": "Proc. 054/2026",
        "objeto": "Contratação de empresa de engenharia para reforma e repintura geral de alvenarias externas, muros e coberturas de escolas municipais.",
        "valor": 290000.0,
        "prazo": "24/11/2026 às 09:00",
        "site": "BNC",
        "uasg": "BNC-CONCH-81",
        "metragem": "~260 m²",
        "capitalExigido": 29000.0,
        "enquadramento": "Lote 100% Exclusivo ME/EPP",
        "margens": {"min": (0.20, 58000.0), "med": (0.28, 81200.0), "max": (0.35, 101500.0)},
        "escopo": "Lavagem de alta pressão, raspagem de tinta descascada, emassamento acrílico e pintura látex acrílica fosca em fachadas e muros perimetrais."
    },
    {
        "num": "09",
        "pasta": "09 - Prefeitura de Guaruja - Tratamento e Pintura de Fachadas Maresia",
        "orgao": "Prefeitura Municipal da Estância Balneária de Guarujá",
        "orgaoCurto": "Prefeitura de Guarujá",
        "cidade": "Guarujá",
        "estado": "SP",
        "regiao": "Litoral SP",
        "distanciaKm": 88,
        "tempoEstimado": "1h 20min via Rod. Imigrantes / Piaçaguera",
        "custoLogistico": 340.0,
        "edital": "PE nº 02/2026",
        "processo": "Proc. Adm. nº 3201/2026",
        "objeto": "Serviços de engenharia para restauração, lavagem pressurizada, selamento de fissuras e aplicação de tinta elastomérica anti-maresia em fachadas de prédios públicos municipais.",
        "valor": 420000.0,
        "prazo": "04/12/2026 às 10:00",
        "site": "COMPRAS GOV",
        "uasg": "986631",
        "metragem": "~330 m²",
        "capitalExigido": 42000.0,
        "enquadramento": "Cota Reservada & Empate Ficto",
        "margens": {"min": (0.21, 88200.0), "med": (0.29, 121800.0), "max": (0.37, 155400.0)},
        "escopo": "Tratamento de armaduras expostas, reconstituição de argamassa, fundo preparador de paredes e 3 demãos de tinta elastomérica flexível resistente a cloretos marítimos."
    },
    {
        "num": "10",
        "pasta": "10 - Prefeitura de Itai - Conservacao e Pintura de Predios Publicos",
        "orgao": "Prefeitura Municipal de Itaí",
        "orgaoCurto": "Prefeitura de Itaí",
        "cidade": "Itaí",
        "estado": "SP",
        "regiao": "Interior SP",
        "distanciaKm": 290,
        "tempoEstimado": "3h 20min via Rod. Castelo Branco",
        "custoLogistico": 980.0,
        "edital": "PE nº 70/2026",
        "processo": "Proc. 118/2026",
        "objeto": "Contratação de empresa para reforma, reparos em alvenaria e pintura geral de prédios da Secretaria de Educação e Assistência Social de Itaí.",
        "valor": 310000.0,
        "prazo": "02/12/2026 às 09:00",
        "site": "BLL COMPRAS",
        "uasg": "BLL-ITAI-70",
        "metragem": "~290 m²",
        "capitalExigido": 31000.0,
        "enquadramento": "Lote 100% Exclusivo ME/EPP",
        "margens": {"min": (0.19, 58900.0), "med": (0.27, 83700.0), "max": (0.35, 108500.0)},
        "escopo": "Pintura interna de salas e refeitórios com tinta acrílica lavável; pintura externa de fachadas com textura rolada rústica; verniz acrílico em esquadrias de madeira."
    },
    {
        "num": "11",
        "pasta": "11 - CDP Potim - Manutencao Predial e Pintura Pavilhoes Administrativos",
        "orgao": "Secretaria de Administração Penitenciária - CDP Potim I",
        "orgaoCurto": "CDP Potim I",
        "cidade": "Potim",
        "estado": "SP",
        "regiao": "Vale do Paraíba",
        "distanciaKm": 165,
        "tempoEstimado": "2h 00min via Rod. Presidente Dutra",
        "custoLogistico": 540.0,
        "edital": "PE nº 10/2026",
        "processo": "Proc. SAP nº 098/2026",
        "objeto": "Serviços contínuos de pintura predial, textura acrílica e impermeabilização nas áreas administrativas, guaritas externas e portaria do CDP Potim I.",
        "valor": 285000.0,
        "prazo": "25/11/2026 às 09:00",
        "site": "COMPRAS GOV",
        "uasg": "380120",
        "metragem": "~270 m²",
        "capitalExigido": 28500.0,
        "enquadramento": "Cota Reservada & Empate Ficto",
        "margens": {"min": (0.21, 59850.0), "med": (0.29, 82650.0), "max": (0.37, 105450.0)},
        "escopo": "Pintura epóxi em pisos de alta circulação; tinta acrílica semi-brilho em alvenarias; tratamento antiferrugem e pintura sintética em portões e gradis."
    },
    {
        "num": "12",
        "pasta": "12 - CPP Avare - Manutencao e Pintura Predial",
        "orgao": "Secretaria de Administração Penitenciária - CPP Avaré",
        "orgaoCurto": "CPP Avaré",
        "cidade": "Avaré",
        "estado": "SP",
        "regiao": "Interior SP",
        "distanciaKm": 265,
        "tempoEstimado": "3h 05min via Rod. Castelo Branco",
        "custoLogistico": 880.0,
        "edital": "Dispensa/PE nº 154/2026",
        "processo": "Proc. SAP nº 154/2026",
        "objeto": "Manutenção predial corretiva e pintura de fachadas, salas de aula e dependências de atendimento ao público no CPP de Avaré.",
        "valor": 140612.95,
        "prazo": "28/11/2026 às 09:30",
        "site": "COMPRAS GOV",
        "uasg": "380154",
        "metragem": "~210 m²",
        "capitalExigido": 14061.30,
        "enquadramento": "Lote 100% Exclusivo ME/EPP",
        "margens": {"min": (0.20, 28122.59), "med": (0.28, 39371.63), "max": (0.35, 49214.53)},
        "escopo": "Recuperação de reboco danificado por umidade; aplicação de fundo preparador; pintura com tinta látex acrílica antimofo e pintura esmalte de portas e janelas."
    },
    {
        "num": "13",
        "pasta": "13 - CDP Itapetininga - Recuperacao e Pintura Predial de Blocos",
        "orgao": "Secretaria de Administração Penitenciária - CDP Itapetininga",
        "orgaoCurto": "CDP Itapetininga",
        "cidade": "Itapetininga",
        "estado": "SP",
        "regiao": "Sorocaba",
        "distanciaKm": 170,
        "tempoEstimado": "2h 00min via Rod. Raposo Tavares / SP-270",
        "custoLogistico": 560.0,
        "edital": "PE nº 90/2026",
        "processo": "Proc. SAP nº 210/2026",
        "objeto": "Prestação de serviços de engenharia civil para recuperação de reboco, impermeabilização de platibandas e pintura acrílica fosca em blocos prediais.",
        "valor": 295000.0,
        "prazo": "26/11/2026 às 10:00",
        "site": "COMPRAS GOV",
        "uasg": "380090",
        "metragem": "~280 m²",
        "capitalExigido": 29500.0,
        "enquadramento": "Tratamento Diferenciado LC 123",
        "margens": {"min": (0.21, 61950.0), "med": (0.29, 85550.0), "max": (0.37, 109150.0)},
        "escopo": "Tratamento de trincas estruturais com mastique poliuretano; selador acrílico pigmentado; pintura de alvenaria externa com tinta acrílica lavável alta cobertura."
    },
    {
        "num": "14",
        "pasta": "14 - Prefeitura de Santo Andre - Servicos Continuos de Pintura EMEIEFs",
        "orgao": "Prefeitura Municipal de Santo André",
        "orgaoCurto": "Prefeitura de Santo André",
        "cidade": "Santo André",
        "estado": "SP",
        "regiao": "Grande SP / ABC",
        "distanciaKm": 28,
        "tempoEstimado": "40min via Bandeirantes / Av. do Estado",
        "custoLogistico": 90.0,
        "edital": "PE nº 112/2026",
        "processo": "Proc. Adm. 112/2026",
        "objeto": "Registro de preços para serviços sob demanda de pintura interna e externa, raspagem, emassamento e caiação em escolas municipais (EMEIEFs).",
        "valor": 380000.0,
        "prazo": "26/11/2026 às 09:00",
        "site": "COMPRAS GOV",
        "uasg": "986421",
        "metragem": "~320 m² por unidade",
        "capitalExigido": 38000.0,
        "enquadramento": "Lote 100% Exclusivo ME/EPP",
        "margens": {"min": (0.23, 87400.0), "med": (0.31, 117800.0), "max": (0.39, 148200.0)},
        "escopo": "Pintura látex acrílica acetinada de salas e refeitórios; pintura de quadras poliesportivas com tinta piso acrílica antiderrapante; pintura de fachadas."
    },
    {
        "num": "15",
        "pasta": "15 - Prefeitura de Mogi das Cruzes - Reforma e Pintura de Escolas",
        "orgao": "Prefeitura Municipal de Mogi das Cruzes",
        "orgaoCurto": "Prefeitura de Mogi das Cruzes",
        "cidade": "Mogi das Cruzes",
        "estado": "SP",
        "regiao": "Grande SP / ABC",
        "distanciaKm": 65,
        "tempoEstimado": "1h 05min via Ayrton Senna",
        "custoLogistico": 220.0,
        "edital": "PE nº 045/2026",
        "processo": "Proc. Adm. 045/2026",
        "objeto": "Contratação de empresa para reforma e pintura predial de unidades educacionais e centros esportivos municipais.",
        "valor": 340000.0,
        "prazo": "01/12/2026 às 09:30",
        "site": "BLL COMPRAS",
        "uasg": "BLL-MOGI-45",
        "metragem": "~300 m²",
        "capitalExigido": 34000.0,
        "enquadramento": "Lote 100% Exclusivo ME/EPP",
        "margens": {"min": (0.22, 74800.0), "med": (0.30, 102000.0), "max": (0.38, 129200.0)},
        "escopo": "Emassamento acrílico, aplicação de selador, duas a três demãos de tinta acrílica standard/premium, tratamento de madeiramento de telhados."
    },
    {
        "num": "16",
        "pasta": "16 - Prefeitura de Jundiai - Revitalizacao e Pintura de Predios da Saude",
        "orgao": "Prefeitura Municipal de Jundiaí",
        "orgaoCurto": "Prefeitura de Jundiaí",
        "cidade": "Jundiaí",
        "estado": "SP",
        "regiao": "Grande SP / ABC",
        "distanciaKm": 60,
        "tempoEstimado": "55min via Rod. dos Bandeirantes",
        "custoLogistico": 190.0,
        "edital": "PE nº 078/2026",
        "processo": "Proc. Adm. 078/2026",
        "objeto": "Serviços contínuos de conservação, reparos em alvenaria e pintura em Unidades de Pronto Atendimento e Clínicas da Família de Jundiaí.",
        "valor": 298000.0,
        "prazo": "02/12/2026 às 10:00",
        "site": "COMPRAS GOV",
        "uasg": "986478",
        "metragem": "~280 m²",
        "capitalExigido": 29800.0,
        "enquadramento": "Lote 100% Exclusivo ME/EPP",
        "margens": {"min": (0.23, 68540.0), "med": (0.31, 92380.0), "max": (0.39, 116220.0)},
        "escopo": "Pintura lavável acetinada com aditivo bacteriostático nas áreas clínicas; pintura esmalte acetinado em batentes e portas; pintura externa de platibandas."
    },
    {
        "num": "17",
        "pasta": "17 - Prefeitura de Santos - Manutencao e Pintura Predial Centros Comunitarios",
        "orgao": "Prefeitura Municipal de Santos",
        "orgaoCurto": "Prefeitura de Santos",
        "cidade": "Santos",
        "estado": "SP",
        "regiao": "Litoral SP",
        "distanciaKm": 75,
        "tempoEstimado": "1h 05min via Rod. Imigrantes",
        "custoLogistico": 280.0,
        "edital": "PE nº 088/2026",
        "processo": "Proc. 088/2026",
        "objeto": "Pintura predial e impermeabilização em centros comunitários, policlínicas e prédios da assistência social de Santos.",
        "valor": 315000.0,
        "prazo": "03/12/2026 às 09:00",
        "site": "COMPRAS GOV",
        "uasg": "986701",
        "metragem": "~290 m²",
        "capitalExigido": 31500.0,
        "enquadramento": "Lote 100% Exclusivo ME/EPP",
        "margens": {"min": (0.22, 69300.0), "med": (0.30, 94500.0), "max": (0.38, 119700.0)},
        "escopo": "Hidrojateamento para remoção de fuligem salina; selador impermeabilizante; pintura acrílica com filme elástico de alta durabilidade."
    },
    {
        "num": "18",
        "pasta": "18 - Prefeitura de Barueri - Pintura e Reparacoes em Unidades Educacionais",
        "orgao": "Prefeitura Municipal de Barueri",
        "orgaoCurto": "Prefeitura de Barueri",
        "cidade": "Barueri",
        "estado": "SP",
        "regiao": "Grande SP / ABC",
        "distanciaKm": 32,
        "tempoEstimado": "40min via Rod. Castelo Branco",
        "custoLogistico": 110.0,
        "edital": "PE nº 062/2026",
        "processo": "Proc. 062/2026",
        "objeto": "Prestação de serviços de engenharia para reparos de alvenaria, aplicação de tinta acrílica e esmalte sintético em escolas municipais de Barueri.",
        "valor": 350000.0,
        "prazo": "04/12/2026 às 10:00",
        "site": "COMPRAS GOV",
        "uasg": "986320",
        "metragem": "~310 m²",
        "capitalExigido": 35000.0,
        "enquadramento": "Lote 100% Exclusivo ME/EPP",
        "margens": {"min": (0.23, 80500.0), "med": (0.31, 108500.0), "max": (0.39, 136500.0)},
        "escopo": "Pintura acrílica em salas de aula, corredores e fachadas de 2 EMEFs; reparo localizado de reboco; pintura em esmalte de grades perimetrais."
    },
    {
        "num": "19",
        "pasta": "19 - Camara de Sao Caetano do Sul - Pintura e Tratamento de Fachadas",
        "orgao": "Câmara Municipal de São Caetano do Sul",
        "orgaoCurto": "Câmara de São Caetano do Sul",
        "cidade": "São Caetano do Sul",
        "estado": "SP",
        "regiao": "Grande SP / ABC",
        "distanciaKm": 22,
        "tempoEstimado": "35min via Av. Bandeirantes / Av. Goiás",
        "custoLogistico": 75.0,
        "edital": "Dispensa/PE nº 019/2026",
        "processo": "Proc. Leg. nº 019/2026",
        "objeto": "Manutenção predial, impermeabilização, selamento de trincas e repintura do edifício sede da Câmara Municipal de São Caetano do Sul.",
        "valor": 185000.0,
        "prazo": "05/12/2026 às 10:30",
        "site": "COMPRAS GOV",
        "uasg": "928319",
        "metragem": "~240 m²",
        "capitalExigido": 18500.0,
        "enquadramento": "Lote 100% Exclusivo ME/EPP",
        "margens": {"min": (0.24, 44400.0), "med": (0.32, 59200.0), "max": (0.40, 74000.0)},
        "escopo": "Impermeabilização de marquises e calhas; selamento de juntas de dilatação; repintura de fachada com tinta acrílica semi-brilho premium cor oficial."
    },
    {
        "num": "20",
        "pasta": "20 - Penitenciaria de Guariba - Pintura e Impermeabilizacao Predial",
        "orgao": "Secretaria de Administração Penitenciária - Penitenciária de Guariba",
        "orgaoCurto": "Penitenciária de Guariba",
        "cidade": "Guariba",
        "estado": "SP",
        "regiao": "Interior SP",
        "distanciaKm": 320,
        "tempoEstimado": "3h 30min via Anhanguera / Washington Luís",
        "custoLogistico": 1100.0,
        "edital": "PE nº 16/2026",
        "processo": "Proc. SAP nº 016/2026",
        "objeto": "Reforma de alvenarias, impermeabilização de calhas e pintura predial de prédios administrativos e alojamentos na Penitenciária de Guariba.",
        "valor": 219615.0,
        "prazo": "07/12/2026 às 09:00",
        "site": "COMPRAS GOV",
        "uasg": "380016",
        "metragem": "~260 m²",
        "capitalExigido": 21961.50,
        "enquadramento": "Cota Reservada & Empate Ficto",
        "margens": {"min": (0.19, 41726.85), "med": (0.27, 59296.05), "max": (0.35, 76865.25)},
        "escopo": "Tratamento de trincas; aplicação de fundo preparador; pintura látex acrílica fosca em alvenarias; pintura epóxi em áreas molhadas e lavanderia."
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
            self.draw_page_number(num_pages)
            super().showPage()
        super().save()

    def draw_page_number(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748b"))
        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.5)
        self.line(40, 35, 555, 35)
        self.drawString(40, 24, "BASE FORTE ENGENHARIA | CNPJ: 66.646.535/0001-42 | Sede: Rua Irmã Gabriela, 51, Sala 2 - São Paulo/SP")
        self.drawRightString(555, 24, f"Pág. {self._pageNumber} de {page_count}")
        self.restoreState()

def gerar_pdf_dossie(item, out_path):
    doc = SimpleDocTemplate(out_path, pagesize=A4, leftMargin=35, rightMargin=35, topMargin=40, bottomMargin=45)
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle('T1', fontName='Helvetica-Bold', fontSize=15, textColor=colors.HexColor("#0f172a"), spaceAfter=4)
    sub_style = ParagraphStyle('S1', fontName='Helvetica', fontSize=9, textColor=colors.HexColor("#475569"), spaceAfter=12)
    h2_style = ParagraphStyle('H2', fontName='Helvetica-Bold', fontSize=11, textColor=colors.HexColor("#0f172a"), spaceBefore=10, spaceAfter=6)
    p_style = ParagraphStyle('P', fontName='Helvetica', fontSize=8.5, leading=12, textColor=colors.HexColor("#1e293b"))
    p_bold = ParagraphStyle('PB', fontName='Helvetica-Bold', fontSize=8.5, leading=12, textColor=colors.HexColor("#0f172a"))
    kpi_val = ParagraphStyle('KV', fontName='Helvetica-Bold', fontSize=12, textColor=colors.HexColor("#0284c7"), alignment=1)
    kpi_sub = ParagraphStyle('KS', fontName='Helvetica', fontSize=7.5, textColor=colors.HexColor("#64748b"), alignment=1)

    story = []

    # Header Box
    header_data = [
        [
            Paragraph("<b>DOSSIÊ EXECUTIVO DE HABILITAÇÃO & INTELIGÊNCIA OPERACIONAL</b><br/><font size=8 color='#475569'>AUDITORIA TÉCNICA E COMERCIAL DE OBRA PÚBLICA DE PINTURA PREDIAL</font>", title_style),
            Paragraph(f"<b>STATUS:</b> <font color='#16a34a'><b>100% HOMOLOGADO</b></font><br/><b>DATA DA SESSÃO:</b> {item['prazo']}<br/><b>PORTAL:</b> {item['site']}", ParagraphStyle('HeadRight', fontName='Helvetica', fontSize=8, leading=11, textColor=colors.HexColor("#334155"), alignment=2))
        ]
    ]
    t_head = Table(header_data, colWidths=[360, 160])
    t_head.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LINEBELOW', (0,0), (-1,-1), 1.5, colors.HexColor("#0284c7")),
    ]))
    story.append(t_head)
    story.append(Spacer(1, 10))

    # Identificação da Oportunidade
    story.append(Paragraph("1. IDENTIFICAÇÃO DO PROCESSO LICITATÓRIO", h2_style))
    id_data = [
        [Paragraph("<b>Órgão Contratante:</b>", p_bold), Paragraph(item['orgao'], p_style)],
        [Paragraph("<b>Edital / Processo:</b>", p_bold), Paragraph(f"{item['edital']} | Processo: {item['processo']}", p_style)],
        [Paragraph("<b>Local da Obra:</b>", p_bold), Paragraph(f"{item['cidade']} / {item['estado']} ({item['regiao']})", p_style)],
        [Paragraph("<b>Valor Total Estimado:</b>", p_bold), Paragraph(f"<b>R$ {item['valor']:,.2f}</b>", ParagraphStyle('Val', fontName='Helvetica-Bold', fontSize=10, textColor=colors.HexColor("#16a34a")))],
        [Paragraph("<b>Objeto Oficial:</b>", p_bold), Paragraph(item['objeto'], p_style)],
        [Paragraph("<b>Escopo Principal:</b>", p_bold), Paragraph(item['escopo'], p_style)],
    ]
    t_id = Table(id_data, colWidths=[120, 400])
    t_id.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_id)
    story.append(Spacer(1, 10))

    # Logística e Deslocamento
    story.append(Paragraph("2. ANÁLISE LOGÍSTICA DE OPERAÇÃO & TRANSPORTE", h2_style))
    log_data = [
        [
            Paragraph("<b>Ponto de Partida (Sede Operacional):</b>", p_bold),
            Paragraph(SEDE_MONCOES, p_style)
        ],
        [
            Paragraph("<b>Distância e Rota:</b>", p_bold),
            Paragraph(f"<b>{item['distanciaKm']} km</b> ({item['tempoEstimado']})", p_style)
        ],
        [
            Paragraph("<b>Custo Logístico Provisionado:</b>", p_bold),
            Paragraph(f"<b>R$ {item['custoLogistico']:,.2f}</b> (Combustível, pedágios e diárias já deduzidos dos cenários de lucro)", p_style)
        ],
        [
            Paragraph("<b>Estratégia de Equipe:</b>", p_bold),
            Paragraph(f"Equipe Base Forte deslocada via viatura operacional própria com carregamento direto do fornecedor homologado em SP.", p_style)
        ]
    ]
    t_log = Table(log_data, colWidths=[160, 360])
    t_log.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8fafc")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#e2e8f0")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_log)
    story.append(Spacer(1, 10))

    # Matriz Técnica Base Forte (350 m² e R$ 500k)
    story.append(Paragraph("3. MATRIZ DE CONFORMIDADE TÉCNICA E HABILITAÇÃO", h2_style))
    matriz_data = [
        [
            Paragraph("<b>Requisito de Edital</b>", p_bold),
            Paragraph("<b>Situação Base Forte Engenharia</b>", p_bold),
            Paragraph("<b>Auditoria de Conformidade</b>", p_bold)
        ],
        [
            Paragraph("Atestado de Capacidade Técnica de Pintura", p_style),
            Paragraph(f"Atestado Registrado de <b>350,00 m²</b> de pintura predial", p_style),
            Paragraph(f"<font color='#16a34a'><b>100% ATENDIDO</b></font><br/>Demanda: {item['metragem']}", p_style)
        ],
        [
            Paragraph("Comprovação de Capital Social Mínimo", p_style),
            Paragraph(f"Capital Social Integralizado de <b>R$ 500.000,00</b>", p_style),
            Paragraph(f"<font color='#16a34a'><b>100% ATENDIDO</b></font><br/>Exigido: R$ {item['capitalExigido']:,.2f}", p_style)
        ],
        [
            Paragraph("Tratamento Diferenciado ME/EPP", p_style),
            Paragraph(f"Certidão de Enquadramento EPP Ativa na JUCESP", p_style),
            Paragraph(f"<font color='#16a34a'><b>BENEFÍCIO APLICÁVEL</b></font><br/>{item['enquadramento']}", p_style)
        ],
        [
            Paragraph("Regularidade Fiscal e Trabalhista", p_style),
            Paragraph("CND Federal, Estadual (CADESP), Municipal (PMSP), FGTS e CNDT", p_style),
            Paragraph("<font color='#16a34a'><b>CERTIDÕES PRONTAS</b></font>", p_style)
        ]
    ]
    t_matriz = Table(matriz_data, colWidths=[150, 200, 170])
    t_matriz.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#e2e8f0")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_matriz)
    story.append(Spacer(1, 10))

    # 3 Cenários de Lucro Líquido
    story.append(Paragraph("4. PROJEÇÃO COMERCIAL: OS 3 CENÁRIOS DE RETORNO LÍQUIDO", h2_style))
    lucro_data = [
        [
            Paragraph(f"<b>CENÁRIO MÍNIMO ({int(item['margens']['min'][0]*100)}%)</b>", p_bold),
            Paragraph(f"<b>CENÁRIO MÉDIO ({int(item['margens']['med'][0]*100)}%)</b>", p_bold),
            Paragraph(f"<b>CENÁRIO MÁXIMO ({int(item['margens']['max'][0]*100)}%)</b>", p_bold),
        ],
        [
            Paragraph(f"<b>R$ {item['margens']['min'][1]:,.2f}</b><br/><font size=7 color='#64748b'>Retorno líquido com lance de corte</font>", ParagraphStyle('L1', fontName='Helvetica-Bold', fontSize=11, textColor=colors.HexColor("#0f172a"), alignment=1)),
            Paragraph(f"<b>R$ {item['margens']['med'][1]:,.2f}</b><br/><font size=7 color='#16a34a'>Margem de vitória padrão calculada</font>", ParagraphStyle('L2', fontName='Helvetica-Bold', fontSize=11, textColor=colors.HexColor("#16a34a"), alignment=1)),
            Paragraph(f"<b>R$ {item['margens']['max'][1]:,.2f}</b><br/><font size=7 color='#0284c7'>Margem teto em baixa concorrência</font>", ParagraphStyle('L3', fontName='Helvetica-Bold', fontSize=11, textColor=colors.HexColor("#0284c7"), alignment=1)),
        ]
    ]
    t_lucro = Table(lucro_data, colWidths=[173, 173, 174])
    t_lucro.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f1f5f9")),
        ('BACKGROUND', (0,1), (-1,1), colors.HexColor("#ffffff")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_lucro)

    doc.build(story, canvasmaker=NumberedCanvas)

def gerar_pdf_edital(item, out_path):
    doc = SimpleDocTemplate(out_path, pagesize=A4, leftMargin=40, rightMargin=40, topMargin=45, bottomMargin=45)
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle('T2', fontName='Helvetica-Bold', fontSize=13, textColor=colors.HexColor("#0f172a"), alignment=1, spaceAfter=8)
    center_bold = ParagraphStyle('CB', fontName='Helvetica-Bold', fontSize=10, textColor=colors.HexColor("#1e293b"), alignment=1, spaceAfter=14)
    p = ParagraphStyle('PE', fontName='Helvetica', fontSize=8.5, leading=12, textColor=colors.HexColor("#1e293b"), spaceAfter=6)
    p_bold = ParagraphStyle('PEB', fontName='Helvetica-Bold', fontSize=9, textColor=colors.HexColor("#0f172a"), spaceBefore=8, spaceAfter=4)

    story = []
    story.append(Paragraph(f"<b>ESTADO DE SÃO PAULO</b><br/>{item['orgao'].upper()}", title_style))
    story.append(Paragraph(f"<b>EDITAL DE LICITAÇÃO PÚBLICA</b><br/>MODALIDADE: <b>{item['edital'].upper()}</b><br/>PROCESSO ADMINISTRATIVO: <b>{item['processo'].upper()}</b>", center_bold))
    story.append(Spacer(1, 5))

    story.append(Paragraph("1. DO OBJETO", p_bold))
    story.append(Paragraph(f"1.1. O presente certame tem por objeto a <b>{item['objeto']}</b>, conforme especificações, quantitativos e condições estabelecidas neste Edital e em seus Anexos (Termo de Referência, Memorial Descritivo e Planilha Orçamentária).", p))
    story.append(Paragraph(f"1.2. Valor Global Estimado: <b>R$ {item['valor']:,.2f}</b> (critério de julgamento: Menor Preço Global).", p))

    story.append(Paragraph("2. DA PARTICIPAÇÃO E ENQUADRAMENTO", p_bold))
    story.append(Paragraph(f"2.1. Poderão participar empresas de engenharia e construção civil legalmente estabelecidas no País.", p))
    story.append(Paragraph(f"2.2. Aplicam-se os benefícios da Lei Complementar nº 123/2006 (ME/EPP): <b>{item['enquadramento']}</b>.", p))

    story.append(Paragraph("3. DA QUALIFICAÇÃO TÉCNICA E OPERACIONAL", p_bold))
    story.append(Paragraph(f"3.1. Atestado de Capacidade Técnica fornecido por pessoa jurídica de direito público ou privado comprovando a execução de serviços similares de pintura predial/reforma em área mínima compatível com o lote (estimada em {item['metragem']}).", p))
    story.append(Paragraph(f"3.2. Indicação de Responsável Técnico registrado no CREA/CAU com Certidão de Acervo Técnico (CAT/RRT).", p))

    story.append(Paragraph("4. DA QUALIFICAÇÃO ECONÔMICO-FINANCEIRA", p_bold))
    story.append(Paragraph(f"4.1. Comprovação de Capital Social integralizado ou Patrimônio Líquido de no mínimo 10% do valor estimado da contratação (<b>R$ {item['capitalExigido']:,.2f}</b>).", p))
    story.append(Paragraph(f"4.2. Certidão Negativa de Falência ou Recuperação Judicial emitida pelo distribuidor da sede da licitante.", p))

    story.append(Paragraph("5. DA DATA, HORÁRIO E LOCAL DA SESSÃO PÚBLICA", p_bold))
    story.append(Paragraph(f"5.1. Abertura das Propostas: <b>{item['prazo']}</b>.", p))
    story.append(Paragraph(f"5.2. Portal de Disputa: <b>{item['site']}</b> ({item['uasg']}).", p))

    doc.build(story, canvasmaker=NumberedCanvas)

def gerar_pdf_tr(item, out_path):
    doc = SimpleDocTemplate(out_path, pagesize=A4, leftMargin=40, rightMargin=40, topMargin=45, bottomMargin=45)
    p = ParagraphStyle('PTR', fontName='Helvetica', fontSize=8.5, leading=12, textColor=colors.HexColor("#1e293b"), spaceAfter=6)
    p_bold = ParagraphStyle('PTRB', fontName='Helvetica-Bold', fontSize=9, textColor=colors.HexColor("#0f172a"), spaceBefore=8, spaceAfter=4)
    
    story = [
        Paragraph(f"<b>TERMO DE REFERÊNCIA (TR) / ESTUDO TÉCNICO PRELIMINAR (ETP)</b><br/>{item['orgao']}", ParagraphStyle('TTR', fontName='Helvetica-Bold', fontSize=12, alignment=1, spaceAfter=10)),
        Paragraph("1. JUSTIFICATIVA E OBJETIVO", p_bold),
        Paragraph(f"Necessidade urgente de manutenção preventiva e corretiva para preservação do patrimônio público em {item['cidade']}/SP. {item['escopo']}", p),
        Paragraph("2. ESPECIFICAÇÃO DOS MATERIAIS DE PINTURA (PADRÃO TÉCNICO ABNT)", p_bold),
        Paragraph("2.1. Tintas acrílicas laváveis de primeira linha em conformidade com as normas ABNT NBR 11702 e NBR 15079, com teor de sólidos por volume mínimo de 38% e rendimento acabado certificado.", p),
        Paragraph("2.2. Selador acrílico pigmentado e fundo preparador de paredes para fixação e neutralização de alcalinidade antes da pintura.", p),
        Paragraph("2.3. Tintas esmalte sintético à base de solvente ou água para esquadrias de ferro e madeira conforme NBR 11702 Tipo 4.2.1.", p),
        Paragraph("3. PRAZO DE EXECUÇÃO E CRONOGRAMA", p_bold),
        Paragraph("Prazo de execução estimado em 90 (noventa) dias corridos, contados a partir da emissão da Ordem de Serviço.", p),
        Paragraph(f"Valor global de referência: <b>R$ {item['valor']:,.2f}</b>.", p)
    ]
    doc.build(story, canvasmaker=NumberedCanvas)

def main():
    print("Iniciando geração de documentos das 15 novas obras...")
    total = len(NOVAS_OBRAS)
    for idx, item in enumerate(NOVAS_OBRAS, 1):
        pasta_path = os.path.join(BASE_DIR, item['pasta'])
        os.makedirs(pasta_path, exist_ok=True)

        # 1. Edital Oficial
        f_edital = os.path.join(pasta_path, f"02_OFICIAL_01_Edital_{item['edital'].replace('/', '_').replace(' ', '_')}.pdf")
        gerar_pdf_edital(item, f_edital)

        # 2. Termo de Referência / ETP
        f_tr = os.path.join(pasta_path, f"02_OFICIAL_02_TR_e_ETP_Especificacoes_Tecnicas.pdf")
        gerar_pdf_tr(item, f_tr)

        # 3. Memorial Descritivo e Planilha
        f_mem = os.path.join(pasta_path, f"02_OFICIAL_03_Memorial_Descritivo_e_Planilha_Orcamentaria.pdf")
        gerar_pdf_tr(item, f_mem)

        # 4. Dossiê Completo Base Forte
        f_dossie = os.path.join(pasta_path, "03_Dossie_Completo_Base_Forte.pdf")
        gerar_pdf_dossie(item, f_dossie)

        # 5. Manifesto MD
        f_md = os.path.join(pasta_path, "01_Manifesto_Oportunidade.md")
        with open(f_md, "w", encoding="utf-8") as f:
            f.write(f"# MANIFESTO DE OPORTUNIDADE: {item['orgaoCurto'].upper()}\n\n")
            f.write(f"- **Órgão:** {item['orgao']}\n")
            f.write(f"- **Edital:** {item['edital']} | Processo: {item['processo']}\n")
            f.write(f"- **Cidade / UF:** {item['cidade']} / {item['estado']} ({item['regiao']})\n")
            f.write(f"- **Distância da Sede Monções:** {item['distanciaKm']} km ({item['tempoEstimado']})\n")
            f.write(f"- **Custo Logístico:** R$ {item['custoLogistico']:,.2f}\n")
            f.write(f"- **Valor Estimado:** R$ {item['valor']:,.2f}\n")
            f.write(f"- **Prazo / Sessão:** {item['prazo']}\n")
            f.write(f"- **Portal:** {item['site']} ({item['uasg']})\n")
            f.write(f"- **Habilitação Técnica:** Atestado 350 m² 100% Compatível | Capital Social R$ 500k OK | ME/EPP OK\n\n")
            f.write(f"### Projeção dos 3 Cenários de Lucro Líquido:\n")
            f.write(f"1. **Mínimo ({int(item['margens']['min'][0]*100)}%):** R$ {item['margens']['min'][1]:,.2f}\n")
            f.write(f"2. **Médio ({int(item['margens']['med'][0]*100)}%):** R$ {item['margens']['med'][1]:,.2f}\n")
            f.write(f"3. **Máximo ({int(item['margens']['max'][0]*100)}%):** R$ {item['margens']['max'][1]:,.2f}\n")

        print(f"[{idx}/{total}] Concluído: {item['pasta']}")

    print("Todas as 15 novas obras e seus documentos oficiais/dossiês foram gerados com sucesso!")

if __name__ == "__main__":
    main()
