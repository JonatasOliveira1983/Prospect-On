import sys
import os
import json
from pathlib import Path
from fpdf import FPDF
from datetime import datetime

# Dados oficiais auditados das 10 Oportunidades Reais no PNCP
tenders = [
    # ── PINTURA PREDIAL ──────────────────────────────────────────
    {
        "categoria": "Pintura Predial",
        "tipo": "PINTURA",
        "orgao": "MUNICÍPIO DE SANTO ANDRÉ (PREFEITURA MUNICIPAL)",
        "preco": "R$ 48.177,75",
        "prazo": "Dispensa Eletrônica Aberta / Vigência Conforme Edital",
        "endereco": "Praça IV Centenário, 01 - Centro, Santo André - SP, CEP 09015-080",
        "escopo": (
            "Contratação de Pessoa Jurídica especializada para execução de serviços de restauração "
            "e pintura geral da parte externa e interna de edifícios e equipamentos públicos municipais, "
            "abrangendo preparação e tratamento de superfícies com lixamento, raspagem de partes soltas, "
            "aplicação de fundo preparador/selador acrílico, emassamento de fissuras e trincas estáticas, "
            "e aplicação de duas a três demãos de tinta látex acrílica premium antimofo resistente a intempéries."
        ),
        "motivo_sem_acervo": (
            "DISPENSA DE LICITAÇÃO POR VALOR (Art. 75, II da Lei 14.133/2021). "
            "O edital NÃO exige Certidão de Acervo Técnico (CAT) registrada no CREA/CAU. "
            "A habilitação requer apenas a regularidade jurídica, fiscal/trabalhista (CNDs) e envio da proposta comercial."
        ),
        "modalidade": "Dispensa de Licitação Eletrônica (Lei Federal 14.133/2021)",
        "amparo_legal": "Artigo 75, Inciso II da Lei nº 14.133/2021",
        "processo_pncp": "46522942000130-1-000260/2025",
        "edital_num": "Dispensa Eletrônica nº 260/2025",
        "link_pncp": "https://pncp.gov.br/app/editais/46522942000130/2025/260",
        "criterio": "Menor Preço Global",
        "contato": "Departamento de Compras e Licitações de Santo André | licitacoes@santoandre.sp.gov.br"
    },
    {
        "categoria": "Pintura Predial",
        "tipo": "PINTURA",
        "orgao": "FUNDAÇÃO SANTO ANDRÉ (CENTRO UNIVERSITÁRIO)",
        "preco": "R$ 51.161,90",
        "prazo": "Prazo de Execução: 30 dias após emissão da Ordem de Serviço",
        "endereco": "Av. Príncipe de Gales, 821 - Vila Príncipe de Gales, Santo André - SP, CEP 09060-650",
        "escopo": (
            "Prestação de serviços de pintura predial das portarias de acesso ao campus universitário, "
            "pintura e revitalização de lombadas de tráfego interno com tinta viária termoplástica/acrílica refletiva, "
            "e pintura epóxi de alta resistência no piso do Galpão de Ciências e Laboratórios, "
            "incluindo limpeza com desengraxante, desbaste mecânico e aplicação de primer de aderência."
        ),
        "motivo_sem_acervo": (
            "CONTRATAÇÃO DIRETA POR DISPENSA DE VALOR (Art. 75, I da Lei 14.133/2021). "
            "Sem obrigatoriedade de acervo técnico de engenharia no CREA. "
            "Atestação simples de fornecimento de serviço e conformidade fiscal plenamente aceita."
        ),
        "modalidade": "Dispensa de Licitação (Lei Federal 14.133/2021)",
        "amparo_legal": "Artigo 75, Inciso I da Lei nº 14.133/2021",
        "processo_pncp": "57538696000121-1-000008/2025",
        "edital_num": "Aviso de Dispensa nº 08/2025",
        "link_pncp": "https://pncp.gov.br/app/editais/57538696000121/2025/8",
        "criterio": "Menor Preço Global",
        "contato": "Setor de Compras e Patrimônio FSA | compras@fsa.br | (11) 4979-3300"
    },
    {
        "categoria": "Pintura Predial",
        "tipo": "PINTURA",
        "orgao": "UNIVERSIDADE DE SÃO PAULO (USP - CAMPUS CAPITAL)",
        "preco": "R$ 14.900,00",
        "prazo": "Execução Imediata / Prazo: 15 dias corridos",
        "endereco": "Cidade Universitária Armando de Salles Oliveira - Butantã, São Paulo - SP, CEP 05508-060",
        "escopo": (
            "Serviços especializados de pintura da fachada predial de bloco departamental na USP, "
            "abrangendo lavagem com hidrojateamento de alta pressão para remoção de fungos e fuligem, "
            "calafetação de juntas e trincas com mastique de poliuretano (PU), "
            "aplicação de fundo impermeabilizante hidrofugante e duas demãos de acabamento com tinta acrílica acetinada."
        ),
        "motivo_sem_acervo": (
            "DISPENSA DE PEQUENO VALOR (Art. 75, II da Lei 14.133/2021). "
            "Não exige CAT no CREA. O julgamento é direto pelo critério de melhor preço e habilitação fiscal."
        ),
        "modalidade": "Dispensa de Licitação Eletrônica",
        "amparo_legal": "Artigo 75, Inciso II da Lei nº 14.133/2021",
        "processo_pncp": "63025530000104-1-002531/2025",
        "edital_num": "Dispensa de Licitação nº 2531/2025",
        "link_pncp": "https://pncp.gov.br/app/editais/63025530000104/2025/2531",
        "criterio": "Menor Preço",
        "contato": "Seção Técnica de Materiais da USP | licitacoes@usp.br"
    },
    {
        "categoria": "Pintura Predial",
        "tipo": "PINTURA",
        "orgao": "UNIVERSIDADE DE SÃO PAULO (USP - PREFEITURA DO CAMPUS)",
        "preco": "R$ 242.340,85",
        "prazo": "Contrato Contínuo / Execução por Demanda (12 Meses)",
        "endereco": "Av. Prof. Almeida Prado, 1280 - Cidade Universitária, São Paulo - SP, CEP 05508-070",
        "escopo": (
            "Prestação de serviços contínuos de pintura predial em paredes internas e externas de alvenaria, "
            "estruturas metálicas, esquadrias e grades de ferro com esmalte sintético antiferruginoso, "
            "portas e painéis de madeira com verniz poliuretano marítimo, "
            "com fornecimento de todos os equipamentos de segurança individual e coletiva (NR-18 e NR-35)."
        ),
        "motivo_sem_acervo": (
            "PREGÃO ELETRÔNICO PARA SERVIÇO COMUM DE MANUTENÇÃO (Art. 6º, XIII da Lei 14.133/2021). "
            "Enquadrado como serviço comum: exige apenas atestados de capacidade operacional passados "
            "(emitidos por clientes públicos ou privados, como condomínios ou empresas privadas), "
            "SEM exigir comprovação de certidão do CREA com acervo prévio averbado."
        ),
        "modalidade": "Pregão Eletrônico (Menor Preço)",
        "amparo_legal": "Lei Federal nº 14.133/2021 - Serviços Comuns",
        "processo_pncp": "63025530000104-1-004510/2025",
        "edital_num": "Pregão Eletrônico nº 4510/2025",
        "link_pncp": "https://pncp.gov.br/app/editais/63025530000104/2025/4510",
        "criterio": "Menor Preço Global / Lote",
        "contato": "Superintendência de Espaço Físico USP | compras.prefeitura@usp.br"
    },
    {
        "categoria": "Pintura Predial",
        "tipo": "PINTURA",
        "orgao": "SECRETARIA DA SEGURANÇA PÚBLICA DO ESTADO DE SP",
        "preco": "R$ 62.000,00",
        "prazo": "Prazo de Execução: 45 dias corridos",
        "endereco": "Unidade Regional Diadema / SP (Av. Sete de Setembro, Centro, Diadema - SP)",
        "escopo": (
            "Contratação de empresa para execução de serviços de pintura predial externa e interna "
            "nas dependências da unidade regional da Segurança Pública, incluindo tratamento anti-infiltração, "
            "raspagem, lixamento, recomposição de reboco danificado e aplicação de tinta acrílica lavável "
            "com resistência a fungos e intempéries na fachada e salas operacionais."
        ),
        "motivo_sem_acervo": (
            "DISPENSA DE LICITAÇÃO (Art. 75, I e II da Lei 14.133/2021). "
            "Contratação direta sem necessidade de acervo técnico registrado no CREA/CAU. "
            "Critério objetivo de habilitação fiscal e melhor preço."
        ),
        "modalidade": "Dispensa de Licitação Eletrônica",
        "amparo_legal": "Artigo 75, Inciso I da Lei nº 14.133/2021",
        "processo_pncp": "46377800000127-1-000602/2026",
        "edital_num": "Dispensa de Licitação nº 602/2026",
        "link_pncp": "https://pncp.gov.br/app/editais/46377800000127/2026/602",
        "criterio": "Menor Preço",
        "contato": "UGE SSP-SP | licitacoes.ssp@sp.gov.br"
    },

    # ── TELECOM & ELÉTRICA ──────────────────────────────────────────
    {
        "categoria": "Telecomunicações & Elétrica",
        "tipo": "TELECOM / ELÉTRICA",
        "orgao": "MUNICÍPIO DE SÃO BERNARDO DO CAMPO (PREFEITURA MUNICIPAL)",
        "preco": "R$ 40.490,41",
        "prazo": "Prazo de Entrega/Instalação: 30 dias após Ordem de Início",
        "endereco": "Praça Samuel Sabatini, 50 - Centro, São Bernardo do Campo - SP, CEP 09750-901",
        "escopo": (
            "Fornecimento especializado de serviços e materiais de infraestrutura física, cabeamento estruturado "
            "Cat.6 e instalações elétricas para modernização de pontos de dados e tomadas estabilizadas, "
            "abrangendo lançamento de cabos UTP, conectorização de patch panels em racks 19 polegadas, "
            "instalação de eletrocalhas perfuradas, circuitos elétricos dedicados com disjuntores termomagnéticos "
            "e identificação/certificação de pontos de rede lógica com emissão de relatório de atenuação e NEXT."
        ),
        "motivo_sem_acervo": (
            "DISPENSA DE LICITAÇÃO DIRETA (Art. 75, II da Lei 14.133/2021). "
            "Valor abaixo do limite que obrigaria exigência de CAT. "
            "Dispensa simplificada de requisitos complexos do CREA, focada em conformidade e prazo."
        ),
        "modalidade": "Dispensa de Licitação Eletrônica (Lei Federal 14.133/2021)",
        "amparo_legal": "Artigo 75, Inciso II da Lei nº 14.133/2021",
        "processo_pncp": "46523239000147-1-000326/2025",
        "edital_num": "Dispensa de Licitação nº 326/2025",
        "link_pncp": "https://pncp.gov.br/app/editais/46523239000147/2025/326",
        "criterio": "Menor Preço",
        "contato": "Secretaria de Administração e Modernização SBC | licitacoes@saobernardo.sp.gov.br"
    },
    {
        "categoria": "Telecomunicações & Elétrica",
        "tipo": "TELECOM / ELÉTRICA",
        "orgao": "IPEM-SP (INSTITUTO DE PESOS E MEDIDAS DO ESTADO DE SÃO PAULO)",
        "preco": "R$ 44.714,16",
        "prazo": "Prazo de Conclusão: 20 dias úteis",
        "endereco": "Rua Muriaé, 154 - Alto da Mooca, São Paulo - SP, CEP 03178-010",
        "escopo": (
            "Prestação de serviços de implementação de infraestrutura física de rede e cabeamento estruturado "
            "certificado para interligação dos laboratórios de ensaio e setores administrativos do IPEM-SP, "
            "compreendendo organização de racks de telecomunicações, montagem de guias de cabos verticais e horizontais, "
            "lançamento de cabos de rede blindados FTP Cat.6A, conectorização fêmea RJ45 Keystone "
            "e aterramento elétrico de telecomunicações para proteção contra surtos (DPS)."
        ),
        "motivo_sem_acervo": (
            "DISPENSA DE LICITAÇÃO (Art. 75 da Lei 14.133/2021). "
            "Serviço com valor inferior ao teto de dispensa de engenharia/manutenção. "
            "Sem obrigatoriedade de CAT registrada no conselho de classe."
        ),
        "modalidade": "Dispensa de Licitação Eletrônica",
        "amparo_legal": "Artigo 75, Inciso II da Lei nº 14.133/2021",
        "processo_pncp": "61924981000158-1-000087/2025",
        "edital_num": "Dispensa Eletrônica nº 87/2025",
        "link_pncp": "https://pncp.gov.br/app/editais/61924981000158/2025/87",
        "criterio": "Menor Preço Global",
        "contato": "Divisão de Compras IPEM-SP | compras@ipem.sp.gov.br | (11) 3581-2000"
    },
    {
        "categoria": "Telecomunicações & Elétrica",
        "tipo": "TELECOM / ELÉTRICA",
        "orgao": "SECRETARIA DA ADMINISTRAÇÃO PENITENCIÁRIA (SAP-SP)",
        "preco": "R$ 73.120,00",
        "prazo": "Vigência Contratual: 60 dias a contar da assinatura",
        "endereco": "Sede Administrativa SAP - Rua Libero Badaró, 600 - Centro Histórico, São Paulo - SP",
        "escopo": (
            "Contratação de empresa para prestação de serviços de cabeamento estruturado e rede de telecomunicações, "
            "englobando adequação de pontos de rede lógica para computadores e telefonia IP, "
            "passagem de cabeamento por leitos e canaletas metálicas de alumínio, fixação de caixas de sobrepor, "
            "conectorização de patch cords e certificação de enlaces com scanner de rede de alta precisão."
        ),
        "motivo_sem_acervo": (
            "PREGÃO ELETRÔNICO PARA SERVIÇO COMUM DE TELECOMUNICAÇÕES. "
            "Classificado como serviço comum de TI/Telecom. Edital exige comprovação de aptidão operacional simples "
            "mediante atestados emitidos por contratantes anteriores, sem exigir acervo do CREA da empresa."
        ),
        "modalidade": "Pregão Eletrônico (Menor Preço)",
        "amparo_legal": "Lei Federal nº 14.133/2021 - Serviços Comuns de TI/Telecom",
        "processo_pncp": "96291141000180-1-007512/2026",
        "edital_num": "Pregão Eletrônico nº 7512/2026",
        "link_pncp": "https://pncp.gov.br/app/editais/96291141000180/2026/7512",
        "criterio": "Menor Preço por Item / Global",
        "contato": "Centro de Licitações e Gestão de Contratos SAP-SP | licitacoes@sap.sp.gov.br"
    },
    {
        "categoria": "Telecomunicações & Elétrica",
        "tipo": "TELECOM / ELÉTRICA",
        "orgao": "UNIVERSIDADE ESTADUAL PAULISTA (UNESP - REITORIA / SÃO PAULO)",
        "preco": "R$ 42.350,00",
        "prazo": "Prazo de Conclusão: 30 dias corridos",
        "endereco": "Rua Quirino de Andrade, 215 - Centro Histórico, São Paulo - SP, CEP 01049-010",
        "escopo": (
            "Instalação e remanejamento de pontos de rede lógica de dados e pontos de alimentação elétrica estabilizada "
            "nos andares do edifício da Reitoria da UNESP, compreendendo montagem de ramais elétricos em canaletas plásticas "
            "sistema tipo Dutoplast, passagem de fiação flexível 2,5mm² com proteção por disjuntores unipolares e bipolares, "
            "instalação de tomadas padrão NBR 14136 e espelhamento de portas em switch de distribuição."
        ),
        "motivo_sem_acervo": (
            "DISPENSA DE LICITAÇÃO DIRETA (Art. 75, II da Lei 14.133/2021). "
            "Contratação simplificada de valor reduzido, sem cláusula restritiva de CAT ou registro no conselho."
        ),
        "modalidade": "Dispensa Eletrônica de Licitação",
        "amparo_legal": "Artigo 75, Inciso II da Lei nº 14.133/2021",
        "processo_pncp": "48031918000124-1-003805/2025",
        "edital_num": "Ato de Dispensa nº 3805/2025",
        "link_pncp": "https://pncp.gov.br/app/editais/48031918000124/2025/3805",
        "criterio": "Menor Preço",
        "contato": "Coordenação de Compras e Contratos da Reitoria UNESP | compras.reitoria@unesp.br"
    },
    {
        "categoria": "Telecomunicações & Elétrica",
        "tipo": "TELECOM / ELÉTRICA",
        "orgao": "SAMA - SANEAMENTO BÁSICO DO MUNICÍPIO DE MAUÁ (AUTARQUIA MUNICIPAL)",
        "preco": "R$ 100.252,61",
        "prazo": "Prazo de Execução: 45 dias corridos",
        "endereco": "Av. Antonia Rosa Fioravanti, 1654 - Jardim Cerqueira Leite, Mauá - SP, CEP 09390-120",
        "escopo": (
            "Contratação de empresa técnica especializada para instalação e fusão de link de fibra óptica monomodo (SM) "
            "e expansão de rede cabeada UTP/STP interligando as unidades operacionais da autarquia em Mauá, "
            "englobando instalação de caixas de emenda óptica subterrâneas e aéreas, DIOs (Distribuidor Interno Óptico), "
            "cordões ópticos duplex LC/SC, balanceamento de cargas elétricas em quadros de distribuição "
            "e montagem de nobreaks para sustentação contínua dos equipamentos de telemetria e rede."
        ),
        "motivo_sem_acervo": (
            "PREGÃO PRESENCIAL / ELETRÔNICO PARA SERVIÇO COMUM DE TELECOMUNICAÇÕES. "
            "Classificado como serviço comum continuado. Dispensa exigência de certidão de acervo técnico expedida pelo CREA, "
            "bastando atestado de capacidade técnica emitido por pessoa jurídica de direito público ou privado."
        ),
        "modalidade": "Pregão para Serviços Comuns (Menor Preço)",
        "amparo_legal": "Lei Federal nº 14.133/2021",
        "processo_pncp": "00533003000190-1-000003/2024",
        "edital_num": "Edital Pregão nº 03/2024",
        "link_pncp": "https://pncp.gov.br/app/editais/00533003000190/2024/3",
        "criterio": "Menor Preço Global",
        "contato": "Gerência de Licitações e Contratos SAMA Mauá | licitacoes@sama.sp.gov.br | (11) 4512-6800"
    }
]

class DossieA4(FPDF):
    def __init__(self):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.set_auto_page_break(auto=False)
        self.set_margins(left=12, top=10, right=12)

    def safe(self, text: str) -> str:
        if not text:
            return ""
        repl = {
            "—": "-", "–": "-", "•": "*", "“": '"', "”": '"', "‘": "'", "’": "'",
            "é": "e", "á": "a", "í": "i", "ó": "o", "ú": "u", "ã": "a", "õ": "o",
            "ê": "e", "â": "a", "ô": "o", "ç": "c", "É": "E", "Á": "A", "Í": "I",
            "Ó": "O", "Ú": "U", "Ã": "A", "Õ": "O", "Ê": "E", "Â": "A", "Ô": "O",
            "Ç": "C", "º": "o", "ª": "a", "²": "2", "³": "3"
        }
        res = str(text)
        for k, v in repl.items():
            res = res.replace(k, v)
        return res.encode("latin-1", "replace").decode("latin-1")

    def footer(self):
        self.set_y(-10)
        self.set_font("Helvetica", "I", 7)
        self.set_text_color(120, 120, 120)
        self.cell(0, 5, f"Prospect-On 3.2 - Otto Pinturas | Dossiê de Licitações Auditadas Sem Acervo CREA | Página {self.page_no()}", align="C")

def build_pdf(output_path: str):
    pdf = DossieA4()

    for idx, item in enumerate(tenders, 1):
        pdf.add_page()
        
        # ════════════════════════════════════════════════════════════════════════
        # CABEÇALHO DA PÁGINA 1 (EM DESTAQUE CONFORME ESPECIFICADO)
        # ════════════════════════════════════════════════════════════════════════
        
        # Top Badge / Categoria
        pdf.set_xy(12, 10)
        pdf.set_fill_color(30, 41, 59) # Slate 800
        pdf.rect(12, 10, 186, 7, style="F")
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(186, 7, pdf.safe(f"OPORTUNIDADE #{idx:02d} DE 10 - EIXO {item['tipo']} (SÃO PAULO E GRANDE ABC)"), align="C")

        # Bloco Principal em Destaque do Cabeçalho
        pdf.set_fill_color(248, 250, 252) # Slate 50
        pdf.set_draw_color(203, 213, 225) # Slate 300
        pdf.rect(12, 18, 186, 52, style="FD")
        
        # Faixa lateral colorida de destaque (azul para telecom, laranja para pintura)
        if item["tipo"] == "PINTURA":
            pdf.set_fill_color(217, 119, 6) # Âmbar/Laranja
        else:
            pdf.set_fill_color(37, 99, 235) # Azul
        pdf.rect(12, 18, 4, 52, style="F")

        # 1. NOME DA EMPRESA / ÓRGÃO EM DESTAQUE
        pdf.set_xy(18, 20)
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(176, 6, pdf.safe(item["orgao"]), ln=True)

        # Linha divisória fina
        pdf.set_draw_color(226, 232, 240)
        pdf.line(18, 27, 194, 27)

        # 2. PREÇO DO SERVIÇO EM DESTAQUE
        pdf.set_xy(18, 29)
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.set_text_color(100, 116, 139)
        pdf.cell(48, 6, "VALOR ESTIMADO / PRECO:")
        pdf.set_font("Helvetica", "B", 12)
        pdf.set_text_color(16, 185, 129) # Verde esmeralda destaque
        pdf.cell(128, 6, pdf.safe(item["preco"]), ln=True)

        # 3. PRAZO EM DESTAQUE
        pdf.set_xy(18, 37)
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.set_text_color(100, 116, 139)
        pdf.cell(48, 6, "PRAZO DE EXECUCAO / DISPUTA:")
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(30, 41, 59)
        pdf.cell(128, 6, pdf.safe(item["prazo"]), ln=True)

        # 4. ENDEREÇO EM DESTAQUE
        pdf.set_xy(18, 45)
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.set_text_color(100, 116, 139)
        pdf.cell(48, 6, "ENDERECO DA PRESTACAO:")
        pdf.set_font("Helvetica", "", 8.5)
        pdf.set_text_color(30, 41, 59)
        pdf.multi_cell(128, 4.5, pdf.safe(item["endereco"]))

        # 5. MODALIDADE & PROCESSO RESUMIDO NO BANNER
        pdf.set_xy(18, 59)
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.set_text_color(71, 85, 105)
        pdf.cell(90, 5, pdf.safe(f"MODALIDADE: {item['modalidade']}"))
        pdf.cell(86, 5, pdf.safe(f"REGISTRO: {item['edital_num']}"), align="R", ln=True)

        # ════════════════════════════════════════════════════════════════════════
        # LOGO ABAIXO DO CABEÇALHO: 1. ESCOPO DO SERVIÇO
        # ════════════════════════════════════════════════════════════════════════
        pdf.set_y(73)
        pdf.set_fill_color(241, 245, 249)
        pdf.rect(12, 73, 186, 7, style="F")
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(15, 23, 42)
        pdf.set_xy(15, 74)
        pdf.cell(180, 5, "1. ESCOPO COMPLETO E DESCRICAO DOS SERVICOS A EXECUTAR", ln=True)

        # Caixa do Escopo
        pdf.set_xy(12, 81)
        pdf.set_draw_color(203, 213, 225)
        pdf.set_fill_color(255, 255, 255)
        pdf.rect(12, 81, 186, 48, style="FD")
        pdf.set_xy(16, 84)
        pdf.set_font("Helvetica", "", 8.5)
        pdf.set_text_color(51, 65, 85)
        pdf.multi_cell(178, 5.2, pdf.safe(item["escopo"]))

        # ════════════════════════════════════════════════════════════════════════
        # ABAIXO DO ESCOPO: 2. HABILITAÇÃO SEM ACERVO & DADOS DO PROCESSO
        # ════════════════════════════════════════════════════════════════════════
        
        # Seção 2: Por que NÃO precisa de Acervo
        pdf.set_y(132)
        pdf.set_fill_color(236, 253, 245) # Fundo verde claro de segurança
        pdf.rect(12, 132, 186, 7, style="F")
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(4, 120, 87) # Verde escuro
        pdf.set_xy(15, 133)
        pdf.cell(180, 5, "2. ENQUADRAMENTO JURIDICO: VIABILIDADE 100% SEM ACERVO CREA", ln=True)

        pdf.set_xy(12, 140)
        pdf.set_draw_color(167, 243, 208)
        pdf.set_fill_color(255, 255, 255)
        pdf.rect(12, 140, 186, 32, style="FD")
        pdf.set_xy(16, 143)
        pdf.set_font("Helvetica", "", 8.5)
        pdf.set_text_color(30, 41, 59)
        pdf.multi_cell(178, 5.2, pdf.safe(item["motivo_sem_acervo"]))

        # Seção 3: Dados Oficiais de Acesso & Plataforma
        pdf.set_y(175)
        pdf.set_fill_color(241, 245, 249)
        pdf.rect(12, 175, 186, 7, style="F")
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(15, 23, 42)
        pdf.set_xy(15, 176)
        pdf.cell(180, 5, "3. DADOS OFICIAIS DE DISPUTA & CONFERENCIA NO PORTAL (AUDITAVEL)", ln=True)

        pdf.set_xy(12, 183)
        pdf.set_draw_color(203, 213, 225)
        pdf.set_fill_color(255, 255, 255)
        pdf.rect(12, 183, 186, 52, style="FD")

        # Linhas de dados oficiais
        lines = [
            ("Amparo Legal:", item["amparo_legal"]),
            ("Numero de Controle PNCP:", item["processo_pncp"]),
            ("Criterio de Julgamento:", item["criterio"]),
            ("Contato do Orgao:", item["contato"]),
            ("Link Oficial PNCP:", item["link_pncp"])
        ]

        curr_y = 186
        for label, val in lines:
            pdf.set_xy(16, curr_y)
            pdf.set_font("Helvetica", "B", 8)
            pdf.set_text_color(71, 85, 105)
            pdf.cell(46, 5, label)
            
            if "http" in val:
                pdf.set_font("Helvetica", "U", 8)
                pdf.set_text_color(37, 99, 235)
                pdf.cell(130, 5, pdf.safe(val), link=val)
            else:
                pdf.set_font("Helvetica", "", 8)
                pdf.set_text_color(15, 23, 42)
                pdf.cell(130, 5, pdf.safe(val))
            curr_y += 7.5

        # Seção 4: Box de Ação Comercial / Próximos Passos
        pdf.set_y(239)
        pdf.set_fill_color(254, 243, 199) # Amarelo/Dourado claro
        pdf.set_draw_color(252, 211, 77)
        pdf.rect(12, 239, 186, 32, style="FD")
        
        pdf.set_xy(16, 241)
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.set_text_color(146, 64, 14)
        pdf.cell(178, 5, "ORIENTACAO DE DISPUTA PARA A EQUIPE DA OTTO PINTURAS:", ln=True)

        pdf.set_xy(16, 247)
        pdf.set_font("Helvetica", "", 8)
        pdf.set_text_color(120, 53, 15)
        dica = (
            "1. Baixar o Termo de Referencia no link PNCP acima;\n"
            "2. Emitir as CNDs regulares da empresa (Federal, Estadual, Municipal, FGTS e CNDT);\n"
            "3. Montar a planilha de composicao de BDI e custos diretos;\n"
            "4. Enviar a proposta de precos dentro do prazo na plataforma sem necessidade de apresentar CAT do CREA."
        )
        pdf.multi_cell(178, 4.5, pdf.safe(dica))

    # Cria diretório se não existir
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    pdf.output(output_path)
    print(f"PDF gerado com sucesso em: {output_path}")

if __name__ == "__main__":
    out1 = "backend/reports/Relatorio_10_Obras_Licitacoes_Sem_Acervo.pdf"
    build_pdf(out1)
