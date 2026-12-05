# -*- coding: utf-8 -*-
"""
ProspectOne — Manual Tático Executivo de Pintura Predial (9 Páginas A4)
Compêndio de Armas Estratégicas, Teses Jurídicas e Minutas Práticas para Licitações de Pintura.

Estrutura de 9 Páginas A4 Independentes:
- Folha 1: Dispensa de Registro no CREA e CAT de Engenheiro + Validade de Atestado Privado de Condomínio
- Folha 2: Dispensa de Vistoria Técnica Obrigatória (Participação Remota e Declaração de Pleno Conhecimento)
- Folha 3: A Regra do Somatório Ilimitado de Atestados de Metragem (Art. 67, § 2º da Lei 14.133/21)
- Folha 4: Engenharia do Seguro-Garantia (Performance Bond) — Preservação de 100% do Capital de Giro
- Folha 5: Alavancagem Operacional — Subcontratação Legal Estratégica (Art. 122 da Lei 14.133/21)
- Folha 6: Dominância de Mercado com a Lei Complementar 123/2006 (ME/EPP no Pregão Eletrônico)
- Folha 7: Combate a Direcionamento de Marcas de Tintas e Insumos (Art. 41 da Lei 14.133/21)
- Folha 8: Multiplicação Exponencial de Faturamento — Atas de Registro de Preços (SRP) e "Caronas"
"""

import os
import sys
from pathlib import Path

# Garantir importação de src independente do cwd
_backend_dir = Path(__file__).resolve().parent.parent.parent
if str(_backend_dir) not in sys.path:
    sys.path.insert(0, str(_backend_dir))

from zoneinfo import ZoneInfo
from datetime import datetime
from playwright.sync_api import sync_playwright
from src.utils.logger import logger

def generate_manual_tatico_pintura_pdf(force_regenerate: bool = False) -> Path:
    """Gera o Manual Tático de 9 Páginas A4 para Licitações de Pintura Predial."""
    base_dir = Path(__file__).resolve().parent.parent.parent
    output_dir = base_dir / "data" / "edital_cache"
    output_dir.mkdir(parents=True, exist_ok=True)

    pdf_filename = "Manual_Tatico_9_Paginas_Armas_Licitacao_Pintura.pdf"
    pdf_path = output_dir / pdf_filename

    # Caminho na pasta oficial de Oportunidades Auditadas
    auditadas_pintura_dir = Path(r"C:\Users\jonat\Desktop\Oportunidades\Auditadas\PINTURA")
    auditadas_pdf_path = auditadas_pintura_dir / "MANUAL_TATICO_9_PAGINAS_ARMAS_LICITACAO_PINTURA.pdf"

    if not force_regenerate and pdf_path.exists() and pdf_path.stat().st_size > 150000:
        logger.info(f"MANUAL TÁTICO PDF: Servindo do cache ({pdf_path})")
        return pdf_path

    now_brt = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%d/%m/%Y às %H:%M BRT")

    # Template Head com medidas A4 estritas
    template_dir = Path(__file__).resolve().parent / "templates"
    head_file = template_dir / "head.html"
    if head_file.exists():
        with open(head_file, "r", encoding="utf-8") as f:
            head_html = f.read()
    else:
        head_html = "<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'></head><body>"

    # Estilos adicionais para garantir densidade e acabamento executivo
    custom_style = """
    <style>
        .tatico-badge {
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            color: #38bdf8;
            font-size: 7.5px;
            font-weight: 800;
            padding: 3px 8px;
            border-radius: 4px;
            border: 1px solid #0284c7;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            display: inline-flex;
            align-items: center;
            gap: 4px;
        }
        .lei-box {
            background: #f8fafc;
            border-left: 3.5px solid #0284c7;
            border-radius: 0 4px 4px 0;
            padding: 6px 8px;
            margin: 5px 0;
            font-size: 7.8px;
            color: #1e293b;
            line-height: 1.4;
        }
        .lei-box strong {
            color: #0369a1;
        }
        .minuta-box {
            background: #fafaf9;
            border: 1px dashed #78716c;
            border-radius: 4px;
            padding: 7px 9px;
            margin-top: 5px;
            font-family: "Courier New", Courier, monospace;
            font-size: 7.2px;
            color: #292524;
            line-height: 1.35;
        }
        .tag-carta {
            background: #ecfdf5;
            color: #047857;
            border: 1px solid #10b981;
            font-size: 7px;
            font-weight: bold;
            padding: 2px 6px;
            border-radius: 3px;
            text-transform: uppercase;
        }
        .step-item {
            display: flex;
            gap: 6px;
            margin-bottom: 4px;
            font-size: 7.6px;
            color: #334155;
            line-height: 1.35;
        }
        .step-num {
            background: #0f172a;
            color: #ffffff;
            font-weight: 900;
            font-size: 7px;
            width: 14px;
            height: 14px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }
    </style>
    """

    # ══════════════════════════════════════════════════════════════════
    # PÁGINA 1: DISPENSA DE CREA / CAT & ATESTADO DE CONDOMÍNIO
    # ══════════════════════════════════════════════════════════════════
    folha_1_html = f"""
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    <h1 class="header-title">OTTO PINTURAS — MANUAL TÁTICO DE LICITAÇÕES PREDIAIS</h1>
                    <div class="header-sub">FOLHA 1/9: O "MASTERCARD" TÉCNICO — DISPENSA DE CREA/CAT & ATESTADOS PRIVADOS</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Arma Estratégica #01</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace; color: #0284c7;">LEI 14.133 & STJ</div>
                </div>
            </div>

            <div style="display: flex; justify-content: space-between; align-items: center; background: #0f172a; color: #ffffff; padding: 5px 8px; border-radius: 4px; margin-bottom: 6px;">
                <span class="tatico-badge">🛡️ Tese de Habilitação Inviolável</span>
                <span style="font-size: 7.5px; color: #38bdf8;">Pintura Predial não é atividade privativa de Engenharia</span>
                <span class="tag-carta">Zero Dependência de ART</span>
            </div>

            <!-- Bloco 1: A Fundamentação Jurídica Irrefutável -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #f1f5f9; color: #0f172a;">
                    <span>1. Fundamentação Jurídica: Por que Pintura Predial Dispensa Registro no CREA / CAT</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="lei-box">
                        <strong>• Lei Federal nº 6.839/1980 (Art. 1º) & Lei nº 5.194/1966:</strong> A inscrição de empresas e a contratação de profissionais habilitados nos conselhos de fiscalização (CREA/CAU) é obrigatória <em>exclusivamente em razão da sua atividade básica ou da prestação de serviços a terceiros</em>. A atividade de pintura de edifícios (CNAE 4330-4/04) é serviço comum de acabamento, asseio e conservação predial, que não afeta a estrutura do imóvel.
                    </div>
                    <div class="lei-box">
                        <strong>• STJ — Recurso Especial REsp nº 1.722.957/SP (Jurisprudência Pacificada):</strong> O Superior Tribunal de Justiça assentou de forma definitiva que empresas com atividade principal voltada a pinturas e manutenções prediais comuns <strong>não estão obrigadas a registrar-se no CREA</strong> nem a manter engenheiro como responsável técnico em seus quadros permanentes.
                    </div>
                    <div class="lei-box">
                        <strong>• TCU (Acórdão 2.898/2012 - Plenário) & TCESP (Súmula 23):</strong> O Tribunal de Contas da União e o TCE-SP vedam a exigência de atestados emitidos com certidão de acervo técnico (CAT) do CREA para serviços de engenharia comuns ou de manutenção, por caracterizar cláusula restritiva à competitividade (Art. 37, XXI da CF/88 e Art. 9º da Lei 14.133/21).
                    </div>
                </div>
            </div>

            <!-- Bloco 2: Como Usar o Atestado de Condomínio Privado -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #f1f5f9; color: #0f172a;">
                    <span>2. O Trunfo Operacional: Comprovação por Atestado de Pessoa Jurídica de Direito Privado</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <p style="margin: 0 0 5px 0; font-size: 7.7px; color: #334155; line-height: 1.35;">
                        O <strong>Art. 67, § 1º da Lei 14.133/2021</strong> prescreve expressamente: <em>"A exigência de atestados será restrita às parcelas de maior relevância ou valor significativo... emitidos por pessoas jurídicas de direito público OU PRIVADO"</em>. Ou seja, qualquer serviço de pintura realizado pela Otto Pinturas em <strong>condomínio residencial, edifício comercial, hotel, shopping ou hospital privado</strong> serve como comprovação 100% legal de capacidade técnico-operacional.
                    </p>
                    <div class="step-item">
                        <div class="step-num">1</div>
                        <div><strong>Emissão pelo Síndico / Administradora:</strong> O documento deve conter papel timbrado (se houver) ou identificação do Condomínio, CNPJ, endereço e assinatura do síndico em exercício com ata de eleição anexa (ou da administradora).</div>
                    </div>
                    <div class="step-item">
                        <div class="step-num">2</div>
                        <div><strong>Discriminação dos Serviços & Quantitativos:</strong> Deve citar expressamente a área aproximada pintada (ex: 4.800 m² de fachada externa), o tipo de acabamento (látex acrílico, texturização, impermeabilização) e a atestação de que o serviço foi entregue no prazo e com excelente padrão de qualidade.</div>
                    </div>
                    <div class="step-item">
                        <div class="step-num">3</div>
                        <div><strong>Zero Necessidade de Visto do CREA:</strong> O atestado de condomínio NÃO precisa ser averbado no conselho de engenharia. Apresenta-se o atestado original digital assinado (Gov.br ou certificado ICP-Brasil) ou cópia autenticada.</div>
                    </div>
                </div>
            </div>

            <!-- Bloco 3: Minuta Pronta de Impugnação / Esclarecimento -->
            <div class="card-bordered">
                <div class="card-header" style="background: #0f172a; color: #ffffff;">
                    <span>3. Minuta de Blindagem para Protocolar se o Edital Exigir CREA / CAT</span>
                    <span style="font-size: 7px; color: #38bdf8;">Copiar & Protocolar no Portal</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="minuta-box">
                        <strong>AO ILUSTRÍSSIMO SENHOR PREGOEIRO / COMISSÃO DE CONTRATAÇÃO</strong><br>
                        <strong>Ref.: Pedido de Esclarecimento / Impugnação Parcial — Exigência Indevida de Registro no CREA/CAT</strong><br>
                        "A licitante vem requerer a retificação do item que exige registro no CREA e Certidão de Acervo Técnico (CAT) para serviços de pintura predial. A atividade de pintura de edifícios (CNAE 4330-4/04) é serviço comum de acabamento e manutenção predial, dispensada de registro no conselho regional de engenharia conforme pacificado pelo Superior Tribunal de Justiça no <strong>REsp nº 1.722.957/SP</strong> e pela <strong>Lei Federal nº 6.839/80 (Art. 1º)</strong>. Ademais, o <strong>Art. 67, § 1º da Lei 14.133/2021</strong> autoriza expressamente a comprovação de capacidade técnico-operacional mediante atestados emitidos por pessoas jurídicas de direito público ou privado. Requer-se a confirmação de aceitação de atestados de capacidade emitidos por pessoas jurídicas privadas (condomínios/edifícios), sob pena de restrição indevida à ampla competitividade (Art. 37, XXI da CF/88 e Súmula 23 do TCESP)."
                    </div>
                </div>
            </div>
        </div>

        <!-- Rodapé da Folha -->
        <div style="border-top: 1px solid #cbd5e1; padding-top: 4px; display: flex; justify-content: space-between; font-size: 7px; color: #64748b;">
            <span>Otto Pinturas • Prospect-On Bidding Intelligence PRO</span>
            <span>Folha 1 de 9 — Habilitação Técnica Soberana</span>
            <span>Lei 14.133/21 • STJ REsp 1.722.957/SP</span>
        </div>
    </div>
    """

    # ══════════════════════════════════════════════════════════════════
    # PÁGINA 2: DISPENSA DE VISTORIA TÉCNICA PRÉVIA OBRIGATÓRIA
    # ══════════════════════════════════════════════════════════════════
    folha_2_html = f"""
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    <h1 class="header-title">OTTO PINTURAS — MANUAL TÁTICO DE LICITAÇÕES PREDIAIS</h1>
                    <div class="header-sub">FOLHA 2/9: O "PASSAPORTE" REMOTO — DISPENSA DE VISTORIA PRÉVIA OBRIGATÓRIA</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Arma Estratégica #02</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace; color: #059669;">ART. 67, § 2º LEI 14.133</div>
                </div>
            </div>

            <div style="display: flex; justify-content: space-between; align-items: center; background: #064e3b; color: #ffffff; padding: 5px 8px; border-radius: 4px; margin-bottom: 6px;">
                <span class="tatico-badge" style="border-color: #34d399; color: #6ee7b7;">🚀 Escala Estadual Sem Viagens Prévias</span>
                <span style="font-size: 7.5px; color: #a7f3d0;">Dispute em 50+ cidades simultaneamente sem custo de deslocamento</span>
                <span class="tag-carta" style="background: #ffffff; color: #065f46;">Direito Subjetivo</span>
            </div>

            <!-- Bloco 1: A Lei 14.133/2021 Sepultou a Vistoria Obrigatória -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #f1f5f9; color: #0f172a;">
                    <span>1. A Nova Ordem Legal: Vistoria Presencial é Estritamente Facultativa</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="lei-box" style="border-left-color: #059669;">
                        <strong>• Art. 67, § 2º da Lei Federal nº 14.133/2021:</strong><br>
                        <em>"Se a avaliação prévia do local de execução for imprescindível para o conhecimento das peculiaridades do objeto, será assegurada ao licitante a possibilidade de realização de vistoria prévia... <strong>podendo a vistoria ser substituída por declaração formal subscrita pelo responsável técnico acerca do conhecimento pleno das condições e das peculiaridades da contratação</strong>."</em>
                    </div>
                    <div class="lei-box" style="border-left-color: #059669;">
                        <strong>• Jurisprudência Pacificada do TCU (Acórdãos 1.849/2023, 2.165/2014 e 1.443/2014 - Plenário):</strong><br>
                        O TCU reitera categoricamente que a exigência de visita técnica como requisito indispensável de habilitação é <strong>ilegal e ofensiva ao princípio da competitividade</strong>. A vistoria física deve ser sempre uma opção do concorrente, nunca uma imposição que exclua empresas sediadas em outras comarcas ou regiões.
                    </div>
                </div>
            </div>

            <!-- Bloco 2: Como Participar e Vencer Sem Ir ao Local -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #f1f5f9; color: #0f172a;">
                    <span>2. Mecânica Operacional da Declaração Formal de Pleno Conhecimento</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="step-item">
                        <div class="step-num" style="background: #059669;">1</div>
                        <div><strong>Análise Remota via Prospecton:</strong> Avalie as fotos da fachada via satélite/Google Street View e quantitativos no Memorial Descritivo do edital para calibrar a taxa de perda de tinta e diárias de equipe.</div>
                    </div>
                    <div class="step-item">
                        <div class="step-num" style="background: #059669;">2</div>
                        <div><strong>Assinatura da Declaração Substitutiva:</strong> Junte a declaração formal abaixo assinada pelo representante legal da Otto Pinturas na pasta de Habilitação do portal (Compras.gov, BEC, ComprasNet).</div>
                    </div>
                    <div class="step-item">
                        <div class="step-num" style="background: #059669;">3</div>
                        <div><strong>Assunção de Risco Técnico:</strong> A declaração atesta que a Otto Pinturas conhece o projeto e que eventuais peculiaridades locais não serão utilizadas para pleitear acréscimos indevidos. Isso é exatamente o que a administração pública busca.</div>
                    </div>
                </div>
            </div>

            <!-- Bloco 3: Modelo Oficial da Declaração Substitutiva -->
            <div class="card-bordered">
                <div class="card-header" style="background: #064e3b; color: #ffffff;">
                    <span>3. Modelo Pronto: Declaração Formal de Pleno Conhecimento e Renúncia à Vistoria</span>
                    <span style="font-size: 7px; color: #6ee7b7;">Anexar no Envelope de Habilitação</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="minuta-box" style="border-color: #059669; background: #f0fdf4;">
                        <strong>DECLARAÇÃO FORMAL DE CONHECIMENTO PLENO DAS CONDIÇÕES E PECULIARIDADES LOCAIS</strong><br>
                        <strong>(Substitutiva de Vistoria Presencial — Art. 67, § 2º da Lei Federal nº 14.133/2021)</strong><br><br>
                        À COMISSÃO DE CONTRATAÇÃO / PREGOEIRO OFICIAL<br>
                        A empresa <strong>OTTO PINTURAS (CNPJ nº [INSERIR CNPJ])</strong>, por meio de seu representante legal devidamente constituído, declara expressamente, sob as penas da lei, para fins de participação na presente licitação:<br>
                        1. Que optou por <strong>NÃO realizar a vistoria técnica presencial facultativa</strong> nas dependências do local de execução das obras de pintura predial;<br>
                        2. Que tomou <strong>pleno conhecimento de todas as condições locais, ambientais, logísticas, metragens e peculiaridades da contratação</strong> através da análise acurada do Termo de Referência, Memorial Descritivo, Caderno de Encargos e levantamento fotográfico oficial fornecido no certame;<br>
                        3. Que possui plena capacidade técnico-operacional para a perfeita execução integral do objeto pactuado, assumindo sob sua exclusiva responsabilidade todo e qualquer risco decorrente de sua opção pela não realização da vistoria presencial, nos exatos termos do <strong>Artigo 67, § 2º da Lei nº 14.133/2021</strong> e do entendimento vinculante do Tribunal de Contas da União (Acórdão 1.849/2023 - Plenário).<br><br>
                        [Local e Data] • <strong>OTTO PINTURAS — DIRETORIA OPERACIONAL</strong>
                    </div>
                </div>
            </div>
        </div>

        <div style="border-top: 1px solid #cbd5e1; padding-top: 4px; display: flex; justify-content: space-between; font-size: 7px; color: #64748b;">
            <span>Otto Pinturas • Prospect-On Bidding Intelligence PRO</span>
            <span>Folha 2 de 9 — Participação Remota em Escala</span>
            <span>Lei 14.133/21 Art. 67, § 2º • TCU Acórdão 1.849/2023</span>
        </div>
    </div>
    """

    # ══════════════════════════════════════════════════════════════════
    # PÁGINA 3: SOMATÓRIO ILIMITADO DE ATESTADOS DE METRAGEM
    # ══════════════════════════════════════════════════════════════════
    folha_3_html = f"""
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    <h1 class="header-title">OTTO PINTURAS — MANUAL TÁTICO DE LICITAÇÕES PREDIAIS</h1>
                    <div class="header-sub">FOLHA 3/9: A REGRA DO SOMATÓRIO ILIMITADO DE ATESTADOS DE METRAGEM</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Arma Estratégica #03</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace; color: #d97706;">TCU SÚMULA 263</div>
                </div>
            </div>

            <div style="display: flex; justify-content: space-between; align-items: center; background: #78350f; color: #ffffff; padding: 5px 8px; border-radius: 4px; margin-bottom: 6px;">
                <span class="tatico-badge" style="border-color: #f59e0b; color: #fde68a;">📈 Multiplicação de Capacidade</span>
                <span style="font-size: 7.5px; color: #fed7aa;">Dispute grandes obras de 20.000m²+ somando pequenos atestados</span>
                <span class="tag-carta" style="background: #ffffff; color: #92400e;">Veto a Atestado Único</span>
            </div>

            <!-- Bloco 1: A Ilegalidade de Proibir Somatório -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #f1f5f9; color: #0f172a;">
                    <span>1. O Princípio Legal: Serviços Fracionáveis Permitem Somatório Obrigatório</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="lei-box" style="border-left-color: #d97706;">
                        <strong>• Art. 67, § 2º da Lei Federal nº 14.133/2021:</strong><br>
                        <em>"Será admitida a exigência de atestados com indicação de quantitativos mínimos... <strong>vedada a vedação de somatório de atestados</strong>, salvo se houver justificativa técnica plausível de que a execução do objeto somente é viável de modo contínuo e integrado."</em>
                    </div>
                    <div class="lei-box" style="border-left-color: #d97706;">
                        <strong>• Súmula nº 263 do TCU & Acórdão 2.059/2014 - Plenário:</strong><br>
                        Pintura predial, emboço, lavagem de fachada e tratamento de trincas são serviços essencialmente <strong>fracionáveis e modulares</strong>. Não há qualquer complexidade técnica que justifique exigir que 10.000 m² tenham sido executados em um único prédio. A exigência de atestado único é manobra ilegal comum em editais municipais para direcionar certames a concorrentes locais antigos.
                    </div>
                </div>
            </div>

            <!-- Bloco 2: A Engenharia de Agrupamento de Atestados da Otto -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #f1f5f9; color: #0f172a;">
                    <span>2. Como Agrupar Atestados Privados para Vencer Licitações de Grande Porte</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div style="background: #fffbeb; border: 1px solid #fde68a; border-radius: 4px; padding: 6px; margin-bottom: 6px; font-size: 7.5px;">
                        <div style="font-weight: 800; color: #b45309; text-transform: uppercase; margin-bottom: 3px;">Exemplo Prático de Aprovação:</div>
                        • <strong>Exigência do Edital da Prefeitura:</strong> Comprovar execução prévia mínima de 50% de 12.000 m² = <strong>6.000 m²</strong> de pintura externa.<br>
                        • <strong>Atestado 1 (Edifício Residencial Santos):</strong> 2.400 m² de pintura látex acrílica texturizada.<br>
                        • <strong>Atestado 2 (Condomínio Guarujá):</strong> 2.100 m² de recuperação e pintura de fachada.<br>
                        • <strong>Atestado 3 (Prédio Comercial Campinas):</strong> 1.800 m² de pintura predial interna e externa.<br>
                        • <strong>Resultado da Otto Pinturas:</strong> <strong>6.300 m² SOMADOS</strong> &rarr; HABILITAÇÃO COMPLETA E IMEDIATA!
                    </div>
                </div>
            </div>

            <!-- Bloco 3: Minuta de Impugnação contra Proibição de Somatório -->
            <div class="card-bordered">
                <div class="card-header" style="background: #78350f; color: #ffffff;">
                    <span>3. Minuta de Impugnação contra Cláusula de "Atestado Único"</span>
                    <span style="font-size: 7px; color: #fde68a;">Copiar & Protocolar</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="minuta-box" style="border-color: #d97706; background: #fffbeb;">
                        <strong>PEDIDO DE ESCLARECIMENTO / IMPUGNAÇÃO — VEDAÇÃO ILEGAL DE SOMATÓRIO DE ATESTADOS</strong><br>
                        "A licitante requer a expressa declaração de que será admitido o <strong>somatório de atestados de capacidade técnico-operacional</strong> para atendimento aos quantitativos mínimos fixados. O <strong>Art. 67, § 2º da Lei Federal nº 14.133/2021</strong> veda peremptoriamente a proibição de somatório de atestados em serviços de natureza fracionável, como a pintura e conservação predial. O Tribunal de Contas da União (Acórdão 2.059/2014 - Plenário e Súmula 263) assentou que a vedação ao somatório restringe ilegalmente a concorrência e favorece oligopólios locais. A pintura de paredes e fachadas pode ser executada por frentes de trabalho paralelas, razão pela qual múltiplos atestados que perfaçam a metragem exigida atendem integralmente à garantia da contratação."
                    </div>
                </div>
            </div>
        </div>

        <div style="border-top: 1px solid #cbd5e1; padding-top: 4px; display: flex; justify-content: space-between; font-size: 7px; color: #64748b;">
            <span>Otto Pinturas • Prospect-On Bidding Intelligence PRO</span>
            <span>Folha 3 de 9 — Somatório Ilimitado de Metragem</span>
            <span>Lei 14.133/21 Art. 67, § 2º • Súmula TCU nº 263</span>
        </div>
    </div>
    """

    # ══════════════════════════════════════════════════════════════════
    # PÁGINA 4: ENGENHARIA DO SEGURO-GARANTIA (PERFORMANCE BOND)
    # ══════════════════════════════════════════════════════════════════
    folha_4_html = f"""
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    <h1 class="header-title">OTTO PINTURAS — MANUAL TÁTICO DE LICITAÇÕES PREDIAIS</h1>
                    <div class="header-sub">FOLHA 4/9: PRESERVAÇÃO DE CAIXA — ENGENHARIA DO SEGURO-GARANTIA (PERFORMANCE BOND)</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Arma Estratégica #04</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace; color: #2563eb;">ARTS. 96-102 LEI 14.133</div>
                </div>
            </div>

            <div style="display: flex; justify-content: space-between; align-items: center; background: #1e3a8a; color: #ffffff; padding: 5px 8px; border-radius: 4px; margin-bottom: 6px;">
                <span class="tatico-badge" style="border-color: #60a5fa; color: #93c5fd;">💰 100% do Capital de Giro Protegido</span>
                <span style="font-size: 7.5px; color: #bfdbfe;">Nunca faça caução em dinheiro nem comprometa limites bancários</span>
                <span class="tag-carta" style="background: #ffffff; color: #1e40af;">Custo de 1.5% a 2%</span>
            </div>

            <!-- Bloco 1: A Lei das Garantias Contratuais -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #f1f5f9; color: #0f172a;">
                    <span>1. A Garantia de Execução Contratual na Lei 14.133/2021 (Arts. 96 a 102)</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="lei-box" style="border-left-color: #2563eb;">
                        <strong>• O Art. 96 autoriza a administração a exigir garantia de até 5% (ou 10% em casos justificados) do valor total do contrato.</strong><br>
                        O <strong>§ 1º do Art. 96</strong> garante ao contratado o <em>direito de escolha</em> da modalidade: I - Caução em dinheiro; II - Fiança bancária; III - <strong>Seguro-Garantia emitido por seguradora autorizada pela SUSEP</strong>.
                    </div>
                    <div class="grid-3" style="gap: 6px; margin-top: 6px;">
                        <div style="background: #fee2e2; border: 1px solid #f87171; border-radius: 4px; padding: 5px; text-align: center;">
                            <strong style="color: #991b1b; font-size: 7.2px; text-transform: uppercase;">Caução em Dinheiro</strong>
                            <div style="font-size: 6.8px; color: #7f1d1d; margin-top: 2px;">BLOQUEIA CAPITAL DE GIRO. Seu dinheiro fica parado na conta judicial da prefeitura por 12 meses rendendo quase nada.</div>
                        </div>
                        <div style="background: #fef3c7; border: 1px solid #f59e0b; border-radius: 4px; padding: 5px; text-align: center;">
                            <strong style="color: #92400e; font-size: 7.2px; text-transform: uppercase;">Fiança Bancária (Carta)</strong>
                            <div style="font-size: 6.8px; color: #78350f; margin-top: 2px;">CONSOME LIMITE DE CRÉDITO. O banco trava o limite de empréstimo da empresa e cobra taxas de abertura elevadas.</div>
                        </div>
                        <div style="background: #dbeafe; border: 1px solid #3b82f6; border-radius: 4px; padding: 5px; text-align: center;">
                            <strong style="color: #1e40af; font-size: 7.2px; text-transform: uppercase;">Seguro-Garantia SUSEP ⭐</strong>
                            <div style="font-size: 6.8px; color: #1e3a8a; margin-top: 2px;">PRESERVA 100% DA LIQUIDEZ. Paga-se apenas um prêmio de R$ 400 a R$ 900 por apólice. Não afeta limites bancários!</div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Bloco 2: Matemática de Caixa da Otto Pinturas -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #f1f5f9; color: #0f172a;">
                    <span>2. Comparativo Financeiro Real (Contrato de R$ 500.000,00 de Pintura)</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="grid-2" style="gap: 8px;">
                        <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 6px;">
                            <div style="font-size: 7px; color: #64748b; text-transform: uppercase; font-weight: bold;">Garantia Exigida (5% do Contrato):</div>
                            <div style="font-size: 14px; font-weight: 900; color: #0f172a; font-family: monospace;">R$ 25.000,00</div>
                            <div style="font-size: 7px; color: #dc2626; margin-top: 2px;">Impacto em Dinheiro: Menos R$ 25.000 em caixa para comprar tinta.</div>
                        </div>
                        <div style="background: #eff6ff; border: 1px solid #93c5fd; border-radius: 4px; padding: 6px;">
                            <div style="font-size: 7px; color: #1e40af; text-transform: uppercase; font-weight: bold;">Custo da Apólice Seguro-Garantia (1,8%):</div>
                            <div style="font-size: 14px; font-weight: 900; color: #2563eb; font-family: monospace;">R$ 450,00 (Taxa Única)</div>
                            <div style="font-size: 7px; color: #059669; margin-top: 2px;">Liquidez Preservada: <strong>R$ 24.550,00 livres na conta da Otto</strong>.</div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Bloco 3: Checklist Tático de Contratação Expressa em 24h -->
            <div class="card-bordered">
                <div class="card-header" style="background: #1e3a8a; color: #ffffff;">
                    <span>3. Checklist Operacional de Emissão da Apólice SUSEP em 24 Horas</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="step-item">
                        <div class="step-num" style="background: #2563eb;">1</div>
                        <div><strong>Pré-Cadastro Aberto na Corretora Especializada:</strong> Deixar o cadastro pré-aprovado junto a seguradoras credenciadas (Potto, JMalucelli, Porto, Pottencial) com Contrato Social e Balanço.</div>
                    </div>
                    <div class="step-item">
                        <div class="step-num" style="background: #2563eb;">2</div>
                        <div><strong>Envio do Termo de Homologação / Minuta do Contrato:</strong> Assim que vencer o pregão e for convocado para assinar o contrato, enviar a minuta com valor e prazo à corretora.</div>
                    </div>
                    <div class="step-item">
                        <div class="step-num" style="background: #2563eb;">3</div>
                        <div><strong>Emissão e Protocolo Digital:</strong> A apólice com certificação digital ICP-Brasil e código de validação SUSEP é emitida em até 24h e protocolada junto ao órgão antes da assinatura da Ordem de Serviço.</div>
                    </div>
                </div>
            </div>
        </div>

        <div style="border-top: 1px solid #cbd5e1; padding-top: 4px; display: flex; justify-content: space-between; font-size: 7px; color: #64748b;">
            <span>Otto Pinturas • Prospect-On Bidding Intelligence PRO</span>
            <span>Folha 4 de 9 — Preservação de Liquidez Operacional</span>
            <span>Lei 14.133/21 Arts. 96 a 102 • SUSEP Performance Bond</span>
        </div>
    </div>
    """

    # ══════════════════════════════════════════════════════════════════
    # PÁGINA 5: SUBCONTRATAÇÃO LEGAL ESTRATÉGICA
    # ══════════════════════════════════════════════════════════════════
    folha_5_html = f"""
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    <h1 class="header-title">OTTO PINTURAS — MANUAL TÁTICO DE LICITAÇÕES PREDIAIS</h1>
                    <div class="header-sub">FOLHA 5/9: ALAVANCAGEM OPERACIONAL — SUBCONTRATAÇÃO LEGAL ESTRATÉGICA</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Arma Estratégica #05</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace; color: #7c3aed;">ART. 122 LEI 14.133</div>
                </div>
            </div>

            <div style="display: flex; justify-content: space-between; align-items: center; background: #4c1d95; color: #ffffff; padding: 5px 8px; border-radius: 4px; margin-bottom: 6px;">
                <span class="tatico-badge" style="border-color: #a78bfa; color: #c4b5fd;">🏗️ Assuma Obras Globais de Alto Ticket</span>
                <span style="font-size: 7.5px; color: #ddd6fe;">Subcontrate andaimes e lavagem mantendo a margem da pintura</span>
                <span class="tag-carta" style="background: #ffffff; color: #5b21b6;">Até 25% a 30% Legal</span>
            </div>

            <!-- Bloco 1: A Lei de Subcontratação -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #f1f5f9; color: #0f172a;">
                    <span>1. O Que Diz o Art. 122 da Lei Federal nº 14.133/2021</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="lei-box" style="border-left-color: #7c3aed;">
                        <em>"Na execução do contrato e sem prejuízo das responsabilidades contratuais e legais, o contratado poderá subcontratar partes da obra, do serviço ou do fornecimento até o limite autorizado, em cada caso, pela Administração."</em>
                    </div>
                    <p style="margin: 4px 0 0 0; font-size: 7.6px; color: #334155; line-height: 1.35;">
                        <strong>A Fronteira Crítica:</strong> A lei proíbe a <em>sub-rogação total</em> (vender o contrato para outro fazer 100%). Porém, autoriza plenamente a <strong>subcontratação de serviços acessórios e instrumentais</strong>. Na reforma predial, a Otto Pinturas assume a responsabilidade geral e a execução da pintura, e contrata fornecedores especializados locais para serviços satélites.
                    </p>
                </div>
            </div>

            <!-- Bloco 2: Mapa de Serviços para Subcontratação Inteligente -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #f1f5f9; color: #0f172a;">
                    <span>2. Serviços que a Otto Pode Subcontratar Legalmente Sem Ter Máquinas Próprias</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="grid-3" style="gap: 6px;">
                        <div style="background: #f5f3ff; border: 1px solid #c4b5fd; border-radius: 4px; padding: 5px;">
                            <strong style="color: #6d28d9; font-size: 7.2px; text-transform: uppercase;">Andaimes & Balancins</strong>
                            <p style="font-size: 6.8px; color: #4c1d95; margin: 2px 0 0 0; line-height: 1.3;">Locação com montagem e desmontagem inclusa por empresa com ART de montagem mecânica (NR-18/NR-35).</p>
                        </div>
                        <div style="background: #f5f3ff; border: 1px solid #c4b5fd; border-radius: 4px; padding: 5px;">
                            <strong style="color: #6d28d9; font-size: 7.2px; text-transform: uppercase;">Lavagem & Hidrojateamento</strong>
                            <p style="font-size: 6.8px; color: #4c1d95; margin: 2px 0 0 0; line-height: 1.3;">Limpeza de fachada e remoção de fuligem/pastilhas com caminhão-pipa e bombas industriais terceirizadas.</p>
                        </div>
                        <div style="background: #f5f3ff; border: 1px solid #c4b5fd; border-radius: 4px; padding: 5px;">
                            <strong style="color: #6d28d9; font-size: 7.2px; text-transform: uppercase;">Pequenos Reparos de Alvenaria</strong>
                            <p style="font-size: 6.8px; color: #4c1d95; margin: 2px 0 0 0; line-height: 1.3;">Tratamento de trincas estruturais leves, recomposição de argamassa e vedação de caixilhos com equipe local.</p>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Bloco 3: Blindagem Trabalhista e Contratual da Subcontratação -->
            <div class="card-bordered">
                <div class="card-header" style="background: #4c1d95; color: #ffffff;">
                    <span>3. Regras de Blindagem Trabalhista contra Responsabilidade Subsidiária (Súmula 331 TST)</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="step-item">
                        <div class="step-num" style="background: #7c3aed;">1</div>
                        <div><strong>Comunicação Formal ao Fiscal do Contrato:</strong> Enviar ofício com dados do CNPJ, certidões negativas fiscais e trabalhistas (CND e CNDT) da empresa parceira subcontratada.</div>
                    </div>
                    <div class="step-item">
                        <div class="step-num" style="background: #7c3aed;">2</div>
                        <div><strong>Retenção Condicionada à Folha de Pagamento:</strong> A Otto só libera o pagamento da medição do subcontratado após ele apresentar os comprovantes de entrega de EPIs, folha de ponto e guias de recolhimento de FGTS/INSS dos operários dele.</div>
                    </div>
                    <div class="step-item">
                        <div class="step-num" style="background: #7c3aed;">3</div>
                        <div><strong>Margem Líquida Concentrada:</strong> A margem bruta da pintura (onde a Otto tem know-how e velocidade) fica intacta na sua mão, enquanto o custo pesado de maquinário e logística é repassado ao subcontratado.</div>
                    </div>
                </div>
            </div>
        </div>

        <div style="border-top: 1px solid #cbd5e1; padding-top: 4px; display: flex; justify-content: space-between; font-size: 7px; color: #64748b;">
            <span>Otto Pinturas • Prospect-On Bidding Intelligence PRO</span>
            <span>Folha 5 de 9 — Alavancagem por Subcontratação</span>
            <span>Lei 14.133/21 Art. 122 • Gestão Sem Ativos Pesados</span>
        </div>
    </div>
    """

    # ══════════════════════════════════════════════════════════════════
    # PÁGINA 6: BENEFÍCIOS DA LEI COMPLEMENTAR 123/2006 (ME/EPP)
    # ══════════════════════════════════════════════════════════════════
    folha_6_html = f"""
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    <h1 class="header-title">OTTO PINTURAS — MANUAL TÁTICO DE LICITAÇÕES PREDIAIS</h1>
                    <div class="header-sub">FOLHA 6/9: DOMINÂNCIA NO PREGÃO ELETRÔNICO — BENEFÍCIOS DA LEI COMPLEMENTAR 123/2006</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Arma Estratégica #06</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace; color: #0891b2;">LC 123/06 & ART. 4º LEI 14.133</div>
                </div>
            </div>

            <div style="display: flex; justify-content: space-between; align-items: center; background: #164e63; color: #ffffff; padding: 5px 8px; border-radius: 4px; margin-bottom: 6px;">
                <span class="tatico-badge" style="border-color: #22d3ee; color: #a5f3fc;">🎯 Preferência Legal Obrigatória</span>
                <span style="font-size: 7.5px; color: #cffafe;">Vença grandes construtoras com a regra do empate ficto</span>
                <span class="tag-carta" style="background: #ffffff; color: #155e75;">Margem de 5% a 10%</span>
            </div>

            <!-- Bloco 1: Os 4 Superpoderes da ME/EPP no Pregão -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #f1f5f9; color: #0f172a;">
                    <span>1. Os 4 Superpoderes Jurídicos da ME / EPP no Pregão Eletrônico</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="grid-2" style="gap: 6px;">
                        <div style="background: #ecfeff; border: 1px solid #a5f3fc; border-radius: 4px; padding: 5px;">
                            <strong style="color: #0e7490; font-size: 7.2px; text-transform: uppercase;">1. Empate Ficto (A Vantagem Decisiva)</strong>
                            <p style="font-size: 6.8px; color: #155e75; margin: 2px 0 0 0; line-height: 1.35;">No pregão eletrônico, se uma grande empresa ficar em 1º lugar e a Otto Pinturas (ME/EPP) der um lance até <strong>5% superior</strong> (ou 10% na concorrência), a lei considera EMPATE! O sistema convoca a Otto para cobrir o menor valor com R$ 0,01 a menos e ganhar o contrato.</p>
                        </div>
                        <div style="background: #ecfeff; border: 1px solid #a5f3fc; border-radius: 4px; padding: 5px;">
                            <strong style="color: #0e7490; font-size: 7.2px; text-transform: uppercase;">2. Lotes Exclusivos até R$ 80.000,00</strong>
                            <p style="font-size: 6.8px; color: #155e75; margin: 2px 0 0 0; line-height: 1.35;">O Art. 48, I da LC 123 obriga o órgão a destinar itens ou lotes de até R$ 80 mil exclusivamente para MEs e EPPs. Grandes concorrentes são barrados automaticamente pelo sistema.</p>
                        </div>
                        <div style="background: #ecfeff; border: 1px solid #a5f3fc; border-radius: 4px; padding: 5px;">
                            <strong style="color: #0e7490; font-size: 7.2px; text-transform: uppercase;">3. Cota Reservada de até 25%</strong>
                            <p style="font-size: 6.8px; color: #155e75; margin: 2px 0 0 0; line-height: 1.35;">Em licitações de grande vulto, até 25% do objeto total pode ser separado em cota reservada onde apenas MEs e EPPs disputam entre si.</p>
                        </div>
                        <div style="background: #ecfeff; border: 1px solid #a5f3fc; border-radius: 4px; padding: 5px;">
                            <strong style="color: #0e7490; font-size: 7.2px; text-transform: uppercase;">4. Regularização Fiscal Tardia (5 Dias)</strong>
                            <p style="font-size: 6.8px; color: #155e75; margin: 2px 0 0 0; line-height: 1.35;">Se uma CND (Municipal, Estadual ou FGTS) apresentar restrição ou vencimento no momento da abertura, a ME/EPP NÃO pode ser inabilitada. Tem <strong>5 dias úteis</strong> (prorrogáveis) para regularizar.</p>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Bloco 2: Como Operar o Empate Ficto na Sala de Disputa -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #f1f5f9; color: #0f172a;">
                    <span>2. Guia de Disputa Eletrônica: Fique na Zona de 5% e Dê o Bote Final</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <p style="margin: 0 0 4px 0; font-size: 7.6px; color: #334155; line-height: 1.35;">
                        Durante o encerramento dos lances no Compras.gov.br ou BEC-SP, você não precisa se desesperar queimando margem contra grandes empresas predatórias. Basta monitorar para que o seu último lance esteja <strong>dentro da faixa de 5,00% acima do melhor lance</strong>. Ao fim da etapa aberta, o pregoeiro abrirá o prazo de 5 minutos exclusivo para a Otto cobrir o lance da 1ª colocada.
                    </p>
                </div>
            </div>

            <!-- Bloco 3: Modelo de Declaração de Enquadramento ME/EPP -->
            <div class="card-bordered">
                <div class="card-header" style="background: #164e63; color: #ffffff;">
                    <span>3. Declaração Formal de Enquadramento ME / EPP (Anexo de Habilitação)</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="minuta-box" style="border-color: #0891b2; background: #ecfeff;">
                        <strong>DECLARAÇÃO DE ENQUADRAMENTO COMO MICROEMPRESA OU EMPRESA DE PEQUENO PORTE</strong><br>
                        "A empresa <strong>OTTO PINTURAS</strong>, inscrita no CNPJ sob o nº [INSERIR], declara, sob as penas da lei e para os efeitos da Lei Complementar nº 123/2006 e Artigo 4º da Lei nº 14.133/2021, que cumpre todos os requisitos legais para a qualificação como <strong>Empresa de Pequeno Porte (EPP)</strong>, não se enquadrando em nenhuma das hipóteses de impedimento do § 4º do Art. 3º da referida lei, fazendo jus aos benefícios legais de preferência de contratação, desempate ficto e regularidade fiscal diferida."
                    </div>
                </div>
            </div>
        </div>

        <div style="border-top: 1px solid #cbd5e1; padding-top: 4px; display: flex; justify-content: space-between; font-size: 7px; color: #64748b;">
            <span>Otto Pinturas • Prospect-On Bidding Intelligence PRO</span>
            <span>Folha 6 de 9 — Dominância no Pregão por ME/EPP</span>
            <span>LC 123/06 Arts. 42-49 • Lei 14.133/21 Art. 4º</span>
        </div>
    </div>
    """

    # ══════════════════════════════════════════════════════════════════
    # PÁGINA 7: COMBATE A DIRECIONAMENTO DE MARCAS DE TINTAS
    # ══════════════════════════════════════════════════════════════════
    folha_7_html = f"""
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    <h1 class="header-title">OTTO PINTURAS — MANUAL TÁTICO DE LICITAÇÕES PREDIAIS</h1>
                    <div class="header-sub">FOLHA 7/9: COMBATE A DIRECIONAMENTO DE MARCAS DE TINTAS E INSUMOS</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Arma Estratégica #07</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace; color: #be123c;">ART. 41 LEI 14.133</div>
                </div>
            </div>

            <div style="display: flex; justify-content: space-between; align-items: center; background: #881337; color: #ffffff; padding: 5px 8px; border-radius: 4px; margin-bottom: 6px;">
                <span class="tatico-badge" style="border-color: #fb7185; color: #fecdd3;">⚖️ Proibição de Direcionamento Comercial</span>
                <span style="font-size: 7.5px; color: #ffe4e6;">Derrube exigências de marcas específicas ("Suvinil/Coral") e lucre mais</span>
                <span class="tag-carta" style="background: #ffffff; color: #9f1239;">Economia de 20% a 35%</span>
            </div>

            <!-- Bloco 1: A Ilegalidade de Fixar Marcas no Edital -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #f1f5f9; color: #0f172a;">
                    <span>1. O Que Diz o Artigo 41 da Lei Federal nº 14.133/2021</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="lei-box" style="border-left-color: #be123c;">
                        <em>"No processo licitatório, <strong>é vedada a indicação de marca, característica ou especificação exclusiva</strong>, salvo: I - quando for necessária a padronização do objeto decorrente de processo técnico previamente instaurado... ou II - quando for determinada por exigência de garantia de equipamento."</em>
                    </div>
                    <p style="margin: 4px 0 0 0; font-size: 7.6px; color: #334155; line-height: 1.35;">
                        É corriqueiro encontrar editais de prefeituras com termos do tipo: <em>"Tinta Acrílica Premium marca Suvinil, Coral ou similar"</em> e, na fase de proposta, o fiscal rejeitar marcas equivalentes. Essa conduta é expressamente ilegal segundo as <strong>Súmulas 29 do TCESP e Acórdão 1.521/2016 do TCU</strong>.
                    </p>
                </div>
            </div>

            <!-- Bloco 2: O Padrão ABRAFATI / PSQ de Tintas e a Oportunidade de Lucro -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #f1f5f9; color: #0f172a;">
                    <span>2. O Padrão de Qualidade PSQ / ABNT e Como Reduzir Custos Mantendo a Excelência</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div style="background: #fff1f2; border: 1px solid #fecdd3; border-radius: 4px; padding: 6px; font-size: 7.5px; line-height: 1.35;">
                        • <strong>O Padrão Técnico Legal:</strong> Tintas imobiliárias devem atender às normas <strong>ABNT NBR 11702</strong> (especificação) e <strong>NBR 15079</strong> (tintas látex e acrílicas para edificações) atestadas pelo <strong>PSQ (Programa Setorial da Qualidade da ABRAFATI)</strong>.<br>
                        • <strong>Marcas Profissionais Certificadas:</strong> Marcas como <em>Sherwin-Williams, Dacar, Eucatex, Iquine, Killing e Anjo Tintas</em> possuem certificado PSQ/ABRAFATI idêntico ao de Suvinil e Coral, porém custam de <strong>20% a 35% mais barato no fornecimento direto de fábrica / atacado</strong>.<br>
                        • <strong>Ganho da Otto:</strong> Cotando tintas com laudo técnico PSQ você reduz seu custo direto de insumos e amplia a margem líquida da obra sem violar nenhuma especificação.
                    </div>
                </div>
            </div>

            <!-- Bloco 3: Minuta de Impugnação contra Exigência Restritiva de Marca -->
            <div class="card-bordered">
                <div class="card-header" style="background: #881337; color: #ffffff;">
                    <span>3. Minuta de Impugnação de Marca Dirigida no Termo de Referência</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="minuta-box" style="border-color: #be123c; background: #fff1f2;">
                        <strong>PEDIDO DE ESCLARECIMENTO — ACEITAÇÃO DE PRODUTOS EQUIVALENTES CERTIFICADOS PSQ/ABRAFATI</strong><br>
                        "A licitante vem solicitar a confirmação expressa de que serão aceitas marcas de tintas acrílicas, esmaltes sintéticos e fundos preparadores que atendam às especificações das normas <strong>ABNT NBR 11702 e NBR 15079</strong> e que possuam qualificação pelo <strong>Programa Setorial da Qualidade (PSQ/ABRAFATI)</strong>, independentemente da menção exemplificativa a marcas comerciais constantes do memorial. A indicação de marcas sem processo formal prévio de padronização é vedada pelo <strong>Artigo 41, inciso I da Lei nº 14.133/2021</strong> e pela Súmula nº 29 do Tribunal de Contas de São Paulo, sendo imperativa a aceitação de materiais com desempenho técnico equivalente comprovado por laudo."
                    </div>
                </div>
            </div>
        </div>

        <div style="border-top: 1px solid #cbd5e1; padding-top: 4px; display: flex; justify-content: space-between; font-size: 7px; color: #64748b;">
            <span>Otto Pinturas • Prospect-On Bidding Intelligence PRO</span>
            <span>Folha 7 de 9 — Combate a Direcionamento de Marcas</span>
            <span>Lei 14.133/21 Art. 41 • ABNT NBR 11702/15079 PSQ</span>
        </div>
    </div>
    """

    # ══════════════════════════════════════════════════════════════════
    # PÁGINA 8: ATAS DE REGISTRO DE PREÇOS (SRP) & CARONAS
    # ══════════════════════════════════════════════════════════════════
    folha_8_html = f"""
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    <h1 class="header-title">OTTO PINTURAS — MANUAL TÁTICO DE LICITAÇÕES PREDIAIS</h1>
                    <div class="header-sub">FOLHA 8/9: MULTIPLICAÇÃO DE FATURAMENTO — SISTEMA DE REGISTRO DE PREÇOS & CARONAS</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Arma Estratégica #08</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace; color: #0284c7;">ARTS. 82-86 LEI 14.133</div>
                </div>
            </div>

            <div style="display: flex; justify-content: space-between; align-items: center; background: #0c4a6e; color: #ffffff; padding: 5px 8px; border-radius: 4px; margin-bottom: 6px;">
                <span class="tatico-badge" style="border-color: #38bdf8; color: #7dd3fc;">🚀 Efeito Multiplicador de Receita</span>
                <span style="font-size: 7.5px; color: #bae6fd;">Transforme uma licitação vencida de R$ 300k em R$ 900k sem nova disputa</span>
                <span class="tag-carta" style="background: #ffffff; color: #0369a1;">Adesão Autorizada</span>
            </div>

            <!-- Bloco 1: O Que é o SRP e a Adesão (Carona) -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #f1f5f9; color: #0f172a;">
                    <span>1. Como Funciona a Ata de Registro de Preços e a Carona (Art. 86 Lei 14.133/21)</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="lei-box" style="border-left-color: #0284c7;">
                        <strong>• Sistema de Registro de Preços (SRP - Art. 82):</strong> É a licitação onde a administração registra o seu preço por m² de pintura para contratações futuras durante a vigência de até 1 ano (renovável por mais 1 ano).<br>
                        <strong>• A "Carona" (Adesão de Órgão Não Participante - Art. 86):</strong> Qualquer outro órgão público (uma prefeitura vizinha, câmara de vereadores ou autarquia que não participou do certame original) pode solicitar a <strong>adesão à sua Ata de Registro de Preços</strong> sem precisar abrir uma nova licitação!
                    </div>
                    <div class="grid-2" style="gap: 6px; margin-top: 5px; font-size: 7.5px;">
                        <div style="background: #f0f9ff; border: 1px solid #bae6fd; border-radius: 4px; padding: 5px;">
                            <strong style="color: #0369a1;">Limite por Órgão Carona:</strong> Até <strong>50%</strong> do quantitativo dos itens da Ata original registrado.
                        </div>
                        <div style="background: #f0f9ff; border: 1px solid #bae6fd; border-radius: 4px; padding: 5px;">
                            <strong style="color: #0369a1;">Limite Global de Caronas:</strong> Até o <strong>dobro (2x)</strong> do quantitativo total da ata para a soma de todas as adesões.
                        </div>
                    </div>
                </div>
            </div>

            <!-- Bloco 2: Como a Otto Pode Prospectar e Faturar Atas de Carona -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #f1f5f9; color: #0f172a;">
                    <span>2. O Plano de Ação Comercial: Prospecção Ativa de Caronas em Municípios Vizinhos</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="step-item">
                        <div class="step-num" style="background: #0284c7;">1</div>
                        <div><strong>Vencer Ata SRP Estratégica:</strong> Vencer um pregão SRP de pintura predial em um órgão polo (ex: IFSP, Câmara de Vereadores, Consórcio Intermunicipal ou Prefeitura Regional).</div>
                    </div>
                    <div class="step-item">
                        <div class="step-num" style="background: #0284c7;">2</div>
                        <div><strong>Prospecção de Secretarias Carentes de Reforma:</strong> Identificar prefeituras e secretarias vizinhas que necessitam pintar escolas ou postos de saúde com urgência antes do fim do ano fiscal.</div>
                    </div>
                    <div class="step-item">
                        <div class="step-num" style="background: #0284c7;">3</div>
                        <div><strong>Apresentação da Ata Pronta:</strong> Apresentar a Ata da Otto Pinturas. O secretário de obras solicita a adesão ao órgão gerenciador em processo sumário de 5 dias, dispensando meses de burocracia licitatória e contratando a Otto imediatamente!</div>
                    </div>
                </div>
            </div>

            <!-- Bloco 3: Modelo de Ofício de Consulta para Adesão de Carona -->
            <div class="card-bordered">
                <div class="card-header" style="background: #0c4a6e; color: #ffffff;">
                    <span>3. Modelo de Manifestação de Aceite de Adesão à Ata (Para Enviar ao Órgão Interessado)</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="minuta-box" style="border-color: #0284c7; background: #f0f9ff;">
                        <strong>TERMO DE ANUÊNCIA DE ADESÃO À ATA DE REGISTRO DE PREÇOS (CARONA)</strong><br>
                        "A empresa <strong>OTTO PINTURAS</strong>, detentora da <strong>Ata de Registro de Preços nº [INSERIR]</strong> decorrente do Pregão Eletrônico nº [INSERIR], manifesta sua <strong>plena e irrestrita anuência</strong> para a utilização de sua Ata pela [NOME DO ÓRGÃO CARONA INTERESSADO], referente ao objeto de serviços comuns de pintura predial, no quantitativo de [QUANTIDADE EM M²], pelo mesmo valor unitário registrado. Declaramos que o atendimento ao referido órgão aderente não prejudica os compromissos contratuais assumidos perante o órgão gerenciador, estando em estrita conformidade com o <strong>Artigo 86 da Lei Federal nº 14.133/2021</strong>."
                    </div>
                </div>
            </div>
        </div>

        <div style="border-top: 1px solid #cbd5e1; padding-top: 4px; display: flex; justify-content: space-between; font-size: 7px; color: #64748b;">
            <span>Otto Pinturas • Prospect-On Bidding Intelligence PRO</span>
            <span>Folha 8 de 9 — Multiplicação por Atas de Registro de Preços</span>
            <span>Lei 14.133/21 Arts. 82-86 • Adesões Oficiais (Caronas)</span>
        </div>
    </div>
    """


    folha_9_html = f"""

    <div class="a4-page">
        <div>
            <div class="header-border" style="border-bottom: 2px solid #4338ca;">
                <div>
                    <h1 class="header-title" style="color: #312e81;">BASE FORTE — MANUAL TÁTICO DE LICITAÇÕES & FORNECIMENTO</h1>
                    <div class="header-sub" style="color: #4338ca;">FOLHA 9/9: DECODIFICAÇÃO QUÍMICA DE TINTAS — DEFESA TÉCNICA CONTRA DIRECIONAMENTO CAMUFLADO</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Arma Estratégica #09</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace; color: #4338ca;">ARTS. 41 E 42 LEI 14.133</div>
                </div>
            </div>

            <div style="display: flex; justify-content: space-between; align-items: center; background: #312e81; color: #ffffff; padding: 5px 8px; border-radius: 4px; margin-bottom: 6px;">
                <span class="tatico-badge" style="border-color: #818cf8; color: #c7d2fe;">🧪 Blindagem Química & Similaridade</span>
                <span style="font-size: 7.5px; color: #e0e7ff;">Como vencer a barreira da "marca oculta" em editais de materiais e tintas</span>
                <span class="tag-carta" style="background: #ffffff; color: #312e81; font-weight: 800; font-size: 7.5px; padding: 2px 6px; border-radius: 3px;">Art. 42, § 1º Lei 14.133</span>
            </div>

            <!-- Bloco 1: A Armadilha da Especificação Química Restritiva -->
            <div class="card-bordered" style="margin-bottom: 5px; border-left: 3px solid #4338ca;">
                <div class="card-header" style="background: #e0e7ff; color: #312e81; font-weight: bold; font-size: 8px; padding: 3px 6px;">
                    <span>1. Como os Órgãos Camuflam Marcas Copiando a Composição Química (Caso Real: USP Medicina PE 23/2026)</span>
                </div>
                <div class="card-body" style="padding: 5px 7px;">
                    <div style="font-size: 7.2px; color: #334155; line-height: 1.35; margin-bottom: 4px;">
                        Como o <strong>Art. 41 da Lei 14.133/21</strong> proíbe indicar marcas comerciais (como <em>Suvinil, Coral, Sherwin-Williams ou Vedacit</em>), órgãos licitantes frequentemente copiam parâmetros microscópicos da <strong>Ficha Técnica / FISPQ</strong> da marca preferida para restringir a concorrência. Abaixo, a decodificação dos parâmetros químicos exigidos:
                    </div>
                    <table style="width: 100%; border-collapse: collapse; font-size: 6.8px; margin-bottom: 3px;">
                        <thead>
                            <tr style="background: #312e81; color: #ffffff;">
                                <th style="padding: 3px; border: 0.5px solid #cbd5e1; text-align: left;">Insumo / Categoria</th>
                                <th style="padding: 3px; border: 0.5px solid #cbd5e1; text-align: left;">Composição Química Exigida no Edital</th>
                                <th style="padding: 3px; border: 0.5px solid #cbd5e1; text-align: left;">Parâmetros Físico-Químicos de Controle</th>
                                <th style="padding: 3px; border: 0.5px solid #cbd5e1; text-align: left;">Norma ABNT & Marca Equivalente</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr style="background: #f8fafc;">
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1; font-weight: bold;">Aguarrás Mineral (900ml)</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">Mistura de hidrocarbonetos alifáticos e aromáticos do petróleo.</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">Densidade: 0,76 a 0,80 g/cm³ • Destilação: 140°C a 200°C.</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">Solvente desengraxante padrão universal (Itaquá, Anjo, Natrielli).</td>
                            </tr>
                            <tr>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1; font-weight: bold;">Selante PU-40 (400g)</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">Adesivo monocomponente à base de poliuretano ou polímero híbrido MS.</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">Densidade ~1,52 g/cm³ • Alongamento > 200% • Shore A 40.</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">ISO 11600 (Tekbond, Unipega, Quartzolit, Henkel).</td>
                            </tr>
                            <tr style="background: #f8fafc;">
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1; font-weight: bold;">Impermeabilizante Emborrachado</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">Emulsão acrílica elastomérica pura (ou asfáltica elastomérica preta).</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">VOC ≤ 14 g/L • pH 8-12 • Aderência mín. 0,5 MPa (Método B).</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">ABNT NBR 9.685 (Bautech, Vedacit, Viapol, Mactra).</td>
                            </tr>
                            <tr>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1; font-weight: bold;">Neutralizador Ferrugem (1L)</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">Solução aquosa de ácido fosfórico e tensoativos não iônicos.</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">pH 1,0 a 4,0 • Ponto ebulição 78°C • Fosfatização Fe2O3.</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">Converte ferrugem em fosfato negro (TF7, Quimatic, Armatec).</td>
                            </tr>
                            <tr style="background: #f8fafc;">
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1; font-weight: bold;">Massa Acrílica & PVA (25kg)</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">Copolímero acrílico estirenado (Ext.) vs Homopolímero PVA (Int.).</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">Densidade: 1,65 a 1,73 g/cm³ • Sólidos mín. 70% • Biocidas.</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">ABNT NBR 11.702 tipo 4.7.1 e 4.7.2 (Qualquer marca ABRAFATI).</td>
                            </tr>
                            <tr>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1; font-weight: bold;">Tinta Epóxi Base Água (3,6L)</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">Resina epóxi emulsão aquosa modificada monocomponente hospitalar.</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">Sólidos vol. 33-37% • Viscosidade 90-100 KU • VOC 51-91 g/L.</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">ABNT NBR 11.702 tipo 4.2.3.2 (Novacor Epóxi, Coral Wandepoxy).</td>
                            </tr>
                            <tr style="background: #f8fafc;">
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1; font-weight: bold;">Esmaltes Sintéticos (3,6L)</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">Resina alquídica poliéster curta a base de óleos vegetais e solventes.</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">Sólidos vol. 45-48% • Viscosidade 74-82 KU • Ponto fulgor 37°C.</td>
                                <td style="padding: 2.5px; border: 0.5px solid #cbd5e1;">ABNT NBR 11.702 tipo 4.2.11 (Qualquer marca Premium/Standard).</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>

            <!-- Bloco 2: A Tese Jurídica da Equivalência Técnica e Faixas da ABNT -->
            <div class="card-bordered" style="margin-bottom: 5px; border-left: 3px solid #0284c7;">
                <div class="card-header" style="background: #f0f9ff; color: #0369a1; font-weight: bold; font-size: 8px; padding: 3px 6px;">
                    <span>2. A Tese da Equivalência Funcional: Por Que o Pregoeiro Não Pode Desclassificar por Variação Físico-Química</span>
                </div>
                <div class="card-body" style="padding: 5px 7px;">
                    <div class="lei-box" style="margin: 0 0 4px 0; border-left-color: #0284c7; padding: 4px 6px; font-size: 7.2px;">
                        <strong>• Artigo 42, § 1º da Lei 14.133/21:</strong> O edital é obrigado a aceitar produto <strong>SIMILAR OU DE QUALIDADE EQUIVALENTE</strong>. A Administração não pode impor tolerâncias matemáticas estritas que pertençam exclusivamente ao processo fabril de uma marca específica.<br>
                        <strong>• Súmula 29 do TCU e Acórdão 2.407/2021-TCU-Plenário:</strong> "É vedada a fixação de parâmetros técnicos excessivamente detalhados que conduzam ao direcionamento velado do certame a determinadas marcas ou fabricantes."<br>
                        <strong>• O Princípio da Faixa Normativa ABNT/ABRAFATI:</strong> As normas da ABNT (NBR 11.702 e NBR 15.079) não impõem pontos fixos, mas sim <em>faixas de aceitação</em> (ex: viscosidade entre 70 e 95 KU; poder de cobertura úmida ≥ 88%). Se o produto da sua distribuidora possui laudo ABRAFATI ou Boletim Técnico atendendo a norma, ele <strong>TEM VALIDADE JURÍDICA ABSOLUTA</strong>.
                    </div>
                </div>
            </div>

            <!-- Bloco 3: Minuta de Defesa Técnica de Similaridade Química -->
            <div class="card-bordered" style="margin-bottom: 5px; border-left: 3px solid #16a34a;">
                <div class="card-header" style="background: #f0fdf4; color: #15803d; font-weight: bold; font-size: 8px; padding: 3px 6px;">
                    <span>3. Minuta de Defesa Técnica / Contra-Razão de Equivalência Química (Para Enviar com o Boletim Técnico e FISPQ)</span>
                </div>
                <div class="card-body" style="padding: 5px 7px;">
                    <div class="minuta-box" style="margin: 0; padding: 5px 7px; font-size: 6.8px; border-color: #16a34a; background: #f0fdf4;">
                        <strong>DECLARAÇÃO E COMPROVAÇÃO DE EQUIVALÊNCIA TÉCNICA E QUÍMICA DE MATERIAIS</strong><br>
                        "À [COMISSÃO DE CONTRATAÇÃO / PREGOEIRO DA FMUSP OU ÓRGÃO LICITANTE]<br>
                        A empresa <strong>BASE FORTE ENGENHARIA E PROJETOS LTDA</strong>, inscrita no CNPJ sob nº 41.698.814/0001-37, vem, perante V. Sa., nos termos do <strong>Artigo 42, § 1º da Lei Federal nº 14.133/2021</strong>, comprovar a <strong>PLENA EQUIVALÊNCIA TÉCNICA, QUÍMICA E FUNCIONAL</strong> dos materiais cotados nesta proposta comercial. Juntamos em anexo os <strong>Boletins Técnicos Oficiais</strong> e as <strong>Fichas de Informações de Segurança de Produtos Químicos (FISPQ)</strong> emitidas pelos respectivos fabricantes com Responsabilidade Técnica (CRQ), comprovando que as tintas, resinas, solventes e massas atendem integralmente às especificações da <strong>ABNT NBR 11.702</strong> e <strong>ABNT NBR 15.079</strong>. Reitera-se a jurisprudência pacífica do TCU (Súmula 29) de que pequenas variações nas grandezas instrumentais de viscosidade, densidade ou voláteis inerentes ao lote produtivo não autorizam a desclassificação da proposta mais vantajosa, estando o produto 100% apto ao fornecimento regular."
                    </div>
                </div>
            </div>

            <div style="background: #fefce8; border: 1px solid #fde047; border-radius: 4px; padding: 4px 6px; font-size: 7px; color: #854d0e;">
                <strong>⚡ CHECKLIST OPERACIONAL PARA AMANHÃ:</strong> Antes de cadastrar a proposta no sistema Compras.gov.br ou BEC, solicite ao distribuidor da Base Forte o PDF do <strong>Boletim Técnico</strong> e da <strong>FISPQ</strong> de cada marca ofertada. Havendo questionamento pelo pregoeiro, anexe este termo e os laudos técnicos no chat da sessão pública.
            </div>
        </div>

        <div style="border-top: 1px solid #cbd5e1; padding-top: 3px; margin-top: 4px; display: flex; justify-content: space-between; font-size: 6.8px; color: #64748b;">
            <span>Base Forte Engenharia • Prospect-On Bidding Intelligence PRO</span>
            <span>Folha 9 de 9 — Decodificação Química de Tintas & Similaridade</span>
            <span>Lei 14.133/21 Arts. 41-42 • ABNT NBR 11.702 e NBR 15.079</span>
        </div>
    </div>

    """

    # Monta HTML Geral

    full_html = f"""
    {head_html}
    {custom_style}
    {folha_1_html}
    {folha_2_html}
    {folha_3_html}
    {folha_4_html}
    {folha_5_html}
    {folha_6_html}
    {folha_7_html}
    {folha_8_html}
    {folha_9_html}
    </body>
    </html>
    """

    logger.info("MANUAL TÁTICO: Compilando 8 páginas A4 via Playwright Headless Chromium...")
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu"
            ]
        )
        page = browser.new_page()
        page.set_content(full_html, wait_until="networkidle")

        pdf_bytes = page.pdf(
            format="A4",
            print_background=True,
            margin={"top": "0mm", "bottom": "0mm", "left": "0mm", "right": "0mm"},
            prefer_css_page_size=True
        )
        browser.close()

    with open(pdf_path, "wb") as f:
        f.write(pdf_bytes)

    # Gravar também na pasta oficial física de oportunidades auditadas se ela existir
    try:
        if auditadas_pintura_dir.exists():
            with open(auditadas_pdf_path, "wb") as f:
                f.write(pdf_bytes)
            logger.info(f"MANUAL TÁTICO: Cópia salva com sucesso em {auditadas_pdf_path}")
    except Exception as e:
        logger.warning(f"MANUAL TÁTICO: Não foi possível salvar em {auditadas_pdf_path}: {e}")

    logger.info(f"MANUAL TÁTICO: PDF gerado com sucesso! Tamanho: {len(pdf_bytes)} bytes em '{pdf_path}'")
    return pdf_path

if __name__ == "__main__":
    generate_manual_tatico_pintura_pdf(force_regenerate=True)
