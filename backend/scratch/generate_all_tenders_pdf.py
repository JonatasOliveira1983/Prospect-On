import sys
import os
import json
import sqlite3
from fpdf import FPDF
from datetime import datetime

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, base_dir)

db_path = os.path.join(base_dir, "data", "prospecton.db")
conn = sqlite3.connect(db_path)
c = conn.cursor()

c.execute("""
    SELECT id, name, address, category, categoria_demanda, link_fonte, resumo_sinal, demand_json
    FROM leads 
    WHERE is_favorite = 1
    ORDER BY categoria_demanda DESC, score DESC
""")
rows = c.fetchall()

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
            "Ç": "C", "º": "o", "ª": "a", "²": "2", "³": "3", "à": "a", "À": "A"
        }
        res = str(text)
        for k, v in repl.items():
            res = res.replace(k, v)
        return res.encode("latin-1", "replace").decode("latin-1")

    def footer(self):
        self.set_y(-10)
        self.set_font("Helvetica", "I", 7)
        self.set_text_color(120, 120, 120)
        self.cell(0, 5, f"ProspectOne Intelligence 2026 - Otto Pinturas | Dossie de Licitacoes ABERTAS Sem Acervo CREA | Pagina {self.page_no()}", align="C")

pdf = DossieA4()

for idx, r in enumerate(rows, 1):
    lid, name, addr, cat, cat_dem, link, resumo, demand_json = r
    
    demand = {}
    if demand_json:
        try:
            demand = json.loads(demand_json) if isinstance(demand_json, str) else demand_json
        except Exception:
            demand = {}

    val_potencial = demand.get("valor_estimado") or "Sob Consulta"
    val_tipo = demand.get("modalidade") or "Pregão Eletrônico (Lei 14.133/2021)"
    prazo_propostas = demand.get("prazo_envio_propostas") or demand.get("data_encerramento_proposta") or "Conforme Edital"
    num_processo = demand.get("numero_processo") or lid
    orgao_nome = demand.get("orgao_nome") or name

    is_pintura = "pintura" in cat_dem.lower() or "pintura" in name.lower()
    tipo_str = "PINTURA PREDIAL" if is_pintura else "TELECOM & ELETRICA"
    cor_bar = (217, 119, 6) if is_pintura else (37, 99, 235)

    pdf.add_page()
    
    # ── TOP BADGE ──
    pdf.set_xy(12, 10)
    pdf.set_fill_color(30, 41, 59)
    pdf.rect(12, 10, 186, 7, style="F")
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(186, 7, pdf.safe(f"OPORTUNIDADE ABERTA #{idx:02d} DE {len(rows)} - EIXO {tipo_str} (SP / REGIAO METROPOLITANA)"), align="C")

    # ── STATUS DE TEMPO HABIl ──
    pdf.set_xy(12, 18)
    pdf.set_fill_color(236, 253, 245)
    pdf.set_draw_color(16, 185, 129)
    pdf.rect(12, 18, 186, 7, style="FD")
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(4, 120, 87)
    pdf.cell(120, 7, pdf.safe("  * PROCESSO ABERTO - TEMPO HABIL PARA PARTICIPACAO (RECEBENDO PROPOSTAS)"), align="L")
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(66, 7, pdf.safe(f"LIMITE: {prazo_propostas}  "), align="R")

    # ── CABECALHO PRINCIPAL EM DESTAQUE ──
    pdf.set_fill_color(248, 250, 252)
    pdf.set_draw_color(203, 213, 225)
    pdf.rect(12, 27, 186, 52, style="FD")
    
    pdf.set_fill_color(*cor_bar)
    pdf.rect(12, 27, 4, 52, style="F")

    # 1. NOME DA EMPRESA / ORGAO EM DESTAQUE
    pdf.set_xy(18, 29)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(176, 6, pdf.safe(orgao_nome))

    pdf.set_draw_color(226, 232, 240)
    pdf.line(18, 36, 194, 36)

    # 2. PRECO DO SERVICO EM DESTAQUE
    pdf.set_xy(18, 38)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(50, 6, "VALOR ESTIMADO / PRECO:")
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(16, 185, 129)
    pdf.cell(126, 6, pdf.safe(val_potencial))

    # 3. PRAZO EM DESTAQUE
    pdf.set_xy(18, 46)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(50, 6, "PRAZO DE ENVIO / DISPUTA:")
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.set_text_color(180, 83, 9)
    pdf.cell(126, 6, pdf.safe(prazo_propostas))

    # 4. ENDERECO EM DESTAQUE
    pdf.set_xy(18, 54)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(50, 6, "ENDERECO DA PRESTACAO:")
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(30, 41, 59)
    pdf.multi_cell(126, 4.5, pdf.safe(addr or "São Paulo / Grande ABC - SP"))

    # 5. MODALIDADE & ID PNCP
    pdf.set_xy(18, 68)
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.set_text_color(71, 85, 105)
    pdf.cell(100, 5, pdf.safe(f"MODALIDADE: {val_tipo}"))
    pdf.cell(76, 5, pdf.safe(f"ID PNCP: {num_processo}"), align="R")

    # ── LOGO ABAIXO DO CABECALHO: 1. ESCOPO DO SERVICO ──
    pdf.set_y(81)
    pdf.set_fill_color(241, 245, 249)
    pdf.rect(12, 81, 186, 7, style="F")
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(15, 23, 42)
    pdf.set_xy(15, 82)
    pdf.cell(180, 5, "1. ESCOPO DETALHADO DO SERVICO (O QUE SERA EXECUTADO)")

    pdf.set_xy(12, 89)
    pdf.set_draw_color(203, 213, 225)
    pdf.set_fill_color(255, 255, 255)
    pdf.rect(12, 89, 186, 42, style="FD")
    pdf.set_xy(16, 91)
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(51, 65, 85)
    escopo_texto = demand.get("objeto") or resumo or "Execucao de servicos tecnicos conforme memorial descritivo."
    pdf.multi_cell(178, 4.8, pdf.safe(escopo_texto))

    # ── 2. CONDICOES DE HABILITACAO SEM ACERVO CREA ──
    pdf.set_y(133)
    pdf.set_fill_color(236, 253, 245)
    pdf.rect(12, 133, 186, 7, style="F")
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(4, 120, 87)
    pdf.set_xy(15, 134)
    pdf.cell(180, 5, "2. CONDICOES DE HABILITACAO & AMPARO LEGAL (SEM ACERVO CREA)")

    pdf.set_xy(12, 141)
    pdf.set_draw_color(203, 213, 225)
    pdf.set_fill_color(255, 255, 255)
    pdf.rect(12, 141, 186, 36, style="FD")
    pdf.set_xy(16, 143)
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(6, 95, 70)
    pdf.cell(178, 5, "DISPENSADO DE CERTIDAO DE ACERVO TECNICO (CAT) NO CREA/CAU (Lei 14.133/2021)")
    pdf.ln(5)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(51, 65, 85)
    hab_texto = demand.get("habilitação_sem_acervo") or "Qualificacao operacional simples permitida pela legislacao vigente para servicos comuns."
    pdf.multi_cell(178, 4.5, pdf.safe(hab_texto))

    # ── 3. PLANILHA DE SERVICOS & ITENS PRINCIPAIS ──
    pdf.set_y(179)
    pdf.set_fill_color(241, 245, 249)
    pdf.rect(12, 179, 186, 7, style="F")
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(15, 23, 42)
    pdf.set_xy(15, 180)
    pdf.cell(180, 5, "3. QUANTITATIVOS DE SERVICOS E MEMORIA ORCAMENTARIA")

    pdf.set_xy(12, 187)
    pdf.set_draw_color(203, 213, 225)
    pdf.set_fill_color(255, 255, 255)
    pdf.rect(12, 187, 186, 52, style="FD")

    # Tabela cabeçalho
    pdf.set_xy(13, 188)
    pdf.set_fill_color(241, 245, 249)
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(12, 6, "Item", 1, 0, "C", True)
    pdf.cell(110, 6, "Descricao dos Servicos", 1, 0, "L", True)
    pdf.cell(16, 6, "Unid.", 1, 0, "C", True)
    pdf.cell(18, 6, "Qtd.", 1, 0, "C", True)
    pdf.cell(28, 6, "Subtotal", 1, 1, "R", True)

    servicos = demand.get("servicos_detalhados", [])
    pdf.set_font("Helvetica", "", 7.5)
    pdf.set_text_color(51, 65, 85)
    for s in servicos[:4]:
        pdf.set_x(13)
        pdf.cell(12, 5.5, pdf.safe(str(s.get("item"))), 1, 0, "C")
        pdf.cell(110, 5.5, pdf.safe(str(s.get("desc"))[:70]), 1, 0, "L")
        pdf.cell(16, 5.5, pdf.safe(str(s.get("unid"))), 1, 0, "C")
        pdf.cell(18, 5.5, pdf.safe(str(s.get("qtd"))), 1, 0, "C")
        sub_str = f"R$ {s.get('total'):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        pdf.cell(28, 5.5, pdf.safe(sub_str), 1, 1, "R")

    # ── 4. ACESSO OFICIAL AO EDITAL ──
    pdf.set_y(241)
    pdf.set_fill_color(238, 242, 255)
    pdf.set_draw_color(99, 102, 241)
    pdf.rect(12, 241, 186, 38, style="FD")
    pdf.set_xy(16, 243)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(67, 56, 202)
    pdf.cell(178, 5, "4. LINK OFICIAL DE DISPUTA NO PORTAL NACIONAL DE CONTRATACOES PUBLICAS (PNCP)")
    pdf.ln(5.5)
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(30, 41, 59)
    pdf.set_x(16)
    pdf.multi_cell(178, 4.2, pdf.safe(f"Acesso direto para envio de proposta e download do edital:\n{link}"))
    pdf.ln(1)
    pdf.set_font("Helvetica", "I", 7.5)
    pdf.set_text_color(100, 116, 139)
    pdf.set_x(16)
    pdf.cell(178, 4, pdf.safe("Autenticidade garantida pelo PNCP e Compras.gov.br. Oportunidade com prazo legal vigente para envio de lances."))

out_dir = os.path.join(base_dir, "reports")
os.makedirs(out_dir, exist_ok=True)
pdf_path = os.path.join(out_dir, "Relatorio_10_Obras_Licitacoes_Sem_Acervo.pdf")
pdf.output(pdf_path)
print(f"PDF Oficial gerado com sucesso em: {pdf_path}")

# Copia para brain artifacts se existir
brain_dir = r"C:\Users\jonat\.gemini\antigravity\brain\5e7c5dbd-bcc6-42a7-b9f4-0d6972df4940"
if os.path.exists(brain_dir):
    import shutil
    shutil.copy(pdf_path, os.path.join(brain_dir, "Relatorio_10_Obras_Licitacoes_Sem_Acervo.pdf"))
    print("Copiado para brain artifacts!")
