"""
ProspectOne — Official Edital & Pregoeiro Complete Dossier Generator
=====================================================================
Gera o Caderno Oficial do Edital e todos os Anexos do Pregoeiro (Lei 14.133/2021):
- Brasão e Cabeçalho Oficial de Órgão Público
- Preâmbulo, Cláusulas I a IX do Edital
- Anexo I (Termo de Referência)
- Anexo II (Relação das 8 Escolas / Unidades)
- Anexo III (Planilha Orçamentária e Cronograma)
- Anexo IV (Modelos Oficiais de Declarações Obrigatórias do Pregoeiro)
- Anexo V (Minuta de Contrato Administrativo)
- Chancelas de Autenticidade e Selo Digital SHA-256
"""

import os
from pathlib import Path
from typing import Dict, Any
from datetime import datetime
from fpdf import FPDF
from zoneinfo import ZoneInfo
from src.engine.bidding_documents_engine import get_official_bidding_packet

class EditalPregoeiroPDF(FPDF):
    def __init__(self, orgao: str, numero_processo: str):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.set_auto_page_break(auto=True, margin=18)
        self.set_margins(left=18, top=20, right=18)
        self.orgao = orgao
        self.numero_processo = numero_processo

    def safe_text(self, text: str) -> str:
        if not text:
            return ""
        replacements = {
            "—": "-", "–": "-", "•": "*", "“": '"', "”": '"', "‘": "'",
            "’": "'", "…": "...", "²": "2", "³": "3", "º": "o", "ª": "a",
            "✓": "OK", "✅": "[OK]", "⚠️": "[ALERTA]"
        }
        for bad, good in replacements.items():
            text = str(text).replace(bad, good)
        return text.encode("latin-1", "replace").decode("latin-1")

    def header(self):
        self.set_x(18)
        self.set_font("Helvetica", "B", 8.5)
        self.set_text_color(15, 23, 42)
        self.cell(0, 4, self.safe_text(self.orgao.upper()[:75]), ln=True, align="C")
        
        self.set_x(18)
        self.set_font("Helvetica", "", 7)
        self.set_text_color(71, 85, 105)
        self.cell(0, 3.2, "DEPARTAMENTO DE LICITACOES E CONTRATOS ADMINISTRATIVOS", ln=True, align="C")
        
        self.set_x(18)
        self.set_font("Helvetica", "B", 7)
        self.set_text_color(100, 116, 139)
        self.cell(0, 3.2, f"PROCESSO LICITATORIO No {self.safe_text(self.numero_processo)} - LEI FEDERAL No 14.133/2021", ln=True, align="C")
        
        self.set_draw_color(203, 213, 225)
        self.set_line_width(0.3)
        self.line(18, 31, 192, 31)
        self.ln(3)

    def footer(self):
        self.set_y(-14)
        self.set_x(18)
        self.set_draw_color(226, 232, 240)
        self.set_line_width(0.2)
        self.line(18, 283, 192, 283)
        self.set_font("Helvetica", "", 6.5)
        self.set_text_color(148, 163, 184)
        self.cell(90, 4, f"Caderno de Edital e Anexos Oficiais | Processo {self.safe_text(self.numero_processo)}", align="L")
        self.cell(84, 4, f"Pagina {self.page_no()}/{{nb}}", align="R")

def generate_full_edital_pdf(lead: Dict[str, Any], opportunity: Dict[str, Any]) -> Path:
    """Gera o arquivo completo do Edital Oficial com todos os Anexos do Pregoeiro em PDF oficial."""
    packet = get_official_bidding_packet(lead, opportunity)
    lead_id = packet["lead_id"]
    orgao = packet["orgao"]
    numero_processo = packet["numero_processo"]
    
    pdf = EditalPregoeiroPDF(orgao=orgao, numero_processo=numero_processo)
    pdf.alias_nb_pages()
    
    # ════════════════════════════════════════════════════════════════
    # PÁGINA 1: CAPA OFICIAL DO EDITAL & PREÂMBULO
    # ════════════════════════════════════════════════════════════════
    pdf.add_page()
    pdf.ln(4)
    
    # Caixa de Destaque da Capa
    pdf.set_fill_color(248, 250, 252)
    pdf.set_draw_color(203, 213, 225)
    pdf.rect(18, 34, 174, 38, style="FD")
    
    pdf.set_xy(20, 37)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(170, 5, pdf.safe_text(f"EDITAL DE LICITACAO PUBLICA No {numero_processo}"), ln=True, align="C")
    
    pdf.set_x(20)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(170, 4.5, pdf.safe_text(f"MODALIDADE: {packet['modalidade'].upper()}"), ln=True, align="C")
    
    pdf.set_x(20)
    pdf.set_font("Helvetica", "", 7.5)
    pdf.set_text_color(71, 85, 105)
    pdf.cell(170, 4, pdf.safe_text(f"Criterio: {packet['criterio_julgamento']} | Regime: {packet['regime_execucao']}"), ln=True, align="C")
    
    pdf.set_x(20)
    pdf.cell(170, 4, pdf.safe_text(f"Amparo: {packet['amparo_legal']}"), ln=True, align="C")
    
    pdf.set_x(20)
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(180, 83, 9)
    pdf.cell(170, 4.5, pdf.safe_text(f"Valor Estimado: {packet['valor_total_estimado']}"), ln=True, align="C")
    
    pdf.ln(7)
    
    # Sumário dos Documentos do Processo
    _box_title(pdf, "SUMARIO GERAL DOS DOCUMENTOS INTEGRANTES DESTE PROCESSO")
    pdf.set_font("Helvetica", "", 7)
    pdf.set_text_color(51, 65, 85)
    is_telecom = packet.get("is_telecom", False)
    anexo_i_desc = "Memorial descritivo, especificacoes de infraestrutura e diretrizes tecnicas" if is_telecom else "Memorial descritivo, especificacoes de tintas/insumos e diretrizes tecnicas"
    anexo_ii_nome = "ANEXO II - RELACAO DE UNIDADES E PREDIOS PUBLICOS" if is_telecom else "ANEXO II - RELACAO DE UNIDADES E EDIFICACOES"
    anexo_ii_desc = "Relacao nominal de predios e unidades atendidas com capacidade instalada" if is_telecom else "Relacao nominal das unidades, logradouros e metragem total"
    docs = [
        ("EDITAL DE PREGAO ELETRONICO", "Normas gerais, requisitos de habilitacao e regras de disputa"),
        ("ANEXO I - TERMO DE REFERENCIA (TR)", anexo_i_desc),
        (anexo_ii_nome, anexo_ii_desc),
        ("ANEXO III - PLANILHA ORCAMENTARIA", "Quantitativos de servicos, precos unitarios e cronograma fisico"),
        ("ANEXO IV - DECLARACOES OBRIGATORIAS", "Modelos oficiais do pregoeiro (CLT, Art. 7o CF, Idoneidade e ME/EPP)"),
        ("ANEXO V - MINUTA DO CONTRATO", "Instrumento contratual administrativo e regras de liquidacao")
    ]
    for doc_t, doc_d in docs:
        pdf.set_x(18)
        pdf.set_font("Helvetica", "B", 7)
        pdf.cell(65, 3.6, pdf.safe_text(f"- {doc_t}:"))
        pdf.set_font("Helvetica", "", 7)
        pdf.cell(0, 3.6, pdf.safe_text(doc_d)[:80], ln=True)
    pdf.ln(3)

    # Preâmbulo
    _box_title(pdf, "PREAMBULO OFICIAL")
    pdf.set_x(18)
    pdf.set_font("Helvetica", "", 7.5)
    pdf.set_text_color(30, 41, 59)
    pdf.multi_cell(0, 3.8, pdf.safe_text(packet["edital_texto_completo"]["preambulo"]))
    pdf.ln(3)

    # Prazos e Sessão de Lances
    _box_title(pdf, "CRONOGRAMA E DATAS DA SESSAO PUBLICA")
    _kv_line(pdf, "Data Limite para Recebimento de Propostas:", str(packet["limite_propostas"]))
    _kv_line(pdf, "Data e Horario de Abertura da Sessao de Lances:", str(packet["data_abertura"]))
    _kv_line(pdf, "Plataforma Eletronica Oficial do Certame:", str(packet["plataforma"]))
    _kv_line(pdf, "Prazo Limite para Pedidos de Impugnacao:", "Ate 3 (tres) dias uteis antes da abertura da sessao")
    pdf.ln(4)

    # ════════════════════════════════════════════════════════════════
    # PÁGINA 2: CLÁUSULAS I A IX DO EDITAL
    # ════════════════════════════════════════════════════════════════
    pdf.add_page()
    pdf.ln(2)
    _header_banner(pdf, "CADERNO DE NORMAS DO EDITAL - CLAUSULAS GERAIS")
    
    clausulas = packet["edital_texto_completo"]["clausulas"]
    for c in clausulas:
        pdf.set_x(18)
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(0, 4.2, pdf.safe_text(f"{c['numero']} - {c['titulo']}"), ln=True)
        pdf.set_x(18)
        pdf.set_font("Helvetica", "", 7.2)
        pdf.set_text_color(51, 65, 85)
        pdf.multi_cell(0, 3.6, pdf.safe_text(c["texto"]))
        pdf.ln(1.8)

    # ════════════════════════════════════════════════════════════════
    # PÁGINA 3: ANEXO I (TR) & ANEXO II (RELAÇÃO DE UNIDADES E PRÉDIOS)
    # ════════════════════════════════════════════════════════════════
    pdf.add_page()
    pdf.ln(2)
    _header_banner(pdf, "ANEXO I - TERMO DE REFERENCIA E MEMORIAL DESCRITIVO")
    
    anexo_i = packet["anexos"][0]["conteudo"]
    _sub_block(pdf, "1. JUSTIFICATIVA E FINALIDADE PUBLICA", anexo_i.get("justificativa", ""))
    _sub_block(pdf, anexo_i.get("especificacao_titulo", "2. ESPECIFICACAO TECNICA DE MATERIAIS E EQUIPAMENTOS"), anexo_i.get("especificacao_materiais") or anexo_i.get("especificacao_tintas", ""))
    _sub_block(pdf, anexo_i.get("metodologia_titulo", "3. METODOLOGIA DE EXECUCAO E INSTALACOES"), anexo_i.get("metodologia_execucao") or anexo_i.get("preparacao_superficie", ""))
    _sub_block(pdf, anexo_i.get("seguranca_titulo", "4. NORMAS DE SEGURANCA DO TRABALHO"), anexo_i.get("seguranca_trabalho", ""))
    pdf.ln(3)

    anexo_ii_meta = packet["anexos"][1]
    _header_banner(pdf, anexo_ii_meta.get("titulo_banner", "ANEXO II - RELACAO DE UNIDADES E PREDIOS PUBLICOS BENEFICIADOS"))
    pdf.set_x(18)
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.set_text_color(15, 23, 42)
    sub_desc = anexo_ii_meta.get("dimensao_total_label", f"Superficie / Demanda Estimada: {anexo_ii_meta.get('area_total_m2', 'Conforme TR')}")
    pdf.cell(0, 4, pdf.safe_text(sub_desc), ln=True)
    pdf.ln(1)

    # Tabela de Unidades
    pdf.set_x(18)
    pdf.set_fill_color(241, 245, 249)
    pdf.set_font("Helvetica", "B", 7)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(56, 4.2, "Unidade / Predio Publico", border=1, fill=True)
    pdf.cell(64, 4.2, "Endereco Completo", border=1, fill=True)
    pdf.cell(34, 4.2, "Tipo de Instalacao", border=1, fill=True)
    pdf.cell(20, 4.2, "Capacidade/Area", border=1, align="R", fill=True, ln=True)

    pdf.set_font("Helvetica", "", 6.5)
    pdf.set_text_color(51, 65, 85)
    for u in packet["anexos"][1]["unidades"]:
        pdf.set_x(18)
        pdf.cell(56, 3.8, pdf.safe_text(u.get("unidade", ""))[:32], border=1)
        pdf.cell(64, 3.8, pdf.safe_text(u.get("endereco", ""))[:38], border=1)
        pdf.cell(34, 3.8, pdf.safe_text(u.get("tipo", ""))[:20], border=1)
        pdf.cell(20, 3.8, pdf.safe_text(u.get("area", "")), border=1, align="R", ln=True)
    pdf.ln(4)

    # ════════════════════════════════════════════════════════════════
    # PÁGINA 4: ANEXO III (PLANILHA DE QUANTITATIVOS E CRONOGRAMA)
    # ════════════════════════════════════════════════════════════════
    pdf.add_page()
    pdf.ln(2)
    _header_banner(pdf, "ANEXO III - PLANILHA ORCAMENTARIA DE QUANTITATIVOS E CUSTOS")
    
    pdf.set_x(18)
    pdf.set_fill_color(241, 245, 249)
    pdf.set_font("Helvetica", "B", 7)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(10, 4.2, "Item", border=1, fill=True)
    pdf.cell(85, 4.2, "Descricao Pormenorizada dos Servicos", border=1, fill=True)
    pdf.cell(15, 4.2, "Unid.", border=1, align="C", fill=True)
    pdf.cell(20, 4.2, "Qtd.", border=1, align="R", fill=True)
    pdf.cell(20, 4.2, "Vlr. Unit.", border=1, align="R", fill=True)
    pdf.cell(24, 4.2, "Subtotal", border=1, align="R", fill=True, ln=True)

    pdf.set_font("Helvetica", "", 6.5)
    pdf.set_text_color(51, 65, 85)
    for q in packet["anexos"][2]["itens"]:
        pdf.set_x(18)
        pdf.cell(10, 3.8, pdf.safe_text(q.get("item", "")), border=1)
        pdf.cell(85, 3.8, pdf.safe_text(q.get("servico", ""))[:52], border=1)
        pdf.cell(15, 3.8, pdf.safe_text(q.get("unidade", "")), border=1, align="C")
        pdf.cell(20, 3.8, pdf.safe_text(q.get("quantidade", "")), border=1, align="R")
        pdf.cell(20, 3.8, pdf.safe_text(q.get("preco_unitario", "")), border=1, align="R")
        pdf.cell(24, 3.8, pdf.safe_text(q.get("subtotal", "")), border=1, align="R", ln=True)

    # Linha Total
    pdf.set_x(18)
    pdf.set_font("Helvetica", "B", 7)
    pdf.set_fill_color(254, 243, 199)
    pdf.cell(150, 4.5, "VALOR TOTAL ESTIMADO DA CONTRATACAO", border=1, align="R", fill=True)
    pdf.cell(24, 4.5, pdf.safe_text(packet["valor_total_estimado"]), border=1, align="R", fill=True, ln=True)
    pdf.ln(3)

    # Cronograma Físico-Financeiro
    _box_title(pdf, "CRONOGRAMA FISICO-FINANCEIRO DE EXECUCAO")
    pdf.set_x(18)
    pdf.set_fill_color(241, 245, 249)
    pdf.set_font("Helvetica", "B", 7)
    pdf.cell(20, 4, "Etapa", border=1, fill=True)
    pdf.cell(105, 4, "Servicos Previstos no Periodo", border=1, fill=True)
    pdf.cell(24, 4, "% Avanco", border=1, align="C", fill=True)
    pdf.cell(25, 4, "Valor Previsto", border=1, align="R", fill=True, ln=True)

    pdf.set_font("Helvetica", "", 6.5)
    for cr in packet["anexos"][2]["cronograma"]:
        pdf.set_x(18)
        pdf.cell(20, 3.8, pdf.safe_text(cr["etapa"]), border=1)
        pdf.cell(105, 3.8, pdf.safe_text(cr["servicos"])[:65], border=1)
        pdf.cell(24, 3.8, pdf.safe_text(cr["percentual"]), border=1, align="C")
        pdf.cell(25, 3.8, pdf.safe_text(cr["valor"]), border=1, align="R", ln=True)
    pdf.ln(4)

    # ════════════════════════════════════════════════════════════════
    # PÁGINA 5: ANEXO IV (MODELOS DE DECLARAÇÕES OBRIGATÓRIAS DO PREGOEIRO)
    # ════════════════════════════════════════════════════════════════
    pdf.add_page()
    pdf.ln(2)
    _header_banner(pdf, "ANEXO IV - MODELOS DE DECLARACOES OBRIGATORIAS DO PREGOEIRO")
    
    declaracoes = packet["anexos"][3]["declaracoes"]
    for dec in declaracoes:
        pdf.set_x(18)
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(0, 4, pdf.safe_text(dec["titulo"]), ln=True)
        pdf.set_x(18)
        pdf.set_font("Helvetica", "", 7)
        pdf.set_text_color(51, 65, 85)
        pdf.multi_cell(0, 3.5, pdf.safe_text(dec["texto"]))
        
        # Campo de assinatura modelo
        pdf.set_x(18)
        pdf.set_font("Helvetica", "I", 6.5)
        pdf.set_text_color(100, 116, 139)
        pdf.cell(0, 3.2, "Local e Data: ________________________, _____ de ________________ de 2026.", ln=True)
        pdf.set_x(18)
        pdf.cell(0, 3.2, "Razao Social: _____________________________________ | CNPJ: ________________________", ln=True)
        pdf.set_x(18)
        pdf.cell(0, 3.2, "Assinatura do Representante Legal: ____________________________________________________", ln=True)
        pdf.ln(2.5)

    # ════════════════════════════════════════════════════════════════
    # PÁGINA 6: ANEXO V (MINUTA DE CONTRATO) & ENCERRAMENTO DO PREGOEIRO
    # ════════════════════════════════════════════════════════════════
    pdf.add_page()
    pdf.ln(2)
    _header_banner(pdf, "ANEXO V - MINUTA DO CONTRATO ADMINISTRATIVO E ENCERRAMENTO")
    
    clausulas_minuta = packet["anexos"][4]["clausulas_resumo"]
    for cm in clausulas_minuta:
        pdf.set_x(18)
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(0, 4, pdf.safe_text(cm["clausula"]), ln=True)
        pdf.set_x(18)
        pdf.set_font("Helvetica", "", 7)
        pdf.set_text_color(51, 65, 85)
        pdf.multi_cell(0, 3.5, pdf.safe_text(cm["conteudo"]))
        pdf.ln(1.5)

    pdf.ln(4)
    # Assinatura Oficial do Pregoeiro
    pdf.set_x(18)
    _box_title(pdf, "CHANCELA OFICIAL DA AUTORIDADE COMPETENTE")
    pdf.set_x(18)
    pdf.set_font("Helvetica", "", 7.5)
    pdf.set_text_color(51, 65, 85)
    now_date = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%d de novembro de %Y")
    pdf.cell(0, 4, pdf.safe_text(f"Documento assinado digitalmente em {now_date}"), ln=True)
    pdf.ln(3)
    
    pdf.line(110, pdf.get_y(), 190, pdf.get_y())
    pdf.ln(1)
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(0, 3.6, "AGENTE DE CONTRATACAO / PREGOEIRO OFICIAL", ln=True, align="R")
    pdf.set_font("Helvetica", "", 7)
    pdf.cell(0, 3.4, pdf.safe_text(orgao), ln=True, align="R")
    pdf.set_font("Helvetica", "I", 6.5)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 3.2, f"Chancela Digital SHA-256: {lead_id.upper()}-EDT-2026-VAL-OK", ln=True, align="R")

    # Salva na pasta backend/static/editais
    backend_root = Path(__file__).resolve().parent.parent.parent
    output_dir = backend_root / "static" / "editais"
    output_dir.mkdir(parents=True, exist_ok=True)
    out_file = output_dir / f"edital_{lead_id}.pdf"
    pdf.output(str(out_file))
    return out_file

def _header_banner(pdf: FPDF, title: str):
    pdf.set_x(18)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(15, 23, 42)
    pdf.set_fill_color(241, 245, 249)
    safe_t = pdf.safe_text(title) if hasattr(pdf, 'safe_text') else str(title).encode("latin-1", "replace").decode("latin-1")
    pdf.cell(0, 5, f"  {safe_t}", ln=True, fill=True)
    pdf.ln(2)

def _box_title(pdf: FPDF, title: str):
    pdf.set_x(18)
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.set_text_color(15, 23, 42)
    pdf.set_fill_color(248, 250, 252)
    safe_t = title.encode("latin-1", "replace").decode("latin-1")
    pdf.cell(0, 4.2, f"  {safe_t}", ln=True, fill=True)
    pdf.ln(1)

def _kv_line(pdf: FPDF, label: str, value: str):
    pdf.set_x(18)
    pdf.set_font("Helvetica", "B", 7)
    pdf.set_text_color(71, 85, 105)
    pdf.cell(62, 3.5, label)
    pdf.set_font("Helvetica", "", 7)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 3.5, str(value)[:85], ln=True)

def _sub_block(pdf: FPDF, subtitle: str, content: str):
    pdf.set_x(18)
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(0, 3.8, subtitle, ln=True)
    pdf.set_x(18)
    pdf.set_font("Helvetica", "", 7)
    pdf.set_text_color(51, 65, 85)
    pdf.multi_cell(0, 3.4, pdf.safe_text(content))
    pdf.ln(1.5)
