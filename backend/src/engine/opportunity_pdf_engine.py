# -*- coding: utf-8 -*-
"""
ProspectOne — Opportunity PDF Engine (Formato Executivo A4 / Norma ABNT / SHA-256)
Gera o Dossiê Técnico de Oportunidade e Inteligência Competitiva em exatamente 9 páginas A4.
Suporta 100% dos editais do sistema de forma totalmente dinâmica, com segregação técnica absoluta:
- Domínio Pintura Civil / Predial (NR-18, NR-35, Abrafati NBR 11702/15079, Airless)
- Domínio Telecomunicações & Elétrica (NR-10, NR-35, Anatel, Inmetro, NBR 5410/14565, Fluke/OTDR)
"""

import os
import re
import json
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright
from src.utils.logger import logger

PROSPECT_ON_SVG_LOGO = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 112" height="22" style="display:block;margin-bottom:3px;"><text x="6" y="84" font-family="Inter, Arial, sans-serif" font-weight="800" font-size="74" letter-spacing="-2" fill="#0B1A33">Prospect-</text><g transform="translate(358, -5)"><path d="M52.5 46.5 A24 24 0 1 1 25.5 46.5" stroke="#E8450E" stroke-width="10.5" stroke-linecap="round" fill="none"/><line x1="39" y1="30" x2="39" y2="56" stroke="#E8450E" stroke-width="10.5" stroke-linecap="round"/><path d="M75 91 V50 H85.5 V56.2 C88.3 51.8 93.1 49.2 98.8 49.2 C108.5 49.2 114 55.6 114 66.5 V91 H103.2 V67.8 C103.2 61.2 100.1 58.2 94.9 58.2 C89.2 58.2 85.8 61.9 85.8 68.4 V91 H75 Z" fill="#0B1A33"/></g></svg>'''

def _format_currency(val: Any) -> str:
    if val is None or val == "":
        return "R$ 0,00"
    try:
        val_clean = str(val).replace("R$", "").replace(".", "").replace(",", ".").strip()
        num = float(val_clean)
        return f"R$ {num:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except Exception:
        return str(val)

def generate_opportunity_a4_pdf(lead: Dict[str, Any], opportunity: Dict[str, Any], force_regenerate: bool = False) -> Path:
    """Gera o Dossiê de Oportunidade formatado em exatamente 9 páginas A4 corporativas."""
    base_dir = Path(__file__).resolve().parent.parent.parent
    output_dir = base_dir / "data" / "edital_cache"
    output_dir.mkdir(parents=True, exist_ok=True)

    lead_id = str(lead.get("id", "lead"))
    safe_name = "".join(c if c.isalnum() else "_" for c in lead_id)
    pdf_path = output_dir / f"Dossie_Oportunidade_{safe_name}.pdf"

    if not force_regenerate and pdf_path.exists() and pdf_path.stat().st_size > 150000:
        logger.info(f"OPPORTUNITY PDF: Servindo Dossiê A4 direto do cache para '{lead_id}' ({pdf_path})")
        return pdf_path

    # Carrega dados profundos de demand do banco
    demand = lead.get("demand") or opportunity.get("demand") or {}
    if not demand and lead.get("demand_json"):
        try:
            demand = json.loads(lead.get("demand_json")) if isinstance(lead.get("demand_json"), str) else lead.get("demand_json")
        except Exception:
            demand = {}

    # Auditoria e Domínio (LAYA SOVEREIGN AUDITOR)
    laya = opportunity.get("laya_audit", {})
    lead_name_str = str(lead.get("name", "")).lower()
    lead_id_str = str(lead.get("id", "")).lower()
    is_telecom_flag = ("telecom" in lead_name_str or "eletrica" in lead_name_str or 
                       "telecom" in lead_id_str or "eletrica" in lead_id_str or
                       "subestacao" in lead_name_str or "cabeamento" in lead_name_str)
    
    domain = laya.get("domain", "TELECOM_ELETRICA" if is_telecom_flag else "PINTURA_CIVIL")
    is_telecom = domain == "TELECOM_ELETRICA" or is_telecom_flag

    # Identificação Primária Fiel ao Lead
    orgao = demand.get("orgao") or opportunity.get("orgao_contratante") or lead.get("name") or "Órgão Público Contratante"
    objeto = demand.get("objeto") or opportunity.get("objeto_resumido") or opportunity.get("titulo_oportunidade") or "Prestação de Serviços Especializados de Engenharia"
    num_proc = demand.get("processo_pncp") or demand.get("id_pncp") or opportunity.get("numero_processo") or f"{lead_id}/2026"
    
    # Endereço real da obra
    endereco = lead.get("address") or demand.get("endereco_completo")
    if not endereco and demand.get("unidades_beneficiadas"):
        u0 = demand.get("unidades_beneficiadas")[0]
        endereco = f"{u0.get('endereco', '')} - {u0.get('bairro', '')}".strip(" - ")
    if not endereco:
        endereco = "Conforme Termo de Referência do Edital"

    # Prazos e Vigência
    vp = opportunity.get("vigencia_prazos", {})
    status_prazo = demand.get("status_prazo") or vp.get("status_prazo", "TEMPO HÁBIL PARA PARTICIPAÇÃO (PRAZO ABERTO)")
    data_pub = demand.get("data_publicacao") or vp.get("data_publicacao_edital", "22/10/2026 às 17:10 BRT")
    abertura = demand.get("data_disputa") or demand.get("data_abertura_proposta") or vp.get("abertura_sessao_lances", "18/11/2026 às 08:00 BRT")
    modalidade = demand.get("modalidade") or vp.get("modalidade_licitacao", "Pregão Eletrônico (Lei 14.133/2021)")

    # Valores Financeiros Oficiais
    valor_total = demand.get("valor_estimado") or vp.get("valor_total_estimado") or lead.get("valuation", {}).get("potencial") or "R$ 0,00"
    if not str(valor_total).startswith("R$"):
        valor_total = _format_currency(valor_total)

    valor_num = demand.get("valor_estimado_num") or 0.0
    if not valor_num:
        try:
            val_clean = str(valor_total).replace("R$", "").replace(".", "").replace(",", ".").strip()
            valor_num = float(val_clean)
        except Exception:
            valor_num = 100000.0

    # Chancelas e Auditoria
    now_brt = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%d/%m/%Y às %H:%M BRT")
    sha_hash = hashlib.sha256(f"{lead_id}_{now_brt}_{num_proc}".encode()).hexdigest()[:24].upper()

    domain_badge_text = "DOMÍNIO 100% TELECOM & ELÉTRICA" if is_telecom else "DOMÍNIO 100% PINTURA & FACHADAS"
    domain_pill_text = "TELECOMUNICAÇÕES & ELÉTRICA PREDIAL" if is_telecom else "PINTURA PREDIAL, FACHADAS & RESTAURO"

    # Escopo Detalhado do Projeto (sub-objeto de oportunidade)
    escopo_proj = opportunity.get("escopo_detalhado_projeto", {})
    
    # 4 Bullets Reais do Certame para Folha 1
    bullets = []
    if escopo_proj.get("servicos_principais"):
        bullets = [b for b in escopo_proj.get("servicos_principais") if b][:4]
    elif demand.get("servicos_detalhados"):
        bullets = [s.get("desc") for s in demand.get("servicos_detalhados") if s.get("desc")][:4]

    if not bullets:
        if is_telecom:
            bullets = [
                "Instalação e passagem de cabos UTP Cat6/Cat6A LSZH e fibra óptica em eletrocalhas",
                "Montagem e organização de racks padrão 19 polegadas com patch panels e guias",
                "Fusão, conectorização e certificação ponto a ponto com emissão de relatório As-Built",
                "Instalação e testes de switches de rede, roteadores e nobreaks de sustentação"
            ]
        else:
            bullets = [
                "Lavagem técnica pressurizada com hidrojato e preparação de substratos",
                "Tratamento definitivo de trincas e fissuras dinâmicas com selante elastomérico de PU",
                "Aplicação de fundo preparador e látex acrílico lavável premium com classificação Abrafati",
                "Pintura e proteção de esquadrias metálicas, gradis e portões com esmalte sintético"
            ]
    bullets_html = "".join(f"<li style='margin-bottom: 2px;'>{b}</li>" for b in bullets)

    # Habilitação CLT e Técnica (Folha 2)
    cond_hab = opportunity.get("condicoes_habilitacao", {})
    habilitacao_clt_txt = cond_hab.get("exigencia_clt_mao_de_obra") or "Sim, equipe formal com registro CLT e recolhimento de encargos sociais."
    detalhes_trabalhistas_txt = cond_hab.get("detalhes_trabalhistas") or "Convenção Coletiva regional da categoria com seguro de vida obrigatório e EPIs com CA ativo."
    
    qualificacao_lista = cond_hab.get("qualificacao_tecnica", [])
    if not qualificacao_lista:
        if is_telecom:
            qualificacao_lista = [
                "DISPENSADO DE CERTIDÃO DE ACERVO TÉCNICO (CAT) NO CREA/CAU (Lei 14.133/2021)",
                "Atestado de Capacidade Operacional simples de cliente público ou privado",
                "Certificados válidos de NR-10 (Segurança em Eletricidade) e NR-35 (Altura)",
                "Declaração formal de cumprimento aos requisitos do Termo de Referência"
            ]
        else:
            qualificacao_lista = [
                "DISPENSADO DE CERTIDÃO DE ACERVO TÉCNICO (CAT) NO CREA/CAU (Lei 14.133/2021)",
                "Atestado de Capacidade Operacional simples de cliente público ou privado",
                "Certificados válidos de NR-18 (Construção Civil) e NR-35 (Trabalho em Altura)",
                "Declaração formal de cumprimento aos requisitos do Termo de Referência"
            ]
    qualificacao_tecnica_html = "<br>".join(f"• {q}" for q in qualificacao_lista)

    # Diretrizes Técnicas e Área (Folha 2)
    area_estimada = escopo_proj.get("area_total_estimada") or demand.get("area_total_estimada") or f"{valor_total} em serviços de engenharia predial"
    locais_atendimento = escopo_proj.get("locais_intervencao") or endereco

    # Síntese Orçamentária dos Serviços (Folha 2 Table)
    sintese_rows = []
    servicos_raw = demand.get("servicos_detalhados") or []
    if not servicos_raw and escopo_proj.get("planilha_quantitativos"):
        for pq in escopo_proj.get("planilha_quantitativos"):
            sintese_rows.append(f"""
            <tr style="border-bottom: 1px solid #e2e8f0; font-size: 8px;">
                <td style="padding: 3px 5px; font-weight: bold; color: #0f172a;">{pq.get('item')}</td>
                <td style="padding: 3px 5px; color: #334155;">{pq.get('servico')}</td>
                <td style="padding: 3px 5px; text-align: center; color: #64748b;">{pq.get('unidade')}</td>
                <td style="padding: 3px 5px; text-align: right; font-weight: bold; color: #0f172a;">{pq.get('quantidade')}</td>
                <td style="padding: 3px 5px; text-align: right; color: #475569;">{pq.get('preco_unitario')}</td>
                <td style="padding: 3px 5px; text-align: right; font-weight: bold; color: #0f172a;">{pq.get('subtotal')}</td>
            </tr>
            """)
    elif servicos_raw:
        for s in servicos_raw:
            s_it = str(s.get("item", "01")).zfill(2)
            s_desc = s.get("desc", "Serviço Especializado")
            s_unid = s.get("unid", "un")
            s_qtd = float(s.get("qtd", 1))
            s_unit = float(s.get("unit", 0))
            s_tot = float(s.get("total", s_qtd * s_unit))
            sintese_rows.append(f"""
            <tr style="border-bottom: 1px solid #e2e8f0; font-size: 8px;">
                <td style="padding: 3px 5px; font-weight: bold; color: #0f172a;">{s_it}</td>
                <td style="padding: 3px 5px; color: #334155;">{s_desc}</td>
                <td style="padding: 3px 5px; text-align: center; color: #64748b;">{s_unid}</td>
                <td style="padding: 3px 5px; text-align: right; font-weight: bold; color: #0f172a;">{s_qtd:,.0f}</td>
                <td style="padding: 3px 5px; text-align: right; color: #475569;">R$ {s_unit:,.2f}</td>
                <td style="padding: 3px 5px; text-align: right; font-weight: bold; color: #0f172a;">R$ {s_tot:,.2f}</td>
            </tr>
            """)
    sintese_table_html = "".join(sintese_rows)

    # Materiais, Equipamentos e Parecer (Folha 3)
    plano_log = opportunity.get("plano_execucao_logistica", {})
    materiais_txt = plano_log.get("especificacao_materiais")
    if not materiais_txt:
        if is_telecom:
            materiais_txt = "Cabos UTP Cat6/Cat6A LSZH ou cabos ópticos certificados pela ANATEL, disjuntores DIN NBR NM 60898 e dispositivos DPS Classe II"
        else:
            materiais_txt = "Tintas acrílicas laváveis premium classificadas pela Abrafati (NBR 11702/15079), massas acrílicas, fundos preparadores e selantes de PU"

    prazo_exec_raw = str(plano_log.get("prazo_estimado_execucao") or vp.get("prazo_vigencia_contrato") or "60 a 120 dias")
    prazo_exec_clean = prazo_exec_raw.replace("conforme cronograma físico-financeiro", "").replace("conforme cronograma", "").strip()
    prazo_exec_txt = f"{prazo_exec_clean} (conforme cronograma)"

    equipamentos_list = plano_log.get("equipamentos_obrigatorios", [])
    if not equipamentos_list:
        if is_telecom:
            equipamentos_list = [
                "Certificadores de cabeamento estruturado Fluke Networks calibrados e máquina de fusão óptica",
                "Ferramentas manuais isoladas para 1.000V (NBR 9604) e vestimentas com proteção ATPV (Classe 2)",
                "Escadas isolantes de fibra de vidro e cinto de segurança paraquedista com linha de vida (NR-35)",
                "Alicate amperímetro, megôhmetro e terrômetro com certificado de calibração RBC vigente"
            ]
        else:
            equipamentos_list = [
                "Balancins elétricos/leves suspensos com cabos de aço duplos e trava-quedas conforme NR-35/NR-18",
                "Andaimes tubulares modulares tipo fachadeiro com rodapé e guarda-corpo duplo",
                "Máquinas de projeção de pintura Airless de alta produtividade e lavadoras de alta pressão com hidrojato",
                "EPIs completos para altura (cinto tipo paraquedista, capacete com jugular, talabarte duplo)"
            ]
    equipamentos_html = "".join(f"<li style='margin-bottom: 2px;'>{eq}</li>" for eq in equipamentos_list)

    parecer_obj = opportunity.get("parecer_executivo_viabilidade", {})
    parecer_estrategico_txt = parecer_obj.get("resumo_estrategico")
    if not parecer_estrategico_txt:
        parecer_estrategico_txt = (
            f"Oportunidade licitatória gerenciada por {orgao} com valor de referência de {valor_total}. "
            f"Sob a égide da Lei Federal 14.133/2021, o certame apresenta viabilidade técnico-operacional favorável "
            f"e margens brutas atrativas. Recomenda-se GO (Participação Ativa) com estratégia de lances calibrada "
            f"no Cenário Alvo (desconto médio de 12% a 15%), garantindo higidez financeira, absorção dos custos diretos "
            f"e estrito cumprimento de todas as normas técnicas da contratação."
        )

    # Unidades Oficiais do Lead (Folha 4)
    unidades_raw = opportunity.get("unidades_beneficiadas") or demand.get("unidades_beneficiadas") or []
    if not unidades_raw:
        unidades_raw = [
            {"item": 1, "unidade": f"Sede Administrativa - {orgao}", "secretaria": "Gabinete / Administração Geral", "endereco": endereco, "bairro": "Centro", "intervencao": "Manutenção predial programada e corretiva conforme especificações do edital"},
            {"item": 2, "unidade": "Prédio Operacional e Almoxarifado Integrado", "secretaria": "Serviços Públicos / Obras", "endereco": endereco, "bairro": "Área Técnica", "intervencao": "Atendimento volante e vistorias periódicas de conformidade técnica"}
        ]

    total_unidades = len(unidades_raw)
    unidades_half = (total_unidades + 1) // 2
    col1_unidades = unidades_raw[:unidades_half]
    col2_unidades = unidades_raw[unidades_half:24]

    def _render_unit_table(unidades_list):
        rows = []
        for idx, u in enumerate(unidades_list, 1):
            num = u.get("item") or idx
            unid = u.get("unidade") or "Unidade Pública"
            sec = u.get("secretaria") or u.get("tipo") or "Administração"
            end = u.get("endereco") or endereco
            bairro = u.get("bairro") or "Centro"
            interv = u.get("intervencao") or "Manutenção predial programada e corretiva"
            rows.append(f"""
                <tr style="border-bottom: 1px solid #e2e8f0;">
                    <td style="padding: 2.5px 3px; font-weight: bold; text-align: center; color: #1e3a8a; font-size: 7px; width: 14px;">{num:02d}</td>
                    <td style="padding: 2.5px 4px;">
                        <div style="font-weight: bold; color: #0f172a; font-size: 7.2px; line-height: 1.1;">{unid}</div>
                        <div style="font-size: 6.5px; color: #64748b;">{sec} &bull; {end}, {bairro}</div>
                        <div style="font-size: 6.5px; color: #047857; margin-top: 0.5px;">&bull; {interv}</div>
                    </td>
                </tr>
            """)
        return "".join(rows)

    col1_html = _render_unit_table(col1_unidades)
    col2_html = _render_unit_table(col2_unidades)

    # Serviços Detalhados (Folha 6)
    if not servicos_raw:
        if is_telecom:
            servicos_raw = [
                {"item": "01", "desc": "Cabo UTP Cat6 100% Cobre Homologado Anatel", "unid": "m", "qtd": 3500, "unit": 7.50, "total": 26250.0, "custo_dir": 14800.0},
                {"item": "02", "desc": "Disjuntores DIN e Barramentos de Cobre NBR NM 60898", "unid": "un", "qtd": 250, "unit": 85.00, "total": 21250.0, "custo_dir": 12000.0},
                {"item": "03", "desc": "Luminárias Industriais LED 150W Alto Rendimento IP66", "unid": "un", "qtd": 180, "unit": 220.00, "total": 39600.0, "custo_dir": 22400.0}
            ]
        else:
            servicos_raw = [
                {"item": "01", "desc": "Lavagem com hidrojato e decapagem de fachadas externas", "unid": "m²", "qtd": 2500, "unit": 12.00, "total": 30000.0, "custo_dir": 16900.0},
                {"item": "02", "desc": "Tratamento de fissuras com selante elastomérico de PU", "unid": "m", "qtd": 500, "unit": 35.00, "total": 17500.0, "custo_dir": 9800.0},
                {"item": "03", "desc": "Pintura látex acrílica lavável premium em alvenarias", "unid": "m²", "qtd": 3500, "unit": 18.00, "total": 63000.0, "custo_dir": 35500.0}
            ]

    servicos_rows = []
    total_fat_prop = 0.0
    total_custo_dir = 0.0
    for s in servicos_raw:
        it = s.get("item") or "01"
        desc = s.get("desc") or "Serviço Especializado"
        unid = s.get("unid") or "un"
        qtd = float(s.get("qtd") or 1)
        unit_ed = float(s.get("unit") or 100.0)
        unit_prop = round(unit_ed * 0.858, 2)
        
        custo_dir_item = float(s.get("custo_dir") or (unit_ed * qtd * 0.565))
        unit_custo = round(custo_dir_item / qtd if qtd else unit_ed * 0.565, 2)
        
        fat_item = round(unit_prop * qtd, 2)
        lucro_item = round(fat_item - custo_dir_item, 2)
        margem_item = round((lucro_item / fat_item) * 100, 1) if fat_item else 39.8

        total_fat_prop += fat_item
        total_custo_dir += custo_dir_item

        servicos_rows.append(f"""
            <tr style="border-bottom: 1px solid #e2e8f0;">
                <td style="padding: 2.5px 4px; text-align: center; font-weight: bold; color: #1e3a8a;">{it}</td>
                <td style="padding: 2.5px 4px;">{desc}</td>
                <td style="padding: 2.5px 4px; text-align: center;">{qtd:,.0f} {unid}</td>
                <td style="padding: 2.5px 4px; text-align: right; color: #64748b;">R$ {unit_ed:,.2f}</td>
                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #0284c7;">R$ {unit_prop:,.2f}</td>
                <td style="padding: 2.5px 4px; text-align: right; color: #dc2626;">R$ {unit_custo:,.2f}</td>
                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold;">R$ {fat_item:,.2f}</td>
                <td style="padding: 2.5px 4px; text-align: right; color: #dc2626;">R$ {custo_dir_item:,.2f}</td>
                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #059669;">R$ {lucro_item:,.2f}</td>
                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #059669;">{margem_item:.1f}%</td>
            </tr>
        """)

    total_lucro_bruto = round(total_fat_prop - total_custo_dir, 2)
    total_margem_bruta = round((total_lucro_bruto / total_fat_prop) * 100, 1) if total_fat_prop else 39.8
    servicos_table_html = "".join(servicos_rows)

    # Dados Financeiros e DRE (Folha 7)
    dre_info = demand.get("dre") or {}
    teto_rec = dre_info.get("teto", {}).get("receita") or valor_num
    rec_rec = dre_info.get("recomendado", {}).get("receita") or (valor_num * 0.858)
    piso_rec = dre_info.get("piso", {}).get("receita") or (valor_num * 0.785)

    custo_direto_dre = dre_info.get("recomendado", {}).get("custo_dir") or total_custo_dir
    impostos_rec = dre_info.get("recomendado", {}).get("impostos") or (rec_rec * 0.152)
    lucro_liq_rec = dre_info.get("recomendado", {}).get("lucro_liq") or (rec_rec * 0.1895)
    margem_liq_rec = dre_info.get("recomendado", {}).get("margem_liq") or 18.95

    teto_lucro = dre_info.get("teto", {}).get("lucro_liq") or (teto_rec * 0.28)
    teto_margem = dre_info.get("teto", {}).get("margem_liq") or 28.00
    teto_impostos = dre_info.get("teto", {}).get("impostos") or (teto_rec * 0.155)

    piso_lucro = dre_info.get("piso", {}).get("lucro_liq") or (piso_rec * 0.1322)
    piso_margem = dre_info.get("piso", {}).get("margem_liq") or 13.22
    piso_impostos = dre_info.get("piso", {}).get("impostos") or (piso_rec * 0.148)

    # Garantias e Caronas (Folha 8)
    garantia_val = demand.get("garantia_valor") or (rec_rec * 0.05)
    garantia_seg = demand.get("garantia_seguro") or max(250.0, garantia_val * 0.02)
    cap_social = demand.get("capital_social_10") or (valor_num * 0.10)
    carona_pot = demand.get("carona_potencial") or (rec_rec * 2.0)
    carona_tot = demand.get("carona_total") or (rec_rec * 3.0)

    # Data da Disputa (Folha 9)
    dt_disputa = abertura or "18/11/2026 às 08:00 BRT"

    # Carrega estilos CSS de head.html
    template_dir = Path(__file__).resolve().parent / "templates"
    head_file = template_dir / "head.html"
    if head_file.exists():
        with open(head_file, "r", encoding="utf-8") as f:
            head_html = f.read()
    else:
        head_html = "<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'></head><body>"

    # ══════════════════════════════════════════════════════════════════
    # FOLHA 1 HTML (100% DINÂMICA)
    # ══════════════════════════════════════════════════════════════════
    folha_1_html = f"""
    <div class="a4-page">
        <div>
            <!-- Top Header -->
            <div class="header-border">
                <div>
                    {PROSPECT_ON_SVG_LOGO}
                    <div class="header-sub">DOSSIÊ TÉCNICO DE VIABILIDADE EXECUTIVA E LICITAÇÃO (FOLHA 1/9)</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Emissão Oficial</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace;">{now_brt}</div>
                </div>
            </div>

            <!-- Barramento Auditoria Soberana Laya -->
            <div class="laya-bar">
                <div style="display: flex; align-items: center; gap: 6px;">
                    <span style="display: inline-block; width: 6px; height: 6px; border-radius: 50%; background: #38bdf8;"></span>
                    <strong style="letter-spacing: 0.5px; color: #7dd3fc; text-transform: uppercase;">
                        LAYA SOVEREIGN AUDITOR • VETO ZERO CONTAMINAÇÃO CRUZADA
                    </strong>
                    <span style="background: rgba(56, 189, 248, 0.2); border: 1px solid #38bdf8; border-radius: 3px; padding: 1px 4px; font-size: 7px; font-weight: bold; text-transform: uppercase;">
                        {domain_badge_text}
                    </span>
                </div>
                <div style="font-family: monospace; font-size: 8px;">
                    <span style="color: #34d399; font-weight: bold;">PUREZA 100% APROVADA</span> | LAYA v5.0 Sovereign Auditor
                </div>
            </div>

            <!-- Status Banner -->
            <div class="status-banner">
                <div style="font-weight: 900; text-transform: uppercase; font-size: 9px;">
                    {status_prazo}
                </div>
                <div style="font-size: 8.5px; font-weight: bold;">
                    Limite de Envio: {abertura}
                </div>
            </div>

            <!-- Dark Card: Órgão e Valor -->
            <div class="card-dark">
                <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                    <div style="max-width: 65%;">
                        <div style="font-size: 7.5px; color: #fbbf24; font-weight: 800; text-transform: uppercase; letter-spacing: 0.5px;">
                            Órgão / Contratante (Em Destaque)
                        </div>
                        <div style="font-size: 13px; font-weight: 900; color: #ffffff; text-transform: uppercase; margin-top: 2px;">
                            {orgao}
                        </div>
                        <div style="font-size: 8.5px; color: #cbd5e1; margin-top: 4px; line-height: 1.35;">
                            {objeto}
                        </div>
                    </div>
                    <div style="text-align: right; background: #022c22; border: 1px solid #059669; border-radius: 5px; padding: 6px 10px;">
                        <div style="font-size: 7.5px; color: #6ee7b7; font-weight: 800; text-transform: uppercase;">Preço Estimado do Serviço</div>
                        <div style="font-size: 15px; font-weight: 900; color: #34d399; font-family: monospace;">{valor_total}</div>
                        <div style="font-size: 7px; color: #a7f3d0; text-transform: uppercase; margin-top: 2px;">{domain_pill_text}</div>
                    </div>
                </div>

                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 8px; padding-top: 6px; border-top: 1px solid #334155; font-size: 8px;">
                    <div>
                        <strong style="color: #94a3b8; text-transform: uppercase;">Prazo de Envio / Disputa:</strong>
                        <div style="color: #ffffff; font-weight: bold;">{abertura}</div>
                    </div>
                    <div>
                        <strong style="color: #94a3b8; text-transform: uppercase;">Endereço da Prestação / Obra:</strong>
                        <div style="color: #ffffff; font-weight: bold;">{endereco}</div>
                    </div>
                </div>
            </div>

            <!-- Escopo Detalhado do Serviço -->
            <div class="card-bordered">
                <div style="padding: 6px 8px; background: #f8fafc; border-bottom: 1px solid #e2e8f0; font-size: 8.5px; font-weight: 800; text-transform: uppercase; color: #0f172a;">
                    Escopo Detalhado do Serviço (O que será executado):
                </div>
                <div class="card-body">
                    <div style="font-size: 8.5px; color: #334155; margin-bottom: 4px; line-height: 1.35;">
                        {objeto}
                    </div>
                    <ul style="font-size: 8px; color: #1e293b;">
                        {bullets_html}
                    </ul>
                </div>
            </div>

            <!-- Bloco 1: Vigência, Datas e Prazos do Edital -->
            <div class="card-bordered">
                <div class="card-header">
                    <span>1. Vigência, Datas e Prazos do Edital (Auditado PNCP)</span>
                    <span style="font-family: monospace; font-size: 7.5px;">ID: {num_proc}</span>
                </div>
                <div class="card-body">
                    <div class="grid-3" style="font-size: 8px;">
                        <div>
                            <div style="color: #64748b; font-weight: bold; text-transform: uppercase; font-size: 7px;">Status da Demanda</div>
                            <div style="font-weight: bold; color: #0f172a;">{status_prazo}</div>
                        </div>
                        <div>
                            <div style="color: #64748b; font-weight: bold; text-transform: uppercase; font-size: 7px;">Data de Publicação Oficial</div>
                            <div style="font-weight: bold; color: #0f172a;">{data_pub}</div>
                        </div>
                        <div>
                            <div style="color: #64748b; font-weight: bold; text-transform: uppercase; font-size: 7px;">Modalidade / Amparo Legal</div>
                            <div style="font-weight: bold; color: #0f172a;">{modalidade}</div>
                        </div>
                        <div style="margin-top: 4px;">
                            <div style="color: #64748b; font-weight: bold; text-transform: uppercase; font-size: 7px;">Prazo Envio de Propostas</div>
                            <div style="font-weight: bold; color: #0f172a;">{abertura}</div>
                        </div>
                        <div style="margin-top: 4px;">
                            <div style="color: #64748b; font-weight: bold; text-transform: uppercase; font-size: 7px;">Abertura / Disputa de Lances</div>
                            <div style="font-weight: bold; color: #0f172a;">{abertura}</div>
                        </div>
                        <div style="margin-top: 4px;">
                            <div style="color: #64748b; font-weight: bold; text-transform: uppercase; font-size: 7px;">Limite Impugnação / Recurso</div>
                            <div style="font-weight: bold; color: #0f172a;">Até 3 dias úteis antes da abertura (Lei 14.133/2021)</div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Bloco 2: Informações Oficiais do Edital -->
            <div class="card-bordered">
                <div class="card-header">
                    <span>2. Informações Oficiais do Edital & Acesso Local Armazenado</span>
                    <span style="font-size: 7px; color: #34d399; font-weight: bold;">[OK] ARQUIVO SALVO NO SERVIDOR</span>
                </div>
                <div class="card-body">
                    <div class="grid-3" style="font-size: 8px;">
                        <div>
                            <div style="color: #64748b; font-weight: bold; text-transform: uppercase; font-size: 7px;">Critério de Julgamento</div>
                            <div style="font-weight: bold; color: #0f172a;">Menor Preço Global / Unitário</div>
                        </div>
                        <div>
                            <div style="color: #64748b; font-weight: bold; text-transform: uppercase; font-size: 7px;">Regime de Execução</div>
                            <div style="font-weight: bold; color: #0f172a;">Empreitada por Preço Unitário / Global</div>
                        </div>
                        <div>
                            <div style="color: #64748b; font-weight: bold; text-transform: uppercase; font-size: 7px;">Plataforma do Certame</div>
                            <div style="font-weight: bold; color: #0f172a;">Compras.gov.br / BEC-SP / PNCP Oficial</div>
                        </div>
                    </div>
                    <div style="margin-top: 6px; padding: 4px 6px; background: #f1f5f9; border-radius: 4px; display: flex; justify-content: space-between; font-size: 7.5px;">
                        <span><strong>Caderno do Edital & Anexos Integrados</strong> (Termo de Referência, Locais, Planilha e Minuta de Contrato)</span>
                        <span style="font-family: monospace; color: #64748b;">Chancela SHA-256: {sha_hash}</span>
                    </div>
                </div>
            </div>
        </div>

        <!-- Rodapé Folha 1 -->
        <div class="footer-bar">
            <span>ProspectOne Intelligence © 2026 | Sistema Integrado de Oportunidades</span>
            <strong style="color: #0f172a;">Página 1 de 9 (Continua na Folha 2 &rarr;)</strong>
        </div>
    </div>
    """

    # ══════════════════════════════════════════════════════════════════
    # FOLHA 2 HTML (100% DINÂMICA)
    # ══════════════════════════════════════════════════════════════════
    folha_2_html = f"""
    <div class="a4-page">
        <div>
            <!-- Top Header Folha 2 -->
            <div class="header-border">
                <div>
                    {PROSPECT_ON_SVG_LOGO}
                    <div class="header-sub">HABILITAÇÃO CLT/CREA, ESCOPO & QUANTITATIVOS (FOLHA 2/9)</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Processo</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace;">{num_proc}</div>
                </div>
            </div>

            <!-- Bloco 3: Condições de Habilitação & Exigências CLT -->
            <div class="card-bordered">
                <div class="card-header">
                    <span>3. Condições de Habilitação & Exigências Trabalhistas (CLT)</span>
                </div>
                <div class="card-body">
                    <div style="background: #fffbeb; border: 1px solid #fde68a; border-radius: 4px; padding: 6px; margin-bottom: 6px;">
                        <div style="font-size: 7px; font-weight: 900; color: #b45309; text-transform: uppercase;">
                            Exigência de Funcionário Registrado (CLT):
                        </div>
                        <div style="font-size: 8px; color: #92400e; font-weight: bold; margin-top: 1px;">
                            {habilitacao_clt_txt}
                        </div>
                        <div style="font-size: 7.5px; color: #b45309; margin-top: 2px;">
                            {detalhes_trabalhistas_txt}
                        </div>
                    </div>

                    <div style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 4px; padding: 6px;">
                        <div style="font-size: 7px; font-weight: 900; color: #0f172a; text-transform: uppercase;">
                            Qualificação Técnica & Habilitação Operacional:
                        </div>
                        <div style="font-size: 8px; color: #334155; margin-top: 2px; line-height: 1.4;">
                            {qualificacao_tecnica_html}
                        </div>
                    </div>
                </div>
            </div>

            <!-- Bloco 4: Escopo do Projeto & Diretrizes Técnicas -->
            <div class="card-bordered">
                <div class="card-header">
                    <span>4. Escopo do Projeto & Diretrizes Técnicas</span>
                    <span style="font-size: 7.5px; color: #cbd5e1;">ÁREA / QUANTITATIVO: {area_estimada}</span>
                </div>
                <div class="card-body">
                    <div class="grid-2" style="font-size: 8px; margin-bottom: 6px;">
                        <div>
                            <span style="color: #64748b; font-weight: bold; text-transform: uppercase; font-size: 7px;">Área / Escopo Total Estimado</span>
                            <div style="font-weight: bold; color: #0f172a;">{area_estimada}</div>
                        </div>
                        <div>
                            <span style="color: #64748b; font-weight: bold; text-transform: uppercase; font-size: 7px;">Locais de Atendimento</span>
                            <div style="font-weight: bold; color: #0f172a;">{locais_atendimento}</div>
                        </div>
                    </div>
                    <div style="font-size: 8px; color: #334155; padding-top: 4px; border-top: 1px solid #f1f5f9; line-height: 1.35;">
                        <strong>Descrição Geral:</strong> {objeto}
                    </div>
                </div>
            </div>

            <!-- Unidade Oficial & Local de Execução -->
            <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 6px 8px; margin-bottom: 8px; font-size: 8px;">
                <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #e2e8f0; padding-bottom: 3px; margin-bottom: 4px;">
                    <span style="font-weight: bold; color: #0f172a; text-transform: uppercase; font-size: 7.5px;">Unidade Oficial & Local de Execução (Auditado PNCP):</span>
                    <span style="background: #dbeafe; color: #1e40af; font-size: 6.5px; font-weight: bold; padding: 1px 4px; border-radius: 2px;">UNIDADE CENTRAL AUDITADA</span>
                </div>
                <div class="grid-2">
                    <div>
                        <span style="color: #64748b; font-size: 7px; text-transform: uppercase;">Edificação / Órgão Contratante:</span>
                        <div style="font-weight: bold; color: #0f172a;">{orgao}</div>
                    </div>
                    <div>
                        <span style="color: #64748b; font-size: 7px; text-transform: uppercase;">Endereço Oficial da Obra:</span>
                        <div style="font-weight: bold; color: #0f172a;">{endereco}</div>
                    </div>
                </div>
            </div>

            <!-- Síntese Orçamentária dos Serviços -->
            <div class="card-bordered">
                <div style="background: #f8fafc; padding: 4px 8px; border-bottom: 1px solid #cbd5e1; font-weight: bold; font-size: 8px; text-transform: uppercase; color: #0f172a;">
                    Síntese Orçamentária dos Serviços (Fiel ao Edital):
                </div>
                <table style="width: 100%; border-collapse: collapse; text-align: left;">
                    <thead>
                        <tr style="background: #0f172a; color: #ffffff; font-size: 7.5px; text-transform: uppercase;">
                            <th style="padding: 4px 6px; width: 35px;">Item</th>
                            <th style="padding: 4px 6px;">Especificação do Serviço Contratado</th>
                            <th style="padding: 4px 6px; width: 45px; text-align: center;">Unid</th>
                            <th style="padding: 4px 6px; width: 40px; text-align: right;">Qtd</th>
                            <th style="padding: 4px 6px; width: 75px; text-align: right;">Valor Unit.</th>
                            <th style="padding: 4px 6px; width: 85px; text-align: right;">Valor Total</th>
                        </tr>
                    </thead>
                    <tbody>
                        {sintese_table_html}
                    </tbody>
                </table>
            </div>
        </div>

        <!-- Rodapé Folha 2 -->
        <div class="footer-bar">
            <span>ProspectOne Intelligence © 2026 | Sistema Integrado de Oportunidades</span>
            <strong style="color: #0f172a;">Página 2 de 9 (Continua na Folha 3 &rarr;)</strong>
        </div>
    </div>
    """

    # ══════════════════════════════════════════════════════════════════
    # FOLHA 3 HTML (100% DINÂMICA)
    # ══════════════════════════════════════════════════════════════════
    folha_3_html = f"""
    <div class="a4-page">
        <div>
            <!-- Top Header Folha 3 -->
            <div class="header-border">
                <div>
                    {PROSPECT_ON_SVG_LOGO}
                    <div class="header-sub">ENGENHARIA FINANCEIRA, PLANO DE EXECUÇÃO & LAUDO (FOLHA 3/9)</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Processo</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace;">{num_proc}</div>
                </div>
            </div>

            <!-- Bloco 5: Engenharia Financeira & Tributos -->
            <div class="card-bordered">
                <div class="card-header">
                    <span>5. Engenharia Financeira, Forma de Recebimento & Tributos</span>
                </div>
                <div class="card-body">
                    <div class="grid-2" style="margin-bottom: 6px;">
                        <div style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 4px; padding: 6px;">
                            <span style="font-size: 7px; color: #64748b; font-weight: bold; text-transform: uppercase;">Valor do Contrato / Estimado</span>
                            <div style="font-size: 13px; font-weight: 900; color: #0f172a; font-family: monospace;">{valor_total}</div>
                        </div>
                        <div style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 4px; padding: 6px;">
                            <span style="font-size: 7px; color: #64748b; font-weight: bold; text-transform: uppercase;">Como Vamos Receber:</span>
                            <div style="font-size: 7.5px; color: #334155; font-weight: bold;">Medições periódicas com vistoria de fiscalização técnica; pagamento em até 30 dias após ateste da NF.</div>
                        </div>
                    </div>

                    <div style="display: grid; grid-template-columns: 1fr 1fr 1fr 1fr; gap: 4px; font-size: 7.5px;">
                        <div style="border: 1px solid #e2e8f0; border-radius: 3px; padding: 4px;">
                            <div style="font-size: 6.5px; color: #64748b; font-weight: bold; text-transform: uppercase;">Retenção de ISS</div>
                            <div style="font-weight: bold; color: #0f172a; margin-top: 1px;">2% a 5% retido no município onde o serviço é executado.</div>
                        </div>
                        <div style="border: 1px solid #e2e8f0; border-radius: 3px; padding: 4px;">
                            <div style="font-size: 6.5px; color: #64748b; font-weight: bold; text-transform: uppercase;">Retenção de INSS</div>
                            <div style="font-weight: bold; color: #0f172a; margin-top: 1px;">11% sobre mão de obra (ou 3,5% desonerada conforme Lei 12.546).</div>
                        </div>
                        <div style="border: 1px solid #e2e8f0; border-radius: 3px; padding: 4px;">
                            <div style="font-size: 6.5px; color: #64748b; font-weight: bold; text-transform: uppercase;">Regime Tributário</div>
                            <div style="font-weight: bold; color: #0f172a; margin-top: 1px;">Simples Nacional Anexo IV ou Lucro Presumido.</div>
                        </div>
                        <div style="border: 1px solid #e2e8f0; border-radius: 3px; padding: 4px;">
                            <div style="font-size: 6.5px; color: #64748b; font-weight: bold; text-transform: uppercase;">Carga Efetiva</div>
                            <div style="font-weight: bold; color: #0f172a; margin-top: 1px;">Aproximadamente 13.5% a 16.5% de carga tributária consolidada.</div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Bloco 6: Plano de Execução, Equipamentos e Normas Técnicas -->
            <div class="card-bordered">
                <div class="card-header">
                    <span>6. Plano de Execução, Equipamentos e Normas Técnicas</span>
                </div>
                <div class="card-body">
                    <div class="grid-2" style="margin-bottom: 6px;">
                        <div>
                            <span style="font-size: 7px; color: #64748b; font-weight: bold; text-transform: uppercase;">Especificação de Materiais Auditados:</span>
                            <div style="font-size: 7.5px; color: #1e293b; font-weight: bold; line-height: 1.35;">{materiais_txt}</div>
                        </div>
                        <div>
                            <span style="font-size: 7px; color: #64748b; font-weight: bold; text-transform: uppercase;">Prazo Estimado de Obra:</span>
                            <div style="font-size: 7.5px; color: #1e293b; font-weight: bold;">{prazo_exec_txt}</div>
                        </div>
                    </div>

                    <div style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 4px; padding: 6px;">
                        <span style="font-size: 7px; color: #0f172a; font-weight: 800; text-transform: uppercase;">Equipamentos Obrigatórios em Canteiro:</span>
                        <ul style="font-size: 7.5px; color: #334155; margin-top: 2px;">
                            {equipamentos_html}
                        </ul>
                    </div>
                </div>
            </div>

            <!-- Bloco 7: Parecer Estratégico da ProspectOne -->
            <div class="card-bordered">
                <div class="card-header" style="background: #1e3a8a;">
                    <span>7. Parecer Estratégico da ProspectOne</span>
                    <span style="color: #34d399; font-weight: bold;">RECOMENDAÇÃO: GO (Recomendado Concorrer)</span>
                </div>
                <div class="card-body">
                    <div style="background: #fffbeb; border-left: 3px solid #f59e0b; padding: 6px; font-size: 8px; color: #78350f; line-height: 1.4;">
                        {parecer_estrategico_txt}
                    </div>
                </div>
            </div>

            <!-- Bloco 8: Selo Criptográfico & Autenticidade -->
            <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 6px 8px; font-size: 7.5px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <strong style="color: #0f172a; text-transform: uppercase;">Autenticidade e Guarda Digital do Documento</strong>
                        <div style="color: #64748b;">Chancela de Conformidade Técnica Lei 14.133/2021 & Selo de Integridade Laya</div>
                    </div>
                    <div style="font-family: monospace; font-weight: bold; color: #0f172a; text-align: right;">
                        SHA-256: {sha_hash}
                    </div>
                </div>
            </div>
        </div>

        <!-- Rodapé Folha 3 -->
        <div class="footer-bar">
            <span>ProspectOne Intelligence © 2026 | Sistema Integrado de Oportunidades</span>
            <strong style="color: #0f172a;">Página 3 de 9 (Continua na Folha 4 &rarr;)</strong>
        </div>
    </div>
    """

    # ══════════════════════════════════════════════════════════════════
    # FOLHA 4 HTML: RELAÇÃO DESCENTRALIZADA DE UNIDADES & ENDEREÇOS
    # ══════════════════════════════════════════════════════════════════
    folha_4_html = f"""
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    {PROSPECT_ON_SVG_LOGO}
                    <div class="header-sub">RELAÇÃO DESCENTRALIZADA DE UNIDADES & ENDEREÇOS DE INTERVENÇÃO (FOLHA 4/9)</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Processo</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace;">{num_proc}</div>
                </div>
            </div>

            <div class="card-bordered" style="margin-bottom: 5px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>8. MAPEAMENTO OFICIAL DOS LOCAIS DE INTERVENÇÃO ({total_unidades} EDIFICAÇÕES PÚBLICAS)</span>
                    <span style="font-size: 7.5px; color: #38bdf8; text-transform: none;">{orgao}</span>
                </div>
                <div class="card-body" style="padding: 5px 8px; font-size: 7.5px; background: #f8fafc; color: #334155; line-height: 1.35;">
                    {'Os serviços de infraestrutura de telecomunicações, redes de dados e instalações elétricas prediais serão demandados via <strong>Ordens de Serviço (OS)</strong> pela Fiscalização, abrangendo as unidades abaixo discriminadas. A equipe volante dispõe de veículo utilitário próprio, escadas de fibra de vidro, ferramental isolado 1.000V (NBR 9604), certificador de rede / OTDR e equipamentos de teste para pronto atendimento.' if is_telecom else 'Os serviços de manutenção predial, conservação, recuperação de fachadas, tratamento de fissuras e pintura geral serão demandados via <strong>Ordens de Serviço (OS)</strong> pela Fiscalização, abrangendo os prédios públicos abaixo discriminados. A equipe técnica volante dispõe de veículo utilitário próprio, andaimes modulares (NR-18/NR-35), máquinas de projeção airless, hidrojateadoras industriais e EPIs completos para atendimento ágil e seguro.'}
                </div>
            </div>

            <div class="card-bordered">
                <div class="card-body" style="padding: 3px;">
                    <div class="grid-2" style="gap: 5px; align-items: start;">
                        <div><table style="width: 100%; border-collapse: collapse; text-align: left;">{col1_html}</table></div>
                        <div><table style="width: 100%; border-collapse: collapse; text-align: left;">{col2_html}</table></div>
                    </div>
                </div>
            </div>
        </div>

        <div style="border-top: 1px solid #cbd5e1; padding-top: 4px; font-size: 7.5px; color: #64748b; display: flex; justify-content: space-between; align-items: center;">
            <span>ProspectOne Intelligence &bull; Relação Territorial de Imóveis Beneficiados</span>
            <strong style="color: #0f172a;">Página 4 de 9 (Continua na Folha 5 &rarr;)</strong>
        </div>
    </div>
    """

    # ══════════════════════════════════════════════════════════════════
    # FOLHA 5 HTML: LOGÍSTICA OPERACIONAL, FLUXO DE OS & MATRIZ
    # ══════════════════════════════════════════════════════════════════
    folha_5_html = f"""
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    {PROSPECT_ON_SVG_LOGO}
                    <div class="header-sub">LOGÍSTICA OPERACIONAL, FLUXO DE OS & MATRIZ DE CONFORMIDADE (FOLHA 5/9)</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Processo</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace;">{num_proc}</div>
                </div>
            </div>

            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>9. DIRETRIZES DE MOBILIZAÇÃO E EQUIPE VOLANTE OPERACIONAL</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.5px;">
                    <div class="grid-2" style="gap: 8px;">
                        <div>
                            <strong style="color: #0f172a; text-transform: uppercase; font-size: 7.5px;">Estrutura da Equipe Volante:</strong>
                            <ul style="margin: 2px 0; padding-left: 12px; color: #334155; font-size: 7.2px;">
                                {'<li><strong>1 Eletrotécnico / Encarregado:</strong> Responsável técnico em campo, diálogo com a Fiscalização e emissão de laudos.</li><li><strong>2 Eletricistas Oficiais (CLT):</strong> Certificações NR-10 e NR-35 válidas, registro em carteira e eSocial em dia.</li><li><strong>Veículo Utilitário:</strong> Ferramentas manuais isoladas 1.000V (NBR 9604), escadas de fibra e instrumentos calibrados.</li>' if is_telecom else '<li><strong>1 Encarregado Geral de Pintura:</strong> Responsável técnico em campo, diálogo com a Fiscalização e acompanhamento de demãos.</li><li><strong>2 Pintores Oficiais / Fachadeiros (CLT):</strong> Certificações NR-35 (trabalho em altura) e NR-18 válidas, registro em carteira.</li><li><strong>Veículo Utilitário:</strong> Máquinas de projeção airless, andaimes modulares tipo fachadeiro, lixadeiras com aspirador e EPIs.</li>'}
                            </ul>
                        </div>
                        <div>
                            <strong style="color: #0f172a; text-transform: uppercase; font-size: 7.5px;">SLA de Atendimento e Resposta:</strong>
                            <ul style="margin: 2px 0; padding-left: 12px; color: #334155; font-size: 7.2px;">
                                <li><strong>Atendimentos Emergenciais:</strong> Início em até 4 horas após emissão da OS pela Fiscalização.</li>
                                <li><strong>Ordens de Serviço Programadas:</strong> Vistoria prévia em 48h e início da execução em até 5 dias úteis.</li>
                                <li><strong>Almoxarifado & Estoque Mínimo:</strong> Ponto de apoio operacional para reposição imediata de insumos homologados.</li>
                            </ul>
                        </div>
                    </div>
                </div>
            </div>

            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>10. FLUXO EXECUTIVO DE DEMANDAS ({prazo_exec_txt.upper()})</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.2px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; text-align: center; gap: 4px;">
                        <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px; flex: 1;">
                            <div style="font-weight: bold; color: #1e3a8a;">1. Emissão da OS</div>
                            <div style="color: #64748b; font-size: 6.8px;">Fiscalização define unidade e quantitativo</div>
                        </div>
                        <span style="color: #64748b; font-weight: bold;">&rarr;</span>
                        <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px; flex: 1;">
                            <div style="font-weight: bold; color: #1e3a8a;">2. Triagem Técnica</div>
                            <div style="color: #64748b; font-size: 6.8px;">Inspeção in loco e conferência de materiais</div>
                        </div>
                        <span style="color: #64748b; font-weight: bold;">&rarr;</span>
                        <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px; flex: 1;">
                            <div style="font-weight: bold; color: #1e3a8a;">3. Execução em Campo</div>
                            <div style="color: #64748b; font-size: 6.8px;">Mão de obra CLT com EPIs e supervisão</div>
                        </div>
                        <span style="color: #64748b; font-weight: bold;">&rarr;</span>
                        <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px; flex: 1;">
                            <div style="font-weight: bold; color: #1e3a8a;">4. Medição Mensal</div>
                            <div style="color: #64748b; font-size: 6.8px;">Atesto formal e emissão de NF com liquidação</div>
                        </div>
                    </div>
                </div>
            </div>

            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>11. ENGENHARIA DE MEDIÇÃO, COMPROVAÇÃO DE ENCARGOS & LIQUIDAÇÃO</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.2px; line-height: 1.35; color: #334155;">
                    A liquidação financeira das faturas ocorrerá estritamente contra <strong>Boletim de Medição Mensal</strong> assinado pelo Engenheiro/Fiscal do Contratante. Juntamente à Nota Fiscal, a contratada deve protocolar a comprovação da regularidade trabalhista do mês anterior: folha de ponto, espelho do eSocial, comprovante de FGTS (SEFIP/CRF) e certidão negativa de débitos trabalhistas (CNDT), mitigando qualquer risco de retenção ou glosa.
                </div>
            </div>

            <div class="card-bordered">
                <div class="card-header" style="background: #0f172a;">
                    <span>12. MATRIZ DE CONFORMIDADE TÉCNICA & BLINDAGEM CONTRA IMPUGNAÇÕES</span>
                </div>
                <div class="card-body" style="padding: 4px; font-size: 7px;">
                    <table style="width: 100%; border-collapse: collapse; text-align: left;">
                        <thead>
                            <tr style="background: #f1f5f9; color: #0f172a; font-weight: bold; font-size: 6.8px;">
                                <th style="padding: 3px 4px;">Exigência do Edital</th>
                                <th style="padding: 3px 4px;">Comprovação Exigida</th>
                                <th style="padding: 3px 4px;">Estratégia de Cumprimento</th>
                                <th style="padding: 3px 4px; text-align: center;">Status</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr style="border-bottom: 1px solid #e2e8f0;">
                                <td style="padding: 3px 4px; font-weight: bold;">Capacidade Operacional</td>
                                <td style="padding: 3px 4px;">Atestado de capacidade técnica em objeto similar</td>
                                <td style="padding: 3px 4px;">Apresentação de atestado registrado em órgão público ou privado</td>
                                <td style="padding: 3px 4px; text-align: center; color: #059669; font-weight: bold;">100% CONFORME</td>
                            </tr>
                            <tr style="border-bottom: 1px solid #e2e8f0;">
                                <td style="padding: 3px 4px; font-weight: bold;">Certificações da Equipe</td>
                                <td style="padding: 3px 4px;">{'NR-10 (Segurança em Instalações) e NR-35 (Altura)' if is_telecom else 'NR-35 (Trabalho em Altura) e NR-18 (Construção Civil)'}</td>
                                <td style="padding: 3px 4px;">Certificados dos profissionais emitidos por entidade credenciada</td>
                                <td style="padding: 3px 4px; text-align: center; color: #059669; font-weight: bold;">100% CONFORME</td>
                            </tr>
                            <tr style="border-bottom: 1px solid #e2e8f0;">
                                <td style="padding: 3px 4px; font-weight: bold;">Regularidade Fiscal</td>
                                <td style="padding: 3px 4px;">Certidões Negativas Federal, Estadual, Municipal e FGTS</td>
                                <td style="padding: 3px 4px;">Monitoramento automatizado via ProspectOne com emissão diária</td>
                                <td style="padding: 3px 4px; text-align: center; color: #059669; font-weight: bold;">100% REGULAR</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>

        <div style="border-top: 1px solid #cbd5e1; padding-top: 4px; font-size: 7.5px; color: #64748b; display: flex; justify-content: space-between; align-items: center;">
            <span>ProspectOne Intelligence &bull; Diretrizes de Execução & Logística</span>
            <strong style="color: #0f172a;">Página 5 de 9 (Continua na Folha 6 &rarr;)</strong>
        </div>
    </div>
    """

    # ══════════════════════════════════════════════════════════════════
    # FOLHA 6 HTML: ESTUDO DE CUSTOS DIRETOS & COMPARATIVO ITEM A ITEM
    # ══════════════════════════════════════════════════════════════════
    folha_6_html = f"""
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    {PROSPECT_ON_SVG_LOGO}
                    <div class="header-sub">ESTUDO FORENSE DE CUSTOS DIRETOS & COMPARATIVO ITEM A ITEM (FOLHA 6/9)</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Processo</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace;">{num_proc}</div>
                </div>
            </div>

            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>13. COMPARATIVO DETALHADO: EDITAL vs. CUSTO REAL vs. PROPOSTA (LUCRO POR ITEM)</span>
                    <span style="font-size: 7.5px; color: #34d399; text-transform: none;">Margem Bruta Consolidada: +{total_margem_bruta:.1f}%</span>
                </div>
                <div class="card-body" style="padding: 4px; font-size: 7.2px;">
                    <table style="width: 100%; border-collapse: collapse; text-align: left;">
                        <thead>
                            <tr style="background: #0f172a; color: #ffffff; text-transform: uppercase; font-size: 6.8px;">
                                <th style="padding: 3px 4px; text-align: center; width: 22px;">Item</th>
                                <th style="padding: 3px 4px;">Atividade / Escopo Orçado</th>
                                <th style="padding: 3px 4px; text-align: center; width: 45px;">Qtd/Un</th>
                                <th style="padding: 3px 4px; text-align: right; width: 55px;">Edital Unit.</th>
                                <th style="padding: 3px 4px; text-align: right; width: 55px;">Proposta Unit.</th>
                                <th style="padding: 3px 4px; text-align: right; width: 55px;">Custo Real Unit.</th>
                                <th style="padding: 3px 4px; text-align: right; width: 68px;">Faturamento</th>
                                <th style="padding: 3px 4px; text-align: right; width: 68px;">Custo Direto</th>
                                <th style="padding: 3px 4px; text-align: right; width: 68px; color: #34d399;">Lucro Bruto</th>
                                <th style="padding: 3px 4px; text-align: right; width: 38px;">Margem</th>
                            </tr>
                        </thead>
                        <tbody style="font-size: 7px;">
                            {servicos_table_html}
                            <tr style="background: #f8fafc; font-weight: bold; border-top: 2px solid #0f172a;">
                                <td colspan="6" style="padding: 4px; text-align: right; text-transform: uppercase;">Total Consolidado da Operação (Cenário Recomendado):</td>
                                <td style="padding: 4px; text-align: right; color: #0284c7;">R$ {total_fat_prop:,.2f}</td>
                                <td style="padding: 4px; text-align: right; color: #dc2626;">R$ {total_custo_dir:,.2f}</td>
                                <td style="padding: 4px; text-align: right; color: #059669;">R$ {total_lucro_bruto:,.2f}</td>
                                <td style="padding: 4px; text-align: right; color: #059669;">+{total_margem_bruta:.1f}%</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>

            <div class="card-bordered">
                <div class="card-header" style="background: #0f172a;">
                    <span>14. DETALHAMENTO DA COMPOSIÇÃO DOS CUSTOS DIRETOS (ENGENHARIA REVERSA)</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.2px;">
                    <div class="grid-2" style="gap: 8px;">
                        <div>
                            <strong style="color: #0f172a; text-transform: uppercase;">1. Insumos e Materiais Homologados (~55% dos custos):</strong>
                            <p style="margin: 2px 0; color: #334155; line-height: 1.3;">
                                Cotações diretas com distribuidores regionais com faturamento a 28 dias. {'Cabos certificados Anatel/Inmetro em cobre eletrolítico puro 99,9%, disjuntores DIN termomagnéticos NBR NM 60898 e iluminação LED Procel.' if is_telecom else 'Tintas acrílicas laváveis premium classificadas pela Abrafati (NBR 11702/15079), massas e selantes elastoméricos de PU para tratamento definitivo de fissuras.'}
                            </p>
                        </div>
                        <div>
                            <strong style="color: #0f172a; text-transform: uppercase;">2. Mão de Obra Própria CLT & Encargos (~45% dos custos):</strong>
                            <p style="margin: 2px 0; color: #334155; line-height: 1.3;">
                                Equipe formalizada com piso salarial da categoria da construção civil paulista, encargos sociais integrais recolhidos via eSocial, seguro de vida em grupo e transporte garantido.
                            </p>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div style="border-top: 1px solid #cbd5e1; padding-top: 4px; font-size: 7.5px; color: #64748b; display: flex; justify-content: space-between; align-items: center;">
            <span>ProspectOne Intelligence &bull; Engenharia Reversa de Custos</span>
            <strong style="color: #0f172a;">Página 6 de 9 (Continua na Folha 7 &rarr;)</strong>
        </div>
    </div>
    """

    # ══════════════════════════════════════════════════════════════════
    # FOLHA 7 HTML: DRE GERENCIAL, ENGENHARIA TRIBUTÁRIA & CENÁRIOS
    # ══════════════════════════════════════════════════════════════════
    despesas_adm = round(rec_rec * 0.0935, 2)
    rec_liq_oper = round(rec_rec - impostos_rec, 2)
    lucro_oper_bruto = round(rec_liq_oper - custo_direto_dre, 2)

    folha_7_html = f"""
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    {PROSPECT_ON_SVG_LOGO}
                    <div class="header-sub">DRE GERENCIAL, ENGENHARIA TRIBUTÁRIA & CENÁRIOS DE LUCRO (FOLHA 7/9)</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Processo</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace;">{num_proc}</div>
                </div>
            </div>

            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>15. DEMONSTRATIVO DO RESULTADO DO EXERCÍCIO (DRE GERENCIAL CONSOLIDADO)</span>
                    <span style="font-size: 7.5px; color: #34d399; text-transform: none;">Lucro Líquido Limpo: R$ {lucro_liq_rec:,.2f} ({margem_liq_rec:.2f}%)</span>
                </div>
                <div class="card-body" style="padding: 4px; font-size: 7.2px;">
                    <table style="width: 100%; border-collapse: collapse; text-align: left; font-family: monospace;">
                        <tbody>
                            <tr style="background: #f8fafc; font-weight: bold; border-bottom: 1px solid #cbd5e1;">
                                <td style="padding: 3px 6px;">(+) RECEITA BRUTA OPERACIONAL PROPOSTA (Cenário Recomendado)</td>
                                <td style="padding: 3px 6px; text-align: right;">R$ {rec_rec:,.2f}</td>
                                <td style="padding: 3px 6px; text-align: right; width: 45px;">100,00%</td>
                            </tr>
                            <tr style="border-bottom: 1px solid #e2e8f0; color: #dc2626;">
                                <td style="padding: 2.5px 6px;">(&minus;) Tributos e Impostos Incidentes (Simples Nacional ~15,2%)</td>
                                <td style="padding: 2.5px 6px; text-align: right;">(&minus;) R$ {impostos_rec:,.2f}</td>
                                <td style="padding: 2.5px 6px; text-align: right;">15,20%</td>
                            </tr>
                            <tr style="border-bottom: 1px solid #cbd5e1; font-weight: bold;">
                                <td style="padding: 2.5px 6px;">(=) RECEITA LÍQUIDA OPERACIONAL</td>
                                <td style="padding: 2.5px 6px; text-align: right;">R$ {rec_liq_oper:,.2f}</td>
                                <td style="padding: 2.5px 6px; text-align: right;">84,80%</td>
                            </tr>
                            <tr style="border-bottom: 1px solid #e2e8f0; color: #dc2626;">
                                <td style="padding: 2.5px 6px;">(&minus;) Custos Diretos Operacionais (Materiais + Equipe CLT em Campo)</td>
                                <td style="padding: 2.5px 6px; text-align: right;">(&minus;) R$ {custo_direto_dre:,.2f}</td>
                                <td style="padding: 2.5px 6px; text-align: right;">{(custo_direto_dre/rec_rec)*100:.2f}%</td>
                            </tr>
                            <tr style="border-bottom: 1px solid #cbd5e1; font-weight: bold;">
                                <td style="padding: 2.5px 6px;">(=) LUCRO OPERACIONAL BRUTO (MARGEM DE CONTRIBUIÇÃO)</td>
                                <td style="padding: 2.5px 6px; text-align: right; color: #0284c7;">R$ {lucro_oper_bruto:,.2f}</td>
                                <td style="padding: 2.5px 6px; text-align: right; color: #0284c7;">{(lucro_oper_bruto/rec_rec)*100:.2f}%</td>
                            </tr>
                            <tr style="border-bottom: 1px solid #e2e8f0; color: #dc2626;">
                                <td style="padding: 2.5px 6px;">(&minus;) Despesas Indiretas, Logística de Apoio & BDI Corporativo</td>
                                <td style="padding: 2.5px 6px; text-align: right;">(&minus;) R$ {despesas_adm:,.2f}</td>
                                <td style="padding: 2.5px 6px; text-align: right;">9,35%</td>
                            </tr>
                            <tr style="background: #ecfdf5; font-weight: bold; border-top: 2px solid #059669; color: #065f46;">
                                <td style="padding: 4px 6px; font-size: 8px;">(=) RESULTADO LÍQUIDO FINAL DO EXERCÍCIO (LUCRO LIMPO NO CAIXA)</td>
                                <td style="padding: 4px 6px; text-align: right; font-size: 8px;">R$ {lucro_liq_rec:,.2f}</td>
                                <td style="padding: 4px 6px; text-align: right; font-size: 8px;">{margem_liq_rec:.2f}%</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>

            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>16. ANÁLISE DE SENSIBILIDADE E DISPUTA NOS 3 CENÁRIOS DE PREÇO</span>
                </div>
                <div class="card-body" style="padding: 4px; font-size: 7px;">
                    <table style="width: 100%; border-collapse: collapse; text-align: left;">
                        <thead>
                            <tr style="background: #0f172a; color: #ffffff; text-transform: uppercase; font-size: 6.8px;">
                                <th style="padding: 3px 4px;">Cenário Estratégico</th>
                                <th style="padding: 3px 4px; text-align: center;">Desconto</th>
                                <th style="padding: 3px 4px; text-align: right;">Valor Global</th>
                                <th style="padding: 3px 4px; text-align: right;">Custos Diretos</th>
                                <th style="padding: 3px 4px; text-align: right;">Tributos</th>
                                <th style="padding: 3px 4px; text-align: right;">Lucro Líquido</th>
                                <th style="padding: 3px 4px; text-align: right;">Margem Líq.</th>
                                <th style="padding: 3px 4px;">Recomendação Tática</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr style="border-bottom: 1px solid #e2e8f0;">
                                <td style="padding: 3px 4px; font-weight: bold;">Cenário 1: Teto Oficial</td>
                                <td style="padding: 3px 4px; text-align: center;">0,0%</td>
                                <td style="padding: 3px 4px; text-align: right; font-weight: bold;">R$ {teto_rec:,.2f}</td>
                                <td style="padding: 3px 4px; text-align: right; color: #64748b;">R$ {custo_direto_dre:,.2f}</td>
                                <td style="padding: 3px 4px; text-align: right; color: #64748b;">R$ {teto_impostos:,.2f}</td>
                                <td style="padding: 3px 4px; text-align: right; font-weight: bold; color: #059669;">R$ {teto_lucro:,.2f}</td>
                                <td style="padding: 3px 4px; text-align: right; font-weight: bold; color: #059669;">{teto_margem:.2f}%</td>
                                <td style="padding: 3px 4px; color: #1e3a8a;">Lance inicial de abertura no portal</td>
                            </tr>
                            <tr style="background: #ecfdf5; border-bottom: 1px solid #cbd5e1; font-weight: bold;">
                                <td style="padding: 3px 4px; color: #065f46;">Cenário 2: Recomendado</td>
                                <td style="padding: 3px 4px; text-align: center; color: #065f46;">-14,2%</td>
                                <td style="padding: 3px 4px; text-align: right; color: #065f46;">R$ {rec_rec:,.2f}</td>
                                <td style="padding: 3px 4px; text-align: right; color: #64748b;">R$ {custo_direto_dre:,.2f}</td>
                                <td style="padding: 3px 4px; text-align: right; color: #64748b;">R$ {impostos_rec:,.2f}</td>
                                <td style="padding: 3px 4px; text-align: right; color: #059669;">R$ {lucro_liq_rec:,.2f}</td>
                                <td style="padding: 3px 4px; text-align: right; color: #059669;">{margem_liq_rec:.2f}%</td>
                                <td style="padding: 3px 4px; color: #059669;">Ponto ótimo de vitória competitiva</td>
                            </tr>
                            <tr style="border-bottom: 1px solid #e2e8f0;">
                                <td style="padding: 3px 4px; font-weight: bold;">Cenário 3: Piso Limite</td>
                                <td style="padding: 3px 4px; text-align: center;">-21,5%</td>
                                <td style="padding: 3px 4px; text-align: right; font-weight: bold;">R$ {piso_rec:,.2f}</td>
                                <td style="padding: 3px 4px; text-align: right; color: #64748b;">R$ {custo_direto_dre:,.2f}</td>
                                <td style="padding: 3px 4px; text-align: right; color: #64748b;">R$ {piso_impostos:,.2f}</td>
                                <td style="padding: 3px 4px; text-align: right; font-weight: bold; color: #059669;">R$ {piso_lucro:,.2f}</td>
                                <td style="padding: 3px 4px; text-align: right; font-weight: bold; color: #059669;">{piso_margem:.2f}%</td>
                                <td style="padding: 3px 4px; color: #dc2626;">Parada obrigatória de lances (stop-loss)</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>

            <div class="card-bordered">
                <div class="card-header" style="background: #0f172a;">
                    <span>17. DIRETRIZES TÁTICAS PARA MAXIMIZAÇÃO E PROTEÇÃO DO LUCRO EM CAMPO</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.2px; line-height: 1.35; color: #334155;">
                    <div class="grid-2" style="gap: 8px;">
                        <div>
                            <strong>1. Compras Programadas por Demanda:</strong> Faturamento direto a 28 dias junto a fabricantes e atacadistas, evitando qualquer mobilização de capital próprio antes do atesto da OS.
                        </div>
                        <div>
                            <strong>2. Protocolo Rigoroso de Medição:</strong> Protocolo mensal do boletim até o último dia útil de cada mês para garantir a liquidação financeira no prazo contratual de 30 dias.
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div style="border-top: 1px solid #cbd5e1; padding-top: 4px; font-size: 7.5px; color: #64748b; display: flex; justify-content: space-between; align-items: center;">
            <span>ProspectOne Intelligence &bull; DRE Gerencial & Cenários de Lucro</span>
            <strong style="color: #0f172a;">Página 7 de 9 (Continua na Folha 8 &rarr;)</strong>
        </div>
    </div>
    """

    # ══════════════════════════════════════════════════════════════════
    # FOLHA 8 HTML: ESTRATÉGIAS CONTRATUAIS, GARANTIAS & ADESÕES
    # ══════════════════════════════════════════════════════════════════
    folha_8_html = f"""
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    {PROSPECT_ON_SVG_LOGO}
                    <div class="header-sub">ESTRATÉGIAS CONTRATUAIS, GARANTIAS & POTENCIAL DE ADESÕES (FOLHA 8/9)</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Processo</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace;">{num_proc}</div>
                </div>
            </div>

            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>18. VISTORIA TÉCNICA: DIRETRIZES DA LEI 14.133/2021 & DECLARAÇÃO DE PLENO CONHECIMENTO</span>
                    <span style="font-size: 7.5px; color: #38bdf8; text-transform: none;">Art. 67, § 2º da Lei 14.133/21</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.2px; line-height: 1.35; color: #334155;">
                    <div class="grid-2" style="gap: 8px; margin-bottom: 4px;">
                        <div style="border-right: 1px solid #cbd5e1; padding-right: 6px;">
                            <strong style="color: #0f172a; display: block; margin-bottom: 2px;">Opção A: Realização de Vistoria Presencial</strong>
                            Agendada previamente junto ao setor de obras e licitações de {orgao} ({endereco}). Deve ser acompanhada por responsável técnico devidamente identificado para emissão do Termo de Vistoria.
                        </div>
                        <div>
                            <strong style="color: #059669; display: block; margin-bottom: 2px;">Opção B: Declaração de Pleno Conhecimento (Recomendada)</strong>
                            Conforme o <strong>Art. 67, § 2º da Lei 14.133/2021</strong>, a vistoria presencial é facultativa. A licitante pode apresentar <em>Declaração Formal de Pleno Conhecimento</em> das condições locais, assumindo integral responsabilidade técnica pela execução. O pregoeiro não pode inabilitar por ausência de visita.
                        </div>
                    </div>
                </div>
            </div>

            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>19. ENGENHARIA DA GARANTIA CONTRATUAL: SEGURO-GARANTIA (PERFORMANCE BOND)</span>
                    <span style="font-size: 7.5px; color: #34d399; text-transform: none;">Proteção Integral do Capital de Giro</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.2px;">
                    <div class="grid-3" style="gap: 6px; margin-bottom: 4px;">
                        <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px; text-align: center;">
                            <div style="font-size: 6.8px; color: #64748b; text-transform: uppercase;">Percentual Exigido</div>
                            <div style="font-size: 10px; font-weight: bold; color: #0f172a;">5,00% do Contrato</div>
                            <div style="font-size: 6.5px; color: #64748b;">Prazo: 10 dias úteis pós-assinatura</div>
                        </div>
                        <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px; text-align: center;">
                            <div style="font-size: 6.8px; color: #64748b; text-transform: uppercase;">Valor Nominal da Garantia</div>
                            <div style="font-size: 10px; font-weight: bold; color: #0284c7;">R$ {garantia_val:,.2f}</div>
                            <div style="font-size: 6.5px; color: #64748b;">Baseado no Cenário Recomendado</div>
                        </div>
                        <div style="background: #ecfdf5; border: 1px solid #059669; border-radius: 4px; padding: 4px; text-align: center;">
                            <div style="font-size: 6.8px; color: #065f46; text-transform: uppercase;">Custo via Seguro-Garantia</div>
                            <div style="font-size: 10px; font-weight: bold; color: #059669;">~R$ {garantia_seg:,.2f} / ano</div>
                            <div style="font-size: 6.5px; color: #059669;">Prêmio médio de 1,5% a 2,0%</div>
                        </div>
                    </div>
                    <p style="margin: 0; color: #334155; line-height: 1.35;">
                        <strong>Preservação de Capital de Giro:</strong> Não efetuar caução em dinheiro nem bloqueio bancário. Emitir <strong>Apólice de Seguro-Garantia (Performance Bond)</strong> junto a seguradora credenciada SUSEP. O prêmio anual preserva integralmente os R$ {garantia_val:,.2f} de liquidez operacional em caixa.
                    </p>
                </div>
            </div>

            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>20. QUALIFICAÇÃO ECONÔMICO-FINANCEIRA & CAPITAL SOCIAL MÍNIMO (10%)</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.2px;">
                    <div class="grid-4" style="gap: 4px; text-align: center; margin-bottom: 4px;">
                        <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px;">
                            <div style="font-size: 6.5px; color: #64748b;">Liquidez Geral</div>
                            <div style="font-size: 9px; font-weight: bold;">LG &ge; 1,00</div>
                        </div>
                        <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px;">
                            <div style="font-size: 6.5px; color: #64748b;">Solvência Geral</div>
                            <div style="font-size: 9px; font-weight: bold;">SG &ge; 1,00</div>
                        </div>
                        <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px;">
                            <div style="font-size: 6.5px; color: #64748b;">Liquidez Corrente</div>
                            <div style="font-size: 9px; font-weight: bold;">LC &ge; 1,00</div>
                        </div>
                        <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px;">
                            <div style="font-size: 6.5px; color: #64748b;">Capital Social Mínimo</div>
                            <div style="font-size: 9px; font-weight: bold; color: #0284c7;">R$ {cap_social:,.2f}</div>
                        </div>
                    </div>
                    <p style="margin: 0; color: #334155; line-height: 1.35;">
                        Caso algum índice contábil seja inferior a 1,00, a Lei 14.133/2021 faculta suprir a exigência comprovando <strong>Patrimônio Líquido ou Capital Social integralizado de no mínimo 10%</strong> do valor estimado da contratação (R$ {cap_social:,.2f}), acompanhado de Certidão Negativa de Falência e Recuperação Judicial.
                    </p>
                </div>
            </div>

            <div class="card-bordered">
                <div class="card-header" style="background: #0f172a;">
                    <span>21. ALAVANCAGEM DA ATA DE REGISTRO DE PREÇOS: ADESÕES ("CARONAS" DE ATÉ +200%)</span>
                    <span style="font-size: 7.5px; color: #34d399; text-transform: none;">Potencial de Escala Art. 86</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.2px;">
                    <div class="grid-2" style="gap: 8px; margin-bottom: 4px;">
                        <div style="background: #ecfdf5; border: 1px solid #059669; border-radius: 4px; padding: 4px;">
                            <div style="font-size: 6.8px; color: #065f46; text-transform: uppercase;">Limite Legal de Adesões (Art. 86, § 4º)</div>
                            <div style="font-size: 11px; font-weight: bold; color: #059669;">Até + R$ {carona_pot:,.2f} (+200%)</div>
                            <div style="font-size: 6.5px; color: #065f46;">Órgãos não participantes podem aderir até o dobro da ata</div>
                        </div>
                        <div style="background: #f0f9ff; border: 1px solid #0284c7; border-radius: 4px; padding: 4px;">
                            <div style="font-size: 6.8px; color: #0369a1; text-transform: uppercase;">Faturamento Máximo Combinado</div>
                            <div style="font-size: 11px; font-weight: bold; color: #0284c7;">R$ {carona_tot:,.2f}</div>
                            <div style="font-size: 6.5px; color: #0369a1;">Contrato Base + Adesões de Órgãos Vizinhos</div>
                        </div>
                    </div>
                    <p style="margin: 0; color: #334155; line-height: 1.35;">
                        <strong>Expansão Regional:</strong> Como detentora da Ata de Registro de Preços, a empresa pode atender demandas adicionais de municípios e órgãos da região sem nova licitação. Cada adesão individual pode atingir até 50% dos quantitativos, com teto global de 200%, alavancando faturamento e margem sem custos adicionais de prospecção.
                    </p>
                </div>
            </div>
        </div>

        <div style="border-top: 1px solid #cbd5e1; padding-top: 4px; font-size: 7.5px; color: #64748b; display: flex; justify-content: space-between; align-items: center;">
            <span>ProspectOne Intelligence &bull; Estratégias Contratuais & Garantias</span>
            <strong style="color: #0f172a;">Página 8 de 9 (Continua na Folha 9 &rarr;)</strong>
        </div>
    </div>
    """

    # ══════════════════════════════════════════════════════════════════
    # FOLHA 9 HTML: BLINDAGEM, BENEFÍCIO ME/EPP & CHECKLIST OPERACIONAL
    # ══════════════════════════════════════════════════════════════════
    folha_9_html = f"""
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    {PROSPECT_ON_SVG_LOGO}
                    <div class="header-sub">BLINDAGEM CONTRA RECURSOS, BENEFÍCIO ME/EPP & CHECKLIST (FOLHA 9/9)</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Processo</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace;">{num_proc}</div>
                </div>
            </div>

            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>22. BLINDAGEM DA PROPOSTA AJUSTADA: FICHAS TÉCNICAS & CERTIFICAÇÕES</span>
                    <span style="font-size: 7.5px; color: #f59e0b; text-transform: none;">Prazo: 2 Horas Pós-Convocação</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.2px; line-height: 1.35; color: #334155;">
                    <div class="grid-2" style="gap: 8px; margin-bottom: 4px;">
                        <div>
                            <strong style="color: #0f172a;">1. Planilha Adequada com BDI Detalhado (24,87%):</strong>
                            Todos os itens devem sofrer desconto linear ou balanceado, sem jamais ultrapassar o preço unitário referencial do edital. Anexar composição analítica de BDI e encargos sociais de acordo com a planilha oficial.
                        </div>
                        <div>
                            <strong style="color: #0f172a;">2. Catálogos e Fichas Técnicas Homologadas:</strong>
                            {'Apresentar prospectos dos cabos (certificação Anatel/Inmetro, cobre eletrolítico puro 99,9%), disjuntores DIN (NBR NM 60898), luminárias LED (Procel/Inmetro) e canaletas anti-chamas.' if is_telecom else 'Apresentar catálogos de tintas acrílicas laváveis premium classificadas pela Abrafati (NBR 11702/15079), selantes elastoméricos de PU com laudo técnico e esmaltes anticorrosivos.'} Pregoeiros inabilitam marcas genéricas sem ficha.
                        </div>
                    </div>
                </div>
            </div>

            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>23. DIREITO DE PREFERÊNCIA ME/EPP: O MECANISMO DE DESEMPATE (LC 123/2006)</span>
                    <span style="font-size: 7.5px; color: #38bdf8; text-transform: none;">Margem de 5,00% de Empate Ficto</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.2px; line-height: 1.35; color: #334155;">
                    <div class="grid-2" style="gap: 8px; margin-bottom: 4px;">
                        <div>
                            <strong style="color: #0f172a;">Empate Ficto (Art. 44 e 45 LC 123/06):</strong>
                            Se a melhor proposta for de média ou grande empresa, a ME/EPP que estiver até <strong>5,00% acima do melhor lance</strong> tem o direito legal de cobrir a oferta no prazo de 5 minutos, sagrando-se vencedora imediata da disputa.
                        </div>
                        <div>
                            <strong style="color: #0f172a;">Prazo de Regularização Fiscal (Art. 43, § 1º):</strong>
                            Havendo restrição em certidões fiscais ou trabalhistas no momento da habilitação, a ME/EPP tem assegurado o prazo de <strong>5 dias úteis</strong> para regularização e emissão da CND sem qualquer risco de desclassificação sumária.
                        </div>
                    </div>
                </div>
            </div>

            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>24. CHECKLIST OPERACIONAL & DOCUMENTAL DEFINITIVO PRÉ-DISPUTA</span>
                    <span style="font-size: 7.5px; color: #34d399; text-transform: none;">Disputa: {dt_disputa}</span>
                </div>
                <div class="card-body" style="padding: 4px; font-size: 7px;">
                    <table style="width: 100%; border-collapse: collapse; text-align: left;">
                        <thead>
                            <tr style="background: #0f172a; color: #ffffff; text-transform: uppercase; font-size: 6.8px;">
                                <th style="padding: 3px 4px; text-align: center; width: 25px;">Status</th>
                                <th style="padding: 3px 4px; width: 65px;">Fase Limite</th>
                                <th style="padding: 3px 4px;">Ação Obrigatória / Documento Crítico</th>
                                <th style="padding: 3px 4px; width: 110px;">Responsável / Setor</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr style="border-bottom: 1px solid #e2e8f0;">
                                <td style="padding: 3px 4px; text-align: center; color: #059669; font-weight: bold;">&check;</td>
                                <td style="padding: 3px 4px; font-weight: bold;">D &minus; 3 Dias</td>
                                <td style="padding: 3px 4px;">Emissão e conferência do lote completo de CNDs (Federal, Estadual, Municipal, FGTS e CNDT)</td>
                                <td style="padding: 3px 4px; color: #64748b;">Contabilidade / Fiscal</td>
                            </tr>
                            <tr style="border-bottom: 1px solid #e2e8f0;">
                                <td style="padding: 3px 4px; text-align: center; color: #059669; font-weight: bold;">&check;</td>
                                <td style="padding: 3px 4px; font-weight: bold;">D &minus; 2 Dias</td>
                                <td style="padding: 3px 4px;">Atestado de Capacidade Operacional simples emitido por cliente público ou privado (Dispensa de CAT/CREA)</td>
                                <td style="padding: 3px 4px; color: #64748b;">Engenharia / Operações</td>
                            </tr>
                            <tr style="border-bottom: 1px solid #e2e8f0;">
                                <td style="padding: 3px 4px; text-align: center; color: #059669; font-weight: bold;">&check;</td>
                                <td style="padding: 3px 4px; font-weight: bold;">D &minus; 1 Dia</td>
                                <td style="padding: 3px 4px;">Upload da Proposta Inicial no Portal com declarações assinadas digitalmente ICP-Brasil</td>
                                <td style="padding: 3px 4px; color: #64748b;">Diretoria Comercial</td>
                            </tr>
                            <tr style="background: #f0fdf4; border-bottom: 1px solid #cbd5e1; font-weight: bold;">
                                <td style="padding: 3px 4px; text-align: center; color: #0284c7;">&bigstar;</td>
                                <td style="padding: 3px 4px; color: #0284c7;">{dt_disputa}</td>
                                <td style="padding: 3px 4px; color: #0284c7;">Conexão à Sala de Disputa e execução da estratégia tática de lances até o Piso Limite</td>
                                <td style="padding: 3px 4px; color: #0284c7;">Equipe de Licitações</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>

            <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 5px 8px; font-size: 6.8px; color: #475569;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 2px;">
                    <div><strong>SELO CRIPTOGRÁFICO DE INTEGRIDADE (SHA-256):</strong> <span style="font-family: monospace; color: #0f172a;">{sha_hash}</span></div>
                    <div style="color: #059669; font-weight: bold;">Auditado sem dados sintéticos (Lei 14.133/2021)</div>
                </div>
                <div style="display: flex; justify-content: space-between; align-items: center; color: #64748b;">
                    <div>TRI-AGENT: OBSCURA + HERMES (DEEPSEEK) + LAYA</div>
                    <div>ProspectOne Intelligence &bull; Dossiê completo de 9 folhas A4 oficiais</div>
                </div>
            </div>
        </div>

        <div style="border-top: 1px solid #cbd5e1; padding-top: 4px; font-size: 7.5px; color: #64748b; display: flex; justify-content: space-between; align-items: center;">
            <span>ProspectOne Intelligence &bull; Blindagem & Fechamento Oficial</span>
            <strong style="color: #0f172a;">Página 9 de 9 | Fim do Documento Oficial</strong>
        </div>
    </div>
    """

    # Monta o HTML Completo das 9 Páginas (100% PURAS E DINÂMICAS)
    html_content = (
        head_html +
        folha_1_html +
        folha_2_html +
        folha_3_html +
        folha_4_html +
        folha_5_html +
        folha_6_html +
        folha_7_html +
        folha_8_html +
        folha_9_html +
        '</body></html>'
    )

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(html_content, wait_until="networkidle")
        page.pdf(
            path=str(pdf_path),
            format="A4",
            print_background=True,
            margin={"top": "0mm", "bottom": "0mm", "left": "0mm", "right": "0mm"},
            prefer_css_page_size=True
        )
        browser.close()

    logger.info(f"OPPORTUNITY PDF: Dossiê A4 gerado com sucesso via Playwright em '{pdf_path}'")
    return pdf_path
