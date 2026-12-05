# -*- coding: utf-8 -*-
"""
ProspectOne — Dossiê Executivo de Habilitação & Inteligência Competitiva: BASE FORTE
Gera o Documento Oficial A4 de Qualificação Jurídica, Financeira e Operacional da Empresa.
"""

import os
import sys
from pathlib import Path

_backend_dir = Path(__file__).resolve().parent.parent.parent
if str(_backend_dir) not in sys.path:
    sys.path.insert(0, str(_backend_dir))

from zoneinfo import ZoneInfo
from datetime import datetime
from playwright.sync_api import sync_playwright
from src.utils.logger import logger

def generate_base_forte_dossie_pdf(force_regenerate: bool = False) -> Path:
    """Gera o Dossiê Executivo da Base Forte em PDF A4."""
    base_dir = Path(__file__).resolve().parent.parent.parent
    output_dir = base_dir / "data" / "edital_cache"
    output_dir.mkdir(parents=True, exist_ok=True)

    pdf_filename = "Base_Forte_Dossie_Executivo_Habilitacao.pdf"
    pdf_path = output_dir / pdf_filename

    # Cópia física na pasta da Base Forte
    pasta_base_forte = Path(r"C:\Users\jonat\Desktop\Base Forte")
    pdf_base_forte_path = pasta_base_forte / "DOSSIE_EXECUTIVO_HABILITACAO_BASE_FORTE.pdf"

    if not force_regenerate and pdf_path.exists() and pdf_path.stat().st_size > 80000:
        logger.info(f"BASE FORTE PDF: Servindo do cache ({pdf_path})")
        return pdf_path

    now_brt = datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%d/%m/%Y às %H:%M BRT")

    template_dir = Path(__file__).resolve().parent / "templates"
    head_file = template_dir / "head.html"
    if head_file.exists():
        with open(head_file, "r", encoding="utf-8") as f:
            head_html = f.read()
    else:
        head_html = "<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'></head><body>"

    full_html = f"""
    {head_html}
    <style>
        .badge-gold {{
            background: #fef3c7;
            color: #92400e;
            border: 1px solid #f59e0b;
            font-size: 7px;
            font-weight: 800;
            padding: 2px 6px;
            border-radius: 3px;
            text-transform: uppercase;
        }}
        .badge-blue {{
            background: #eff6ff;
            color: #1e40af;
            border: 1px solid #3b82f6;
            font-size: 7px;
            font-weight: 800;
            padding: 2px 6px;
            border-radius: 3px;
            text-transform: uppercase;
        }}
        .badge-green {{
            background: #ecfdf5;
            color: #065f46;
            border: 1px solid #10b981;
            font-size: 7px;
            font-weight: 800;
            padding: 2px 6px;
            border-radius: 3px;
            text-transform: uppercase;
        }}
        .stat-box {{
            background: #f8fafc;
            border: 1px solid #cbd5e1;
            border-radius: 4px;
            padding: 6px;
            text-align: center;
        }}
    </style>

    <div class="a4-page">
        <div>
            <!-- Header Oficial -->
            <div class="header-border">
                <div>
                    <h1 class="header-title">BASE FORTE ENGENHARIA E PROJETOS LTDA (BF GROUP)</h1>
                    <div class="header-sub">DOSSIÊ EXECUTIVO DE QUALIFICAÇÃO, HABILITAÇÃO & INTELIGÊNCIA COMPETITIVA</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7px; font-weight: bold; color: #64748b; text-transform: uppercase;">Emissão Oficial</div>
                    <div style="font-size: 8.5px; font-weight: bold; font-family: monospace; color: #0284c7;">{now_brt}</div>
                </div>
            </div>

            <!-- Faixa de Destaque -->
            <div style="background: #0f172a; color: #ffffff; padding: 5px 8px; border-radius: 4px; margin-bottom: 6px; display: flex; justify-content: space-between; align-items: center;">
                <span style="font-size: 8px; font-weight: bold; color: #38bdf8;">CNPJ: 66.646.535/0001-42 • Sede: São Paulo/SP</span>
                <span class="badge-gold">Porte EPP • LC 123/2006</span>
                <span class="badge-green">Capital Social: R$ 500.000,00</span>
            </div>

            <!-- Bloco 1: Identificação Cadastral & Societária -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #f1f5f9; color: #0f172a;">
                    <span>1. Qualificação Jurídica & Regularidade Cadastral (JUCESP & Receita Federal)</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.5px; line-height: 1.4;">
                    <div class="grid-2" style="gap: 8px; margin-bottom: 4px;">
                        <div>
                            <strong>Razão Social:</strong> BASE FORTE ENGENHARIA E PROJETOS LTDA<br>
                            <strong>Nome Fantasia:</strong> BF GROUP<br>
                            <strong>Data de Abertura:</strong> 06/05/2026 (JUCESP NIRE nº 3528051062-3)<br>
                            <strong>Sócio-Administrador:</strong> João Victor Sanches Yarid (CPF: 470.056.898-44)
                        </div>
                        <div>
                            <strong>Endereço:</strong> Rua Irmã Gabriela, 51, Sala 2 - Cidade Monções, São Paulo/SP<br>
                            <strong>Inscrição Estadual:</strong> 159.645.880.119 (CADESP Ativa - Simples Nacional)<br>
                            <strong>Inscrição Municipal:</strong> Ativa no Município de São Paulo<br>
                            <strong>Certificação Digital:</strong> Certificado Digital A1 ICP-Brasil Emitido e Ativo
                        </div>
                    </div>
                </div>
            </div>

            <!-- Bloco 2: Força Financeira & Balanço de Abertura 2026 -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a; color: #ffffff;">
                    <span>2. Qualificação Econômico-Financeira: O Trunfo do Balanço de Abertura 2026</span>
                    <span style="font-size: 7px; color: #34d399;">Art. 69 da Lei 14.133/2021</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <p style="margin: 0 0 5px 0; font-size: 7.5px; color: #334155; line-height: 1.35;">
                        O Balanço de Abertura 2026 da Base Forte foi devidamente chancelado por profissional de contabilidade habilitado (Contador Elton Inacio dos Santos - CRC 1SP230262/O-4), conferindo à empresa um perfil financeiro de altíssima solvência:
                    </p>
                    <div class="grid-4" style="gap: 6px; margin-bottom: 4px;">
                        <div class="stat-box">
                            <div style="font-size: 6.5px; color: #64748b; text-transform: uppercase;">Capital Social Integralizado</div>
                            <div style="font-size: 11px; font-weight: 900; color: #0f172a;">R$ 500.000,00</div>
                            <div style="font-size: 6px; color: #059669;">100% em Caixa (Numerário)</div>
                        </div>
                        <div class="stat-box">
                            <div style="font-size: 6.5px; color: #64748b; text-transform: uppercase;">Endividamento Total</div>
                            <div style="font-size: 11px; font-weight: 900; color: #059669;">0,00 (ZERO)</div>
                            <div style="font-size: 6px; color: #059669;">Passivo Circulante R$ 0,00</div>
                        </div>
                        <div class="stat-box">
                            <div style="font-size: 6.5px; color: #64748b; text-transform: uppercase;">Capital de Giro Livre</div>
                            <div style="font-size: 11px; font-weight: 900; color: #0284c7;">R$ 500.000,00</div>
                            <div style="font-size: 6px; color: #0284c7;">Ativo Circulante Líquido</div>
                        </div>
                        <div class="stat-box">
                            <div style="font-size: 6.5px; color: #64748b; text-transform: uppercase;">Poder de Fogo em Obras</div>
                            <div style="font-size: 11px; font-weight: 900; color: #7c3aed;">Até R$ 5 Milhões</div>
                            <div style="font-size: 6px; color: #7c3aed;">Regra dos 10% (Art. 69, § 4º)</div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Bloco 3: Dupla Frente Operacional (Obras de Pintura + Comércio de Materiais) -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #f1f5f9; color: #0f172a;">
                    <span>3. Autorização de Atividades (CNAEs): Obras de Engenharia & Venda de Materiais</span>
                </div>
                <div class="card-body" style="padding: 6px 8px;">
                    <div class="grid-2" style="gap: 8px;">
                        <div style="background: #eff6ff; border: 1px solid #bfdbfe; border-radius: 4px; padding: 5px;">
                            <strong style="color: #1e40af; font-size: 7.5px; text-transform: uppercase;">Frente 1: Prestação de Serviços & Obras Civis</strong>
                            <ul style="font-size: 7px; color: #1e3a8a; margin: 3px 0 0 12px; padding: 0; line-height: 1.35;">
                                <li><strong>43.30-4-04:</strong> Serviços de pintura de edifícios em geral</li>
                                <li><strong>43.30-4-01:</strong> Impermeabilização em obras de engenharia civil</li>
                                <li><strong>43.99-1-03:</strong> Obras de alvenaria e recuperação predial</li>
                                <li><strong>43.21-5-00:</strong> Instalação e manutenção elétrica</li>
                                <li><strong>71.12-0-00:</strong> Serviços de engenharia consultiva e projetos</li>
                            </ul>
                        </div>
                        <div style="background: #ecfdf5; border: 1px solid #a7f3d0; border-radius: 4px; padding: 5px;">
                            <strong style="color: #065f46; font-size: 7.5px; text-transform: uppercase;">Frente 2: Venda & Fornecimento de Materiais ⭐</strong>
                            <p style="font-size: 7px; color: #064e3b; margin: 3px 0 0 0; line-height: 1.35;">
                                <strong>CNAE 47.44-0-99:</strong> Comércio varejista de materiais de construção em geral.<br>
                                <strong>Status Fiscal:</strong> Inscrição Estadual CADESP nº 159.645.880.119 ATIVA.<br>
                                <strong>Aptidão Pública:</strong> A Base Forte está <strong>100% autorizada por lei a vender tintas, esmaltes, solventes, trinchas, rolos e insumos</strong> para qualquer órgão da União, Estados e Prefeituras.
                            </p>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Bloco 4: Diagnóstico do Atestado Atual (350 m²) & Estratégia de Filtragem -->
            <div class="card-bordered">
                <div class="card-header" style="background: #0f172a; color: #ffffff;">
                    <span>4. Análise do Atestado de 350 m² & Regras de Filtros para Fechamento Rápido</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.3px; line-height: 1.35; color: #334155;">
                    <div style="background: #fffbeb; border: 1px solid #fde68a; border-radius: 4px; padding: 5px; margin-bottom: 5px;">
                        <strong>Atestado Vigente (Delva Fabricação de Metais - CNPJ 09.135.430/0001-95):</strong> Comprova formalmente a execução com êxito de <strong>350 m² de pintura, emassamento e aplicação de produtos</strong> e <strong>350 m² de lixamento e limpeza de paredes</strong>. Válido e aceito pelo Art. 67, § 1º da Lei 14.133/2021.
                    </div>
                    <div class="grid-3" style="gap: 6px;">
                        <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px;">
                            <strong style="color: #0f172a;">1. Dispensas até R$ 119k:</strong><br>
                            Dispensas Eletrônicas da Lei 14.133/21 em sua imensa maioria <strong>não exigem acervo prévio</strong>. Entrada imediata com faturamento rápido.
                        </div>
                        <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px;">
                            <strong style="color: #0f172a;">2. Obras até 700 m² a 1.000 m²:</strong><br>
                            Pela regra legal dos 50% de quantitativo mínimo, o atestado de 350 m² cobre integralmente obras de pintura de até 700 m² a 1.000 m².
                        </div>
                        <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px;">
                            <strong style="color: #0f172a;">3. Fornecimento de Tintas:</strong><br>
                            Licitações de materiais exigem apenas catálogo/marca e certidões fiscais. Zero exigência de acervo de engenharia.
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Rodapé Oficial -->
        <div style="border-top: 1px solid #cbd5e1; padding-top: 4px; display: flex; justify-content: space-between; font-size: 7px; color: #64748b;">
            <span>BASE FORTE ENGENHARIA E PROJETOS LTDA • CNPJ 66.646.535/0001-42</span>
            <span>Dossiê Executivo de Habilitação • Folha Única A4</span>
            <span>Memória OpenViking • Lei 14.133/21</span>
        </div>
    </div>
    </body>
    </html>
    """

    logger.info("BASE FORTE: Compilando Dossiê Executivo em PDF A4 via Playwright...")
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

    # Cópia direta na pasta Base Forte
    try:
        if pasta_base_forte.exists():
            with open(pdf_base_forte_path, "wb") as f:
                f.write(pdf_bytes)
            logger.info(f"BASE FORTE: Cópia salva com sucesso em {pdf_base_forte_path}")
    except Exception as e:
        logger.warning(f"BASE FORTE: Não foi possível salvar em {pdf_base_forte_path}: {e}")

    logger.info(f"BASE FORTE: PDF gerado com sucesso! Tamanho: {len(pdf_bytes)} bytes em '{pdf_path}'")
    return pdf_path

if __name__ == "__main__":
    generate_base_forte_dossie_pdf(force_regenerate=True)
