# -*- coding: utf-8 -*-
"""
Gerador do Painel Geral Executivo A4 em PDF para a BASE FORTE
Arquivo de saída: C:\\Users\\jonat\\Desktop\\Oportunidades\\Base_Forte\\PAINEL_GERAL_10_OPORTUNIDADES_BASE_FORTE.pdf
"""

import sys
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright

base_dir = Path(__file__).resolve().parent.parent
if str(base_dir) not in sys.path:
    sys.path.insert(0, str(base_dir))

from src.utils.logger import logger

PDF_OUTPUT = Path(r"C:\Users\jonat\Desktop\Oportunidades\Base_Forte\PAINEL_GERAL_10_OPORTUNIDADES_BASE_FORTE.pdf")
now_brt = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%d/%m/%Y às %H:%M BRT")

html_content = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<style>
    @page {{
        size: A4 portrait;
        margin: 0;
    }}
    * {{
        box-sizing: border-box;
        -webkit-print-color-adjust: exact !important;
        print-color-adjust: exact !important;
    }}
    body {{
        margin: 0;
        padding: 0;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        background: #ffffff;
        color: #0f172a;
        font-size: 8.5px;
        line-height: 1.35;
    }}
    .a4-page {{
        width: 210mm;
        height: 297mm;
        max-height: 297mm;
        min-height: 297mm;
        padding: 10mm 13mm;
        page-break-after: always;
        break-after: page;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        position: relative;
        overflow: hidden;
        background: #ffffff;
    }}
    .header-border {{
        border-bottom: 2px solid #0f172a;
        padding-bottom: 5px;
        margin-bottom: 7px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}
    .header-title {{
        font-size: 13px;
        font-weight: 900;
        color: #020617;
        text-transform: uppercase;
        letter-spacing: -0.3px;
        margin: 0;
    }}
    .header-sub {{
        font-size: 8px;
        font-weight: 700;
        color: #475569;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin: 2px 0 0 0;
    }}
    .badge {{
        font-size: 7px;
        font-weight: 800;
        padding: 2px 6px;
        border-radius: 3px;
        text-transform: uppercase;
        display: inline-block;
    }}
    .badge-gold {{ background: #fef3c7; color: #92400e; border: 1px solid #f59e0b; }}
    .badge-blue {{ background: #eff6ff; color: #1e40af; border: 1px solid #3b82f6; }}
    .badge-green {{ background: #ecfdf5; color: #065f46; border: 1px solid #10b981; }}
    .grid-4 {{
        display: grid;
        grid-template-columns: 1fr 1fr 1fr 1fr;
        gap: 6px;
    }}
    .grid-2 {{
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 6px;
    }}
    .stat-card {{
        background: #f8fafc;
        border: 1px solid #cbd5e1;
        border-radius: 4px;
        padding: 5px;
        text-align: center;
    }}
    .card-bordered {{
        border: 1px solid #cbd5e1;
        border-radius: 5px;
        background: #ffffff;
        margin-bottom: 7px;
        overflow: hidden;
    }}
    .card-header {{
        background: #0f172a;
        color: #ffffff;
        font-size: 8px;
        font-weight: 800;
        text-transform: uppercase;
        padding: 4px 8px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}
    .card-body {{
        padding: 6px;
    }}
    .table-custom {{
        width: 100%;
        border-collapse: collapse;
        font-size: 7.8px;
    }}
    .table-custom th {{
        background: #f1f5f9;
        color: #334155;
        font-weight: 800;
        text-align: left;
        padding: 3.5px 5px;
        border-bottom: 1px solid #cbd5e1;
        font-size: 7px;
        text-transform: uppercase;
    }}
    .table-custom td {{
        padding: 3px 5px;
        border-bottom: 1px solid #e2e8f0;
    }}
    .footer-bar {{
        border-top: 1px solid #cbd5e1;
        padding-top: 5px;
        font-size: 7px;
        color: #64748b;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}
</style>
</head>
<body>

    <!-- ══════════════════════════════════════════════════════════
         FOLHA 1: PAINEL GERAL DE COMANDO & LOTE 1 (5 OBRAS)
         ══════════════════════════════════════════════════════════ -->
    <div class="a4-page">
        <div>
            <!-- Header Oficial -->
            <div class="header-border">
                <div>
                    <h1 class="header-title">PAINEL GERAL: 10 OPORTUNIDADES AUDITADAS</h1>
                    <div class="header-sub">BASE FORTE ENGENHARIA E PROJETOS LTDA (BF GROUP) • CNPJ: 66.646.535/0001-42</div>
                </div>
                <div style="text-align: right;">
                    <span class="badge badge-green">10 CERTAMES VIGENTES (SP)</span>
                    <div style="font-size: 7.5px; font-family: monospace; color: #0284c7; margin-top: 2px;">{now_brt}</div>
                </div>
            </div>

            <!-- Dados da Empresa Proponente -->
            <div style="background: #0f172a; border-radius: 4px; padding: 6px 10px; color: #ffffff; margin-bottom: 7px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <div style="font-size: 7px; color: #94a3b8; text-transform: uppercase;">Licitante Homologada</div>
                        <div style="font-size: 10px; font-weight: 900; color: #38bdf8;">BASE FORTE ENGENHARIA E PROJETOS LTDA (BF GROUP)</div>
                        <div style="font-size: 7.5px; color: #cbd5e1;">Sócio: João Victor Sanches Yarid (CPF 470.056.898-44) • EPP (LC 123/2006) • JUCESP NIRE 3528051062-3</div>
                    </div>
                    <div style="text-align: right;">
                        <div style="font-size: 7px; color: #94a3b8;">Capital em Caixa / Dívidas</div>
                        <div style="font-size: 9.5px; font-weight: 900; color: #10b981;">R$ 500.000,00 / ZERO</div>
                        <div style="font-size: 7px; color: #fbbf24;">IE CADESP: 159.645.880.119 (Ativa)</div>
                    </div>
                </div>
            </div>

            <!-- 4 Indicadores Globais -->
            <div class="grid-4" style="margin-bottom: 7px;">
                <div class="stat-card">
                    <div style="font-size: 6.5px; color: #64748b; font-weight: 800; text-transform: uppercase;">Valor Global Licitado</div>
                    <div style="font-size: 11px; font-weight: 900; color: #0f172a;">R$ 1.948.810,02</div>
                    <div style="font-size: 6px; color: #64748b;">10 Certames Oficiais</div>
                </div>
                <div class="stat-card" style="background: #fefce8; border-color: #facc15;">
                    <div style="font-size: 6.5px; color: #854d0e; font-weight: 800; text-transform: uppercase;">Lucro Mínimo Acumulado</div>
                    <div style="font-size: 11px; font-weight: 900; color: #854d0e;">+ R$ 246.950,00</div>
                    <div style="font-size: 6px; color: #a16207;">Cenário Concorrência Firme</div>
                </div>
                <div class="stat-card" style="background: #eff6ff; border-color: #60a5fa;">
                    <div style="font-size: 6.5px; color: #1e40af; font-weight: 800; text-transform: uppercase;">Lucro Médio Alvo</div>
                    <div style="font-size: 11px; font-weight: 900; color: #1d4ed8;">+ R$ 415.800,00</div>
                    <div style="font-size: 6px; color: #2563eb;">Lance Estratégico Meta</div>
                </div>
                <div class="stat-card" style="background: #ecfdf5; border-color: #34d399;">
                    <div style="font-size: 6.5px; color: #065f46; font-weight: 800; text-transform: uppercase;">Lucro Máximo Acumulado</div>
                    <div style="font-size: 11px; font-weight: 900; color: #047857;">+ R$ 688.040,00</div>
                    <div style="font-size: 6px; color: #059669;">Cenário Otimista / Teto</div>
                </div>
            </div>

            <!-- Tabela Obras -->
            <div class="card-bordered">
                <div class="card-header" style="background: #1e3a8a;">
                    <span>LOTE 1: 5 OBRAS DE PINTURA PREDIAL (CAPACIDADE ATÉ 700M² / DISPENSAS ART. 75)</span>
                    <span>ATENDE COM ATESTADO DE 350M²</span>
                </div>
                <div class="card-body" style="padding: 0;">
                    <table class="table-custom">
                        <thead>
                            <tr>
                                <th style="width: 5%; text-align: center;">#</th>
                                <th style="width: 25%;">Órgão / Município</th>
                                <th style="width: 13%;">Valor Teto</th>
                                <th style="width: 14%;">Disputa (Prazo)</th>
                                <th style="width: 14%;">🟡 Lucro Mínimo</th>
                                <th style="width: 14%;">🔵 Lucro Médio</th>
                                <th style="width: 15%;">🟢 Lucro Máximo</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td style="text-align: center; font-weight: 800; color: #0284c7;">01</td>
                                <td><b>PMSP Subpref. Aricanduva</b><br><span style="font-size: 6.8px; color: #64748b;">São Paulo (Capital / ZL)</span></td>
                                <td>R$ 18.122,64</td>
                                <td><b>20/11 10:00</b><br><span class="badge badge-green" style="font-size: 6px; padding: 1px 4px;">4 DIAS</span></td>
                                <td style="color: #854d0e; font-weight: 700;">R$ 2.500,00 (18,0%)</td>
                                <td style="color: #1d4ed8; font-weight: 800;">R$ 4.200,00 (27,3%)</td>
                                <td style="color: #047857; font-weight: 800;">R$ 6.700,00 (37,6%)</td>
                            </tr>
                            <tr>
                                <td style="text-align: center; font-weight: 800; color: #0284c7;">02</td>
                                <td><b>Prefeitura de Pradópolis</b><br><span style="font-size: 6.8px; color: #64748b;">Pradópolis / SP</span></td>
                                <td>R$ 361.955,51</td>
                                <td><b>21/11 09:00</b><br><span class="badge badge-green" style="font-size: 6px; padding: 1px 4px;">5 DIAS</span></td>
                                <td style="color: #854d0e; font-weight: 700;">R$ 47.000,00 (17,1%)</td>
                                <td style="color: #1d4ed8; font-weight: 800;">R$ 78.000,00 (26,2%)</td>
                                <td style="color: #047857; font-weight: 800;">R$ 130.000,00 (37,7%)</td>
                            </tr>
                            <tr>
                                <td style="text-align: center; font-weight: 800; color: #0284c7;">03</td>
                                <td><b>Câmara Rio Grande da Serra</b><br><span style="font-size: 6.8px; color: #0284c7; font-weight: 700;">Exato Fit: Pede 326m², temos 350m²</span></td>
                                <td>R$ 276.182,77</td>
                                <td><b>24/11 09:00</b><br><span class="badge badge-green" style="font-size: 6px; padding: 1px 4px;">8 DIAS</span></td>
                                <td style="color: #854d0e; font-weight: 700;">R$ 39.000,00 (18,1%)</td>
                                <td style="color: #1d4ed8; font-weight: 800;">R$ 65.000,00 (27,7%)</td>
                                <td style="color: #047857; font-weight: 800;">R$ 94.000,00 (35,9%)</td>
                            </tr>
                            <tr>
                                <td style="text-align: center; font-weight: 800; color: #0284c7;">04</td>
                                <td><b>Prefeitura de Colina</b><br><span style="font-size: 6.8px; color: #64748b;">Colina / SP (Lote ME/EPP)</span></td>
                                <td>R$ 100.000,00</td>
                                <td><b>25/11 09:00</b><br><span class="badge badge-green" style="font-size: 6px; padding: 1px 4px;">9 DIAS</span></td>
                                <td style="color: #854d0e; font-weight: 700;">R$ 14.000,00 (17,9%)</td>
                                <td style="color: #1d4ed8; font-weight: 800;">R$ 23.500,00 (27,8%)</td>
                                <td style="color: #047857; font-weight: 800;">R$ 36.000,00 (37,9%)</td>
                            </tr>
                            <tr>
                                <td style="text-align: center; font-weight: 800; color: #0284c7;">05</td>
                                <td><b>UNESP Câmpus Sorocaba</b><br><span style="font-size: 6.8px; color: #64748b;">Sorocaba / SP</span></td>
                                <td>R$ 132.485,10</td>
                                <td><b>28/11 09:00</b><br><span class="badge badge-green" style="font-size: 6px; padding: 1px 4px;">12 DIAS</span></td>
                                <td style="color: #854d0e; font-weight: 700;">R$ 18.000,00 (17,5%)</td>
                                <td style="color: #1d4ed8; font-weight: 800;">R$ 30.000,00 (26,8%)</td>
                                <td style="color: #047857; font-weight: 800;">R$ 45.800,00 (36,4%)</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>

            <!-- Resumo Tático de Obras -->
            <div style="background: #f8fafc; border-left: 3px solid #1e3a8a; padding: 5px 8px; font-size: 7.5px;">
                <b>🛡️ Amparo Operacional para as 5 Obras:</b> Todas as 5 obras dispensam inscrição no CREA / Responsabilidade Técnica com base no <b>STJ REsp 1.722.957/SP</b> (serviços comuns de pintura). A vistoria presencial é dispensada com base no Art. 67, § 2º da Lei 14.133/21 e Súmula 247 TCU, sendo apresentada a Declaração de Pleno Conhecimento Local.
            </div>
        </div>

        <div class="footer-bar">
            <span>Prospecton 5.0.0-PRO • Motor Obscura & Laya Sovereign Auditor</span>
            <span>Folha 1 de 2 • Painel Consolidado Base Forte</span>
            <span>Documento Oficial de Inteligência</span>
        </div>
    </div>

    <!-- ══════════════════════════════════════════════════════════
         FOLHA 2: LOTE 2 (5 MATERIAIS) & CHECKLIST TEMOS vs FALTA
         ══════════════════════════════════════════════════════════ -->
    <div class="a4-page">
        <div>
            <!-- Header Oficial -->
            <div class="header-border">
                <div>
                    <h1 class="header-title">LOTE 2 (MATERIAIS) & MATRIZ TEMOS vs FALTA</h1>
                    <div class="header-sub">FORNECIMENTOS MERCANTIS E CHECKLIST OPERACIONAL DE HABILITAÇÃO</div>
                </div>
                <div style="text-align: right;">
                    <span class="badge badge-gold">VENDA COM MARGEM GARANTIDA</span>
                </div>
            </div>

            <!-- Tabela Materiais -->
            <div class="card-bordered" style="margin-bottom: 7px;">
                <div class="card-header" style="background: #b45309;">
                    <span>LOTE 2: 5 FORNECIMENTOS DE MATERIAIS (CNAE 47.44-0-99 + IE CADESP 159.645.880.119)</span>
                    <span>SEM EXIGÊNCIA DE ACERVO</span>
                </div>
                <div class="card-body" style="padding: 0;">
                    <table class="table-custom">
                        <thead>
                            <tr>
                                <th style="width: 5%; text-align: center;">#</th>
                                <th style="width: 25%;">Órgão / Município</th>
                                <th style="width: 13%;">Valor Teto</th>
                                <th style="width: 14%;">Disputa (Prazo)</th>
                                <th style="width: 14%;">🟡 Lucro Mínimo</th>
                                <th style="width: 14%;">🔵 Lucro Médio</th>
                                <th style="width: 15%;">🟢 Lucro Máximo</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td style="text-align: center; font-weight: 800; color: #b45309;">06</td>
                                <td><b>Pref. Porto Ferreira</b><br><span style="font-size: 6.8px; color: #64748b;">Porto Ferreira / SP</span></td>
                                <td>R$ 4.770,00</td>
                                <td><b>25/11 09:00</b><br><span class="badge badge-green" style="font-size: 6px; padding: 1px 4px;">9 DIAS</span></td>
                                <td style="color: #854d0e; font-weight: 700;">R$ 700,00 (19,2%)</td>
                                <td style="color: #1d4ed8; font-weight: 800;">R$ 1.100,00 (27,8%)</td>
                                <td style="color: #047857; font-weight: 800;">R$ 1.700,00 (37,8%)</td>
                            </tr>
                            <tr>
                                <td style="text-align: center; font-weight: 800; color: #b45309;">07</td>
                                <td><b>Pref. Lençóis Paulista</b><br><span style="font-size: 6.8px; color: #64748b;">Lençóis Paulista / SP</span></td>
                                <td>R$ 1.738,00</td>
                                <td><b>25/11 14:00</b><br><span class="badge badge-green" style="font-size: 6px; padding: 1px 4px;">9 DIAS</span></td>
                                <td style="color: #854d0e; font-weight: 700;">R$ 270,00 (20,0%)</td>
                                <td style="color: #1d4ed8; font-weight: 800;">R$ 400,00 (28,2%)</td>
                                <td style="color: #047857; font-weight: 800;">R$ 670,00 (40,6%)</td>
                            </tr>
                            <tr>
                                <td style="text-align: center; font-weight: 800; color: #b45309;">08</td>
                                <td><b>CODESAN Sta Cruz Rio Pardo</b><br><span style="font-size: 6.8px; color: #64748b;">Santa Cruz do Rio Pardo / SP</span></td>
                                <td>R$ 3.070,02</td>
                                <td><b>27/11 09:00</b><br><span class="badge badge-green" style="font-size: 6px; padding: 1px 4px;">11 DIAS</span></td>
                                <td style="color: #854d0e; font-weight: 700;">R$ 480,00 (20,2%)</td>
                                <td style="color: #1d4ed8; font-weight: 800;">R$ 700,00 (28,0%)</td>
                                <td style="color: #047857; font-weight: 800;">R$ 1.170,00 (40,1%)</td>
                            </tr>
                            <tr>
                                <td style="text-align: center; font-weight: 800; color: #b45309;">09</td>
                                <td><b>SAP-SP Penitenc. Marília</b><br><span style="font-size: 6.8px; color: #64748b;">Marília / SP (BEC-SP)</span></td>
                                <td>R$ 35.999,50</td>
                                <td><b>28/11 09:00</b><br><span class="badge badge-green" style="font-size: 6px; padding: 1px 4px;">12 DIAS</span></td>
                                <td style="color: #854d0e; font-weight: 700;">R$ 5.000,00 (18,0%)</td>
                                <td style="color: #1d4ed8; font-weight: 800;">R$ 7.900,00 (26,5%)</td>
                                <td style="color: #047857; font-weight: 800;">R$ 13.000,00 (38,0%)</td>
                            </tr>
                            <tr>
                                <td style="text-align: center; font-weight: 800; color: #b45309;">10</td>
                                <td><b>Prefeitura de Osasco</b><br><span style="font-size: 6.8px; color: #64748b;">Osasco / SP (Ata SRP Cota EPP)</span></td>
                                <td>R$ 1.054.494,38</td>
                                <td><b>29/11 09:00</b><br><span class="badge badge-green" style="font-size: 6px; padding: 1px 4px;">13 DIAS</span></td>
                                <td style="color: #854d0e; font-weight: 700;">R$ 120.000,00 (17,6%)</td>
                                <td style="color: #1d4ed8; font-weight: 800;">R$ 205.000,00 (26,3%)</td>
                                <td style="color: #047857; font-weight: 800;">R$ 359.000,00 (37,8%)</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>

            <!-- Matriz Comparativa: Temos vs Falta -->
            <div class="grid-2" style="margin-bottom: 7px;">
                <!-- O que Temos -->
                <div class="card-bordered" style="margin-bottom: 0;">
                    <div class="card-header" style="background: #065f46;">
                        <span>✅ O QUE A BASE FORTE JÁ TEM (PRONTO)</span>
                    </div>
                    <div class="card-body" style="font-size: 7.5px;">
                        • <b>Contrato Social JUCESP:</b> NIRE 3528051062-3 regular.<br>
                        • <b>Cartão CNPJ RFB:</b> 66.646.535/0001-42 (EPP ativa).<br>
                        • <b>Balanço de Abertura 2026:</b> R$ 500k em caixa, zero passivo.<br>
                        • <b>Sócio-Administrador:</b> RG/CPF e CNH de João Victor.<br>
                        • <b>Certificado Digital A1:</b> Arquivo .pfx ativo para lances.<br>
                        • <b>Atestado Técnico (Obras):</b> 350 m² Delva Metais.<br>
                        • <b>Inscrição Estadual (Materiais):</b> CADESP 159.645.880.119.
                    </div>
                </div>

                <!-- O que Falta -->
                <div class="card-bordered" style="margin-bottom: 0;">
                    <div class="card-header" style="background: #991b1b;">
                        <span>⏳ O QUE FALTA EMITIR (NA VÉSPERA)</span>
                    </div>
                    <div class="card-body" style="font-size: 7.5px;">
                        • <b>5 CNDs Gratuitas Online:</b> Federal/PGFN, CRF FGTS, CNDT Trabalhista, Estadual SP e Municipal SP (emitir 24h a 48h antes).<br>
                        • <b>Proposta de Preços:</b> Digitar no respectivo portal.<br>
                        • <b>Declaração ME/EPP:</b> Padrão da LC 123/2006.<br>
                        • <b>Declaração de Renúncia a Vistoria:</b> Substitui visitas in loco sem despesas de deslocamento.<br>
                        • <i>Benefício EPP: 5 dias úteis pós-vitória para sanar certidões.</i>
                    </div>
                </div>
            </div>

            <!-- Roteiro de Disputa & Localização dos Arquivos -->
            <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 6px; font-size: 7.5px;">
                <b>📁 Onde acessar os Dossiês e Editais Oficiais no seu Computador:</b><br>
                Cada certame possui sua pasta individual em <code>C:/Users/jonat/Desktop/Oportunidades/Base_Forte/OBRAS</code> e <code>MATERIAIS</code> contendo o <b>Manifesto Comparativo</b>, os <b>Cadernos Oficiais baixados do PNCP</b> e o <b>Dossiê Executivo A4 de 3 Páginas</b> em PDF pronto para impressão.
            </div>
        </div>

        <div class="footer-bar">
            <span>Prospecton 5.0.0-PRO • Motor Obscura & Laya Sovereign Auditor</span>
            <span>Folha 2 de 2 • Painel Consolidado Base Forte</span>
            <span>Documento Oficial de Inteligência</span>
        </div>
    </div>

</body>
</html>"""

def main():
    print("Iniciando geração do PDF do Painel Geral...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(html_content, wait_until="networkidle")
        page.pdf(
            path=str(PDF_OUTPUT),
            format="A4",
            print_background=True,
            prefer_css_page_size=True,
            margin={"top": "0mm", "bottom": "0mm", "left": "0mm", "right": "0mm"}
        )
        browser.close()
    print(f"✅ PDF do Painel Geral gerado com sucesso em: {PDF_OUTPUT} ({PDF_OUTPUT.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
