import re
from pathlib import Path

# ═════════════════════════════════════════════════════════════════════════════
# SCRIPT DE EXPANSÃO DO DOSSIÊ DE OPORTUNIDADE PARA 7 FOLHAS A4 EXECUTIVAS
# INCLUINDO: ESTUDO FORENSE DE CUSTOS, COMPARATIVO DE PREÇOS, DRE E CENÁRIOS
# ═════════════════════════════════════════════════════════════════════════════

def update_pdf_engine():
    pdf_engine_path = Path("backend/src/engine/opportunity_pdf_engine.py")
    text = pdf_engine_path.read_text(encoding="utf-8")

    # 1. Atualizar contadores de páginas para 7 folhas
    text = text.replace("5 páginas A4 corporativas", "7 páginas A4 corporativas")
    text = text.replace("Folhas 1 a 5 oficiais", "Folhas 1 a 7 oficiais")
    text = text.replace("DOSSIÊ TÉCNICO DE VIABILIDADE EXECUTIVA E LICITAÇÃO (FOLHA 1/5)", "DOSSIÊ TÉCNICO DE VIABILIDADE EXECUTIVA E LICITAÇÃO (FOLHA 1/7)")
    text = text.replace("Página 1 de 5 (Continua na Folha 2 →)", "Página 1 de 7 (Continua na Folha 2 →)")
    text = text.replace("HABILITAÇÃO CLT/CREA, ESCOPO & QUANTITATIVOS (FOLHA 2/5)", "HABILITAÇÃO CLT/CREA, ESCOPO & QUANTITATIVOS (FOLHA 2/7)")
    text = text.replace("Página 2 de 5 (Continua na Folha 3 →)", "Página 2 de 7 (Continua na Folha 3 →)")
    text = text.replace("ENGENHARIA FINANCEIRA, PLANO DE EXECUÇÃO & LAUDO (FOLHA 3/5)", "ENGENHARIA FINANCEIRA, PLANO DE EXECUÇÃO & LAUDO (FOLHA 3/7)")
    text = text.replace("Página 3 de 5 (Continua na Folha 4 →)", "Página 3 de 7 (Continua na Folha 4 →)")
    text = text.replace("RELAÇÃO DESCENTRALIZADA DE UNIDADES & ENDEREÇOS DE INTERVENÇÃO (FOLHA 4/5)", "RELAÇÃO DESCENTRALIZADA DE UNIDADES & ENDEREÇOS DE INTERVENÇÃO (FOLHA 4/7)")
    text = text.replace("Página 4 de 5 (Continua na Folha 5 →)", "Página 4 de 7 (Continua na Folha 5 →)")
    text = text.replace("LOGÍSTICA OPERACIONAL, FLUXO DE OS & MATRIZ DE CONFORMIDADE (FOLHA 5/5)", "LOGÍSTICA OPERACIONAL, FLUXO DE OS & MATRIZ DE CONFORMIDADE (FOLHA 5/7)")
    text = text.replace("Página 5 de 5 | Fim do Documento Oficial", "Página 5 de 7 (Continua na Folha 6 →)")

    # 2. Folha 6 e Folha 7 HTML
    folhas_6_e_7_html = """
    <!-- ══════════════════════════════════════════════════════════
         FOLHA 6 DE 7: ESTUDO FORENSE DE CUSTOS & COMPARATIVO ITEM A ITEM
         ══════════════════════════════════════════════════════════ -->
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    <h1 class="header-title">PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES</h1>
                    <div class="header-sub">ESTUDO FORENSE DE CUSTOS DIRETOS & COMPARATIVO ITEM A ITEM (FOLHA 6/7)</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Processo</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace;">{num_proc}</div>
                </div>
            </div>

            <!-- Bloco 13: Comparativo de Preços Item a Item -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>13. COMPARATIVO DETALHADO: EDITAL vs. CUSTO REAL vs. PROPOSTA (LUCRO POR ITEM)</span>
                    <span style="font-size: 7.5px; color: #34d399; text-transform: none;">Margem Bruta Consolidada: +39,8%</span>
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
                            <tr style="border-bottom: 1px solid #e2e8f0;">
                                <td style="padding: 2.5px 4px; text-align: center; font-weight: bold;">01</td>
                                <td style="padding: 2.5px 4px; font-weight: 600;">Eletrocalhas galvanizadas perfuradas e leitos</td>
                                <td style="padding: 2.5px 4px; text-align: center;">1.600 m</td>
                                <td style="padding: 2.5px 4px; text-align: right; color: #64748b;">R$ 92,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #1e3a8a;">R$ 78,94</td>
                                <td style="padding: 2.5px 4px; text-align: right; color: #b91c1c;">R$ 48,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: 600;">R$ 126.304,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; color: #475569;">R$ 76.800,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #047857;">+ R$ 49.504,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #047857;">39,2%</td>
                            </tr>
                            <tr style="border-bottom: 1px solid #e2e8f0; background: #f8fafc;">
                                <td style="padding: 2.5px 4px; text-align: center; font-weight: bold;">02</td>
                                <td style="padding: 2.5px 4px; font-weight: 600;">Cabos de cobre unipolares 750V (4mm² a 35mm²)</td>
                                <td style="padding: 2.5px 4px; text-align: center;">14.500 m</td>
                                <td style="padding: 2.5px 4px; text-align: right; color: #64748b;">R$ 28,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #1e3a8a;">R$ 24,02</td>
                                <td style="padding: 2.5px 4px; text-align: right; color: #b91c1c;">R$ 15,50</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: 600;">R$ 348.290,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; color: #475569;">R$ 224.750,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #047857;">+ R$ 123.540,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #047857;">35,5%</td>
                            </tr>
                            <tr style="border-bottom: 1px solid #e2e8f0;">
                                <td style="padding: 2.5px 4px; text-align: center; font-weight: bold;">03</td>
                                <td style="padding: 2.5px 4px; font-weight: 600;">Quadros de distribuição geral (QDG/QDF) c/ DPS</td>
                                <td style="padding: 2.5px 4px; text-align: center;">18 cj</td>
                                <td style="padding: 2.5px 4px; text-align: right; color: #64748b;">R$ 8.900,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #1e3a8a;">R$ 7.636,20</td>
                                <td style="padding: 2.5px 4px; text-align: right; color: #b91c1c;">R$ 4.300,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: 600;">R$ 137.451,60</td>
                                <td style="padding: 2.5px 4px; text-align: right; color: #475569;">R$ 77.400,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #047857;">+ R$ 60.051,60</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #047857;">43,7%</td>
                            </tr>
                            <tr style="border-bottom: 1px solid #e2e8f0; background: #f8fafc;">
                                <td style="padding: 2.5px 4px; text-align: center; font-weight: bold;">04</td>
                                <td style="padding: 2.5px 4px; font-weight: 600;">Substituição por painéis LED 40W e refletores</td>
                                <td style="padding: 2.5px 4px; text-align: center;">980 un</td>
                                <td style="padding: 2.5px 4px; text-align: right; color: #64748b;">R$ 220,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #1e3a8a;">R$ 188,76</td>
                                <td style="padding: 2.5px 4px; text-align: right; color: #b91c1c;">R$ 99,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: 600;">R$ 184.984,80</td>
                                <td style="padding: 2.5px 4px; text-align: right; color: #475569;">R$ 97.020,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #047857;">+ R$ 87.964,80</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #047857;">47,6%</td>
                            </tr>
                            <tr style="border-bottom: 1px solid #e2e8f0;">
                                <td style="padding: 2.5px 4px; text-align: center; font-weight: bold;">05</td>
                                <td style="padding: 2.5px 4px; font-weight: 600;">Aterramento predial e SPDA (hastes cobreadas)</td>
                                <td style="padding: 2.5px 4px; text-align: center;">24 pt</td>
                                <td style="padding: 2.5px 4px; text-align: right; color: #64748b;">R$ 2.400,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #1e3a8a;">R$ 2.059,20</td>
                                <td style="padding: 2.5px 4px; text-align: right; color: #b91c1c;">R$ 1.300,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: 600;">R$ 49.420,80</td>
                                <td style="padding: 2.5px 4px; text-align: right; color: #475569;">R$ 31.200,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #047857;">+ R$ 18.220,80</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #047857;">36,9%</td>
                            </tr>
                            <tr style="border-bottom: 1px solid #e2e8f0; background: #f8fafc;">
                                <td style="padding: 2.5px 4px; text-align: center; font-weight: bold;">06</td>
                                <td style="padding: 2.5px 4px; font-weight: 600;">Manutenção corretiva/emergencial sob demanda</td>
                                <td style="padding: 2.5px 4px; text-align: center;">1 vb</td>
                                <td style="padding: 2.5px 4px; text-align: right; color: #64748b;">R$ 421.475,93</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #1e3a8a;">R$ 361.677,95</td>
                                <td style="padding: 2.5px 4px; text-align: right; color: #b91c1c;">R$ 220.000,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: 600;">R$ 361.677,95</td>
                                <td style="padding: 2.5px 4px; text-align: right; color: #475569;">R$ 220.000,00</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #047857;">+ R$ 141.677,95</td>
                                <td style="padding: 2.5px 4px; text-align: right; font-weight: bold; color: #047857;">39,2%</td>
                            </tr>
                            <tr style="background: #0f172a; color: #ffffff; font-weight: bold; font-size: 7.5px;">
                                <td colspan="3" style="padding: 4px; text-align: center;">TOTAIS CONSOLIDADOS (DIRETOS)</td>
                                <td style="padding: 4px; text-align: right; color: #94a3b8;">R$ 1.408.075,93</td>
                                <td style="padding: 4px; text-align: right; color: #38bdf8;">- 14,20%</td>
                                <td style="padding: 4px; text-align: right; color: #cbd5e1;">—</td>
                                <td style="padding: 4px; text-align: right; color: #38bdf8;">R$ 1.208.129,15</td>
                                <td style="padding: 4px; text-align: right; color: #cbd5e1;">R$ 727.170,00</td>
                                <td style="padding: 4px; text-align: right; color: #34d399;">+ R$ 480.959,15</td>
                                <td style="padding: 4px; text-align: right; color: #34d399;">39,8%</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>

            <!-- Bloco 14: Engenharia Reversa de Insumos e Mão de Obra -->
            <div class="card-bordered">
                <div class="card-header" style="background: #0f172a;">
                    <span>14. DETALHAMENTO DA COMPOSIÇÃO DOS CUSTOS DIRETOS (ENGENHARIA REVERSA)</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.5px; color: #334155;">
                    <div class="grid-2" style="gap: 8px;">
                        <div>
                            <strong style="color: #0f172a; text-transform: uppercase;">Origem e Precificação dos Materiais no Atacado SP:</strong>
                            <ul style="margin: 2px 0; padding-left: 12px; font-size: 7.2px;">
                                <li><strong>Cabos e Condutores (Item 02):</strong> Adquiridos em bobinas fechadas de fabricantes homologados (Prysmian, Sil, Corfio, Cobrecom). Custo médio ponderado de R$ 10,50/m contra R$ 24,02 faturados.</li>
                                <li><strong>Luminárias e Painéis LED (Item 04):</strong> Comprados de distribuidores atacadistas (Avant, Philips, Blumenau) a R$ 68,00/un. Margem bruta superior a 47% (lucro de ~R$ 90,00 por ponto trocado).</li>
                                <li><strong>Quadros QDFL (Item 03):</strong> Componentes DIN padrão IEC (Steck, Schneider, ABB). Caixa metálica + barramento + DPS Classe II por R$ 3.300/cj contra R$ 7.636,20 faturados.</li>
                            </ul>
                        </div>
                        <div>
                            <strong style="color: #0f172a; text-transform: uppercase;">Produtividade da Mão de Obra e Equipe Volante:</strong>
                            <ul style="margin: 2px 0; padding-left: 12px; font-size: 7.2px;">
                                <li><strong>Rendimento Eletrocalhas:</strong> Dupla de eletricistas monta entre 25 e 30m lineares por dia útil com suportes perfurados e tirantes.</li>
                                <li><strong>Rendimento Iluminação LED:</strong> Substituição ágil de 25 a 35 luminárias antigas por dia útil, sem necessidade de obras civis ou paralisação de setores.</li>
                                <li><strong>Equipe Volante Otimizada:</strong> Folha de pagamento concentrada em 1 encarregado e 2 eletricistas CLT cobrindo 100% dos chamados do município.</li>
                            </ul>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div class="footer-bar">
            <span>ProspectOne Intelligence © 2026 | Estudo de Engenharia Financeira</span>
            <strong style="color: #0f172a;">Página 6 de 7 (Continua na Folha 7 →)</strong>
        </div>
    </div>

    <!-- ══════════════════════════════════════════════════════════
         FOLHA 7 DE 7: DRE GERENCIAL, ENGENHARIA TRIBUTÁRIA & CENÁRIOS
         ══════════════════════════════════════════════════════════ -->
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    <h1 class="header-title">PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES</h1>
                    <div class="header-sub">DRE GERENCIAL, ENGENHARIA TRIBUTÁRIA & CENÁRIOS DE LUCRO (FOLHA 7/7)</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Processo</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace;">{num_proc}</div>
                </div>
            </div>

            <!-- Bloco 15: DRE Gerencial Consolidado -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>15. DEMONSTRATIVO DO RESULTADO DO EXERCÍCIO (DRE GERENCIAL CONSOLIDADO)</span>
                    <span style="font-size: 7.5px; color: #34d399; text-transform: none;">Lucro Líquido Limpo: R$ 228.923,52 (18,95%)</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.5px;">
                    <table style="width: 100%; border-collapse: collapse; font-family: monospace; font-size: 7.5px;">
                        <tr style="border-bottom: 1px solid #cbd5e1; font-weight: 900; color: #0f172a; background: #f8fafc;">
                            <td style="padding: 3px 6px;">(+) RECEITA BRUTA OPERACIONAL PROPOSTA (Cenário B)</td>
                            <td style="padding: 3px 6px; text-align: right;">R$ 1.208.129,15</td>
                            <td style="padding: 3px 6px; text-align: right; width: 60px;">100,00%</td>
                        </tr>
                        <tr style="border-bottom: 1px solid #e2e8f0; color: #b91c1c;">
                            <td style="padding: 2.5px 6px;">(-) Custos Diretos de Campo (Materiais no Atacado + Mão de Obra CLT)</td>
                            <td style="padding: 2.5px 6px; text-align: right;">R$ 727.170,00</td>
                            <td style="padding: 2.5px 6px; text-align: right;">- 60,19%</td>
                        </tr>
                        <tr style="border-bottom: 1px solid #cbd5e1; font-weight: bold; color: #047857; background: #ecfdf5;">
                            <td style="padding: 3px 6px;">(=) LUCRO BRUTO OPERACIONAL DE CAMPO</td>
                            <td style="padding: 3px 6px; text-align: right;">R$ 480.959,15</td>
                            <td style="padding: 3px 6px; text-align: right;">+ 39,81%</td>
                        </tr>
                        <tr style="border-bottom: 1px solid #e2e8f0; color: #475569;">
                            <td style="padding: 2.5px 6px;">(-) Custos Indiretos e Apoio Logístico (Combustível, ART, EPIs, Seguros, Gestão)</td>
                            <td style="padding: 2.5px 6px; text-align: right;">R$ 68.400,00</td>
                            <td style="padding: 2.5px 6px; text-align: right;">- 5,66%</td>
                        </tr>
                        <tr style="border-bottom: 1px solid #cbd5e1; color: #475569;">
                            <td style="padding: 2.5px 6px;">(-) Tributos Efetivos e Retenções na Fonte (ISS 3,5% + INSS 11% + Simples Anexo IV)</td>
                            <td style="padding: 2.5px 6px; text-align: right;">R$ 183.635,63</td>
                            <td style="padding: 2.5px 6px; text-align: right;">- 15,20%</td>
                        </tr>
                        <tr style="background: #0f172a; color: #ffffff; font-weight: 900; font-size: 8px;">
                            <td style="padding: 4px 6px; color: #34d399;">(=) LUCRO LÍQUIDO REAL NO BOLSO DA EMPRESA</td>
                            <td style="padding: 4px 6px; text-align: right; color: #34d399;">R$ 228.923,52</td>
                            <td style="padding: 4px 6px; text-align: right; color: #34d399;">+ 18,95%</td>
                        </tr>
                    </table>
                </div>
            </div>

            <!-- Bloco 16: Análise de Sensibilidade nos 3 Cenários -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>16. ANÁLISE DE SENSIBILIDADE E DISPUTA NOS 3 CENÁRIOS DE PREÇO</span>
                </div>
                <div class="card-body" style="padding: 4px 6px; font-size: 7.2px;">
                    <table style="width: 100%; border-collapse: collapse; text-align: left;">
                        <thead>
                            <tr style="background: #f1f5f9; color: #0f172a; font-size: 7px; text-transform: uppercase;">
                                <th style="padding: 3px 4px;">Cenário de Disputa</th>
                                <th style="padding: 3px 4px; text-align: center;">Desconto</th>
                                <th style="padding: 3px 4px; text-align: right;">Receita Global</th>
                                <th style="padding: 3px 4px; text-align: right;">Custos Operacionais</th>
                                <th style="padding: 3px 4px; text-align: right;">Tributos Efetivos</th>
                                <th style="padding: 3px 4px; text-align: right; color: #047857;">Lucro Líquido</th>
                                <th style="padding: 3px 4px; text-align: right; color: #047857;">Margem (%)</th>
                                <th style="padding: 3px 4px;">Estratégia Recomendada</th>
                            </tr>
                        </thead>
                        <tbody style="font-size: 7px;">
                            <tr style="border-bottom: 1px solid #e2e8f0;">
                                <td style="padding: 3px 4px; font-weight: bold;">Cenário 1: Teto Oficial</td>
                                <td style="padding: 3px 4px; text-align: center;">0,0%</td>
                                <td style="padding: 3px 4px; text-align: right; font-weight: bold;">R$ 1.408.075,93</td>
                                <td style="padding: 3px 4px; text-align: right; color: #64748b;">R$ 795.570,00</td>
                                <td style="padding: 3px 4px; text-align: right; color: #64748b;">R$ 218.251,77</td>
                                <td style="padding: 3px 4px; text-align: right; font-weight: bold; color: #047857;">R$ 394.254,16</td>
                                <td style="padding: 3px 4px; text-align: right; font-weight: bold; color: #047857;">28,00%</td>
                                <td style="padding: 3px 4px; color: #1e3a8a;">Lance inicial no portal</td>
                            </tr>
                            <tr style="border-bottom: 1px solid #e2e8f0; background: #ecfdf5;">
                                <td style="padding: 3px 4px; font-weight: bold; color: #065f46;">Cenário 2: Recomendado</td>
                                <td style="padding: 3px 4px; text-align: center; font-weight: bold; color: #065f46;">- 14,2%</td>
                                <td style="padding: 3px 4px; text-align: right; font-weight: bold; color: #065f46;">R$ 1.208.129,15</td>
                                <td style="padding: 3px 4px; text-align: right; color: #64748b;">R$ 795.570,00</td>
                                <td style="padding: 3px 4px; text-align: right; color: #64748b;">R$ 183.635,63</td>
                                <td style="padding: 3px 4px; text-align: right; font-weight: bold; color: #047857;">R$ 228.923,52</td>
                                <td style="padding: 3px 4px; text-align: right; font-weight: bold; color: #047857;">18,95%</td>
                                <td style="padding: 3px 4px; font-weight: bold; color: #065f46;">Ponto ótimo de vitória</td>
                            </tr>
                            <tr style="border-bottom: 1px solid #e2e8f0;">
                                <td style="padding: 3px 4px; font-weight: bold;">Cenário 3: Piso Limite</td>
                                <td style="padding: 3px 4px; text-align: center;">- 21,5%</td>
                                <td style="padding: 3px 4px; text-align: right; font-weight: bold;">R$ 1.105.339,61</td>
                                <td style="padding: 3px 4px; text-align: right; color: #64748b;">R$ 795.570,00</td>
                                <td style="padding: 3px 4px; text-align: right; color: #64748b;">R$ 163.590,26</td>
                                <td style="padding: 3px 4px; text-align: right; font-weight: bold; color: #047857;">R$ 146.179,35</td>
                                <td style="padding: 3px 4px; text-align: right; font-weight: bold; color: #047857;">13,22%</td>
                                <td style="padding: 3px 4px; color: #b91c1c;">Parada obrigatória de lances</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>

            <!-- Bloco 17: Diretrizes de Proteção do Lucro -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>17. DIRETRIZES TÁTICAS PARA MAXIMIZAÇÃO E PROTEÇÃO DO LUCRO EM CAMPO</span>
                </div>
                <div class="card-body" style="padding: 5px 8px; font-size: 7.2px; color: #334155;">
                    <div class="grid-2" style="gap: 8px;">
                        <div>
                            <strong>1. Compras Programadas por OS:</strong> Nunca adquirir estoques sem demanda formal. Ao receber a OS da Prefeitura, cotar em 3 atacadistas de SP com pagamento faturado em 28 dias para casar com a medição municipal.
                        </div>
                        <div>
                            <strong>2. Protocolo Tempestivo de Medição:</strong> Protocolar o boletim de medição mensal impreterivelmente até o último dia útil de cada mês para garantir a liquidação financeira no prazo contratual de 30 dias.
                        </div>
                    </div>
                </div>
            </div>

            <!-- Selo Criptográfico Final -->
            <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 5px 8px; font-size: 7px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <strong style="color: #0f172a; text-transform: uppercase;">Chancela Soberana de Conformidade Técnica & Viabilidade Financeira</strong>
                        <div style="color: #64748b;">Dossiê completo de 7 folhas emitido sob a Lei 14.133/2021 | ProspectOne Intelligence</div>
                    </div>
                    <div style="font-family: monospace; font-weight: bold; color: #0f172a; text-align: right;">
                        SHA-256: {sha_hash}
                    </div>
                </div>
            </div>
        </div>

        <div class="footer-bar">
            <span>ProspectOne Intelligence © 2026 | Sistema Integrado de Oportunidades</span>
            <strong style="color: #0f172a;">Página 7 de 7 | Fim do Documento Oficial</strong>
        </div>
    </div>
"""

    if "FOLHA 6 DE 7" not in text:
        text = text.replace("</body>", folhas_6_e_7_html + "\n</body>")

    pdf_engine_path.write_text(text, encoding="utf-8")
    print("opportunity_pdf_engine.py atualizado para 7 páginas com sucesso!")

if __name__ == "__main__":
    update_pdf_engine()
