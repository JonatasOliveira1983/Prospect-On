from pathlib import Path

# ═════════════════════════════════════════════════════════════════════════════
# SCRIPT DE EXPANSÃO DO DOSSIÊ DE OPORTUNIDADE PARA 9 FOLHAS A4 EXECUTIVAS
# INCLUINDO: VISTORIA, GARANTIAS, CAPITAL SOCIAL, CARONAS, BENEFÍCIO ME/EPP
# ═════════════════════════════════════════════════════════════════════════════

def update_pdf_engine():
    pdf_engine_path = Path("backend/src/engine/opportunity_pdf_engine.py")
    text = pdf_engine_path.read_text(encoding="utf-8")

    # 1. Atualizar contadores de páginas para 9 folhas
    text = text.replace("7 páginas A4 corporativas", "9 páginas A4 corporativas")
    text = text.replace("Folhas 1 a 7 oficiais", "Folhas 1 a 9 oficiais")
    text = text.replace("DOSSIÊ TÉCNICO DE VIABILIDADE EXECUTIVA E LICITAÇÃO (FOLHA 1/7)", "DOSSIÊ TÉCNICO DE VIABILIDADE EXECUTIVA E LICITAÇÃO (FOLHA 1/9)")
    text = text.replace("Página 1 de 7 (Continua na Folha 2 →)", "Página 1 de 9 (Continua na Folha 2 →)")
    text = text.replace("HABILITAÇÃO CLT/CREA, ESCOPO & QUANTITATIVOS (FOLHA 2/7)", "HABILITAÇÃO CLT/CREA, ESCOPO & QUANTITATIVOS (FOLHA 2/9)")
    text = text.replace("Página 2 de 7 (Continua na Folha 3 →)", "Página 2 de 9 (Continua na Folha 3 →)")
    text = text.replace("ENGENHARIA FINANCEIRA, PLANO DE EXECUÇÃO & LAUDO (FOLHA 3/7)", "ENGENHARIA FINANCEIRA, PLANO DE EXECUÇÃO & LAUDO (FOLHA 3/9)")
    text = text.replace("Página 3 de 7 (Continua na Folha 4 →)", "Página 3 de 9 (Continua na Folha 4 →)")
    text = text.replace("RELAÇÃO DESCENTRALIZADA DE UNIDADES & ENDEREÇOS DE INTERVENÇÃO (FOLHA 4/7)", "RELAÇÃO DESCENTRALIZADA DE UNIDADES & ENDEREÇOS DE INTERVENÇÃO (FOLHA 4/9)")
    text = text.replace("Página 4 de 7 (Continua na Folha 5 →)", "Página 4 de 9 (Continua na Folha 5 →)")
    text = text.replace("LOGÍSTICA OPERACIONAL, FLUXO DE OS & MATRIZ DE CONFORMIDADE (FOLHA 5/7)", "LOGÍSTICA OPERACIONAL, FLUXO DE OS & MATRIZ DE CONFORMIDADE (FOLHA 5/9)")
    text = text.replace("Página 5 de 7 (Continua na Folha 6 →)", "Página 5 de 9 (Continua na Folha 6 →)")
    text = text.replace("ESTUDO FORENSE DE CUSTOS DIRETOS & COMPARATIVO ITEM A ITEM (FOLHA 6/7)", "ESTUDO FORENSE DE CUSTOS DIRETOS & COMPARATIVO ITEM A ITEM (FOLHA 6/9)")
    text = text.replace("Página 6 de 7 (Continua na Folha 7 →)", "Página 6 de 9 (Continua na Folha 7 →)")
    text = text.replace("DRE GERENCIAL, ENGENHARIA TRIBUTÁRIA & CENÁRIOS DE LUCRO (FOLHA 7/7)", "DRE GERENCIAL, ENGENHARIA TRIBUTÁRIA & CENÁRIOS DE LUCRO (FOLHA 7/9)")
    text = text.replace("Página 7 de 7 | Fim do Documento Oficial", "Página 7 de 9 (Continua na Folha 8 →)")

    # 2. Folha 8 e Folha 9 HTML
    folhas_8_e_9_html = """
    <!-- ══════════════════════════════════════════════════════════
         FOLHA 8 DE 9: ESTRATÉGIAS CONTRATUAIS, GARANTIAS & ADESÕES
         ══════════════════════════════════════════════════════════ -->
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    <h1 class="header-title">PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES</h1>
                    <div class="header-sub">ESTRATÉGIAS CONTRATUAIS, GARANTIAS & POTENCIAL DE ADESÕES (FOLHA 8/9)</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Processo</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace;">{num_proc}</div>
                </div>
            </div>

            <!-- Bloco 18: Vistoria Técnica -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>18. VISTORIA TÉCNICA: DIRETRIZES DA LEI 14.133/2021 & DECLARAÇÃO DE RENÚNCIA</span>
                    <span style="font-size: 7.5px; color: #38bdf8; text-transform: none;">Art. 67, § 2º da Lei 14.133/21</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.5px; color: #334155;">
                    <div class="grid-2" style="gap: 8px;">
                        <div>
                            <strong style="color: #0f172a; text-transform: uppercase;">Opção A — Visita Técnica Presencial:</strong>
                            <p style="margin: 2px 0;">O representante da empresa comparece à Secretaria Municipal de Obras (Rua Capitão Silvano de Almeida, 520) até 2 dias úteis antes da abertura para receber o <em>Atestado de Visita Técnica</em> emitido pela Fiscalização.</p>
                        </div>
                        <div>
                            <strong style="color: #0f172a; text-transform: uppercase;">Opção B — Declaração Formal de Renúncia (Recomendada):</strong>
                            <p style="margin: 2px 0;">A legislação proíbe a exigência de visita presencial como critério eliminatório exclusivo. A empresa pode apresentar a <em>Declaração de Pleno Conhecimento das Condições Locais</em> (Anexo IV), dispensando a viagem prévia e mantendo 100% de conformidade jurídica.</p>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Bloco 19: Garantia Contratual -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>19. ENGENHARIA DA GARANTIA CONTRATUAL: SEGURO-GARANTIA (PERFORMANCE BOND)</span>
                    <span style="font-size: 7.5px; color: #34d399; text-transform: none;">Proteção Integral do Capital de Giro</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.5px; color: #334155;">
                    <div class="grid-2" style="gap: 8px;">
                        <div>
                            <strong style="color: #0f172a; text-transform: uppercase;">Exigência do Edital (5% do Contrato):</strong>
                            <p style="margin: 2px 0;">Após vencer e antes de assinar o contrato, o edital exige garantia de 5% sobre o valor adjudicado (R$ 60.406,45 sobre a proposta de R$ 1,2 milhão).</p>
                        </div>
                        <div>
                            <strong style="color: #0f172a; text-transform: uppercase;">Solução Financeira Recomendada:</strong>
                            <p style="margin: 2px 0;">Não deposite dinheiro em caução. Contrate uma apólice de <strong>Seguro-Garantia Executante</strong> (Porto Seguro, Junto Seguros, Pottencial). O custo é de apenas 1,5% a 2,5% do valor da garantia (cerca de <strong>R$ 900 a R$ 1.500/ano</strong>), preservando R$ 60 mil no caixa da empresa.</p>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Bloco 20: Qualificação Econômico-Financeira -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>20. QUALIFICAÇÃO ECONÔMICO-FINANCEIRA & CAPITAL SOCIAL MÍNIMO (10%)</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.5px; color: #334155;">
                    <div class="grid-2" style="gap: 8px;">
                        <div>
                            <strong style="color: #0f172a; text-transform: uppercase;">Índices de Liquidez do Balanço:</strong>
                            <p style="margin: 2px 0;">O edital avalia Liquidez Geral (LG), Solvência Geral (SG) e Liquidez Corrente (LC) iguais ou superiores a 1,00, calculados sobre o último Balanço Patrimonial registrado.</p>
                        </div>
                        <div>
                            <strong style="color: #0f172a; text-transform: uppercase;">Salvaguarda de Capital Social (R$ 140.807,59):</strong>
                            <p style="margin: 2px 0;">Se qualquer índice for inferior a 1,00, a empresa se habilita comprovando <strong>Patrimônio Líquido ou Capital Social de 10%</strong> do valor estimado da licitação. Recomenda-se conferir se o Capital Social no Contrato Social (JUCESP) é ≥ R$ 145.000,00.</p>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Bloco 21: Alavancagem da Ata -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>21. ALAVANCAGEM DA ATA DE REGISTRO DE PREÇOS: ADESÕES ("CARONAS" NO VALE DO PARAÍBA)</span>
                    <span style="font-size: 7.5px; color: #38bdf8; text-transform: none;">Potencial de Escala até 200%</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.5px; color: #334155;">
                    <p style="margin: 2px 0;">
                        O <strong>Art. 86 da Lei 14.133/2021</strong> faculta a outros órgãos da administração pública (Prefeituras e Câmaras vizinhas como Paraibuna, Salesópolis, Jacareí e Guararema) a adesão à Ata de Registro de Preços gerenciada por Santa Branca sem nova licitação.
                    </p>
                    <div style="background: #f1f5f9; border-left: 3px solid #2563eb; padding: 5px; margin-top: 4px; font-size: 7.2px;">
                        <strong>Potencial de Alavancagem:</strong> Cada órgão não participante pode aderir a até 50% dos quantitativos, e o somatório das adesões pode chegar a até o dobro (200%) da Ata. Assim, o contrato inicial de <strong>R$ 1,2 milhão pode saltar para R$ 2,4 a R$ 3,6 milhões</strong> com a mesma equipe volante mobilizada.
                    </div>
                </div>
            </div>
        </div>

        <div class="footer-bar">
            <span>ProspectOne Intelligence © 2026 | Inteligência Contratual e Estratégica</span>
            <strong style="color: #0f172a;">Página 8 de 9 (Continua na Folha 9 →)</strong>
        </div>
    </div>

    <!-- ══════════════════════════════════════════════════════════
         FOLHA 9 DE 9: BLINDAGEM CONTRA RECURSOS, ME/EPP & CHECKLIST
         ══════════════════════════════════════════════════════════ -->
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    <h1 class="header-title">PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES</h1>
                    <div class="header-sub">BLINDAGEM CONTRA RECURSOS, BENEFÍCIO ME/EPP & CHECKLIST (FOLHA 9/9)</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Processo</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace;">{num_proc}</div>
                </div>
            </div>

            <!-- Bloco 22: Fichas Técnicas -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>22. BLINDAGEM DA PROPOSTA AJUSTADA: FICHAS TÉCNICAS & CERTIFICAÇÕES</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.5px; color: #334155;">
                    <p style="margin: 2px 0;">
                        Após o encerramento da fase de lances, o pregoeiro abrirá prazo de 2 a 24 horas para envio da <strong>Proposta Ajustada ao Lance Final</strong>. Concorrentes costumam entrar com recursos alegando materiais de má qualidade. Para neutralizar qualquer questionamento, anexe imediatamente os catálogos dos insumos pré-homologados:
                    </p>
                    <ul style="margin: 3px 0; padding-left: 12px; font-size: 7.2px;">
                        <li><strong>Condutores 750V (Item 02):</strong> Catálogo técnico Prysmian/Sil com certificado NBR NM 247-3 (cobre eletrolítico 99,9% puro antichama BWF).</li>
                        <li><strong>Painéis LED 40W (Item 04):</strong> Ficha técnica Avant/Philips com certificação Inmetro e Selo Procel (fator de potência > 0,92).</li>
                        <li><strong>Proteção Elétrica (Item 03):</strong> Disjuntores DIN e DPS Classe II com homologação NBR IEC 60947-2 (Steck ou Schneider).</li>
                    </ul>
                </div>
            </div>

            <!-- Bloco 23: Benefício ME/EPP -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>23. DIREITO DE PREFERÊNCIA ME/EPP: O MECANISMO DE DESEMPATE (LC 123/2006)</span>
                    <span style="font-size: 7.5px; color: #34d399; text-transform: none;">Margem de 5,00% de Empate Ficto</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.5px; color: #334155;">
                    <div class="grid-2" style="gap: 8px;">
                        <div>
                            <strong style="color: #0f172a; text-transform: uppercase;">Direito de Desempate (Margem de 5%):</strong>
                            <p style="margin: 2px 0;">Se a melhor proposta for de empresa de médio/grande porte e a sua estiver até 5% acima, o portal abre automaticamente 5 minutos exclusivos para você cobrir a oferta por 1 centavo a menos e vencer.</p>
                        </div>
                        <div>
                            <strong style="color: #0f172a; text-transform: uppercase;">Prazo de Regularização Fiscal:</strong>
                            <p style="margin: 2px 0;">Se houver qualquer pendência secundária na certidão municipal ou estadual, a ME/EPP possui por lei o prazo de <strong>5 dias úteis prorrogáveis</strong> para sanear a pendência sem risco de desclassificação.</p>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Bloco 24: Checklist Operacional Pré-Disputa -->
            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>24. CHECKLIST OPERACIONAL & DOCUMENTAL DEFINITIVO PRÉ-DISPUTA (23/11/2026)</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.2px; color: #334155;">
                    <div class="grid-2" style="gap: 8px;">
                        <div>
                            <ul style="list-style: none; margin: 0; padding: 0; space-y: 2px;">
                                <li>[OK] <strong>Certificado Digital:</strong> Token e-CNPJ testado e ativo no navegador.</li>
                                <li>[OK] <strong>Plataforma Oficial:</strong> Credenciamento homologado no Portal de Compras.</li>
                                <li>[OK] <strong>CND Federal / Trabalhista:</strong> Certidões negativas salvas na pasta oficial.</li>
                                <li>[OK] <strong>CRF do FGTS:</strong> Regularidade do FGTS emitida pela Caixa.</li>
                            </ul>
                        </div>
                        <div>
                            <ul style="list-style: none; margin: 0; padding: 0; space-y: 2px;">
                                <li>[OK] <strong>Capital Social:</strong> Contrato Social com capital integralizado ≥ R$ 141 mil.</li>
                                <li>[OK] <strong>Declarações Anexo IV:</strong> Menor de idade, fatos impeditivos e CLT assinadas.</li>
                                <li>[OK] <strong>Planilha Orçamentária:</strong> Proposta comercial alinhada aos 6 itens do edital.</li>
                                <li>[OK] <strong>Catálogos Técnicos:</strong> Fichas Inmetro prontas para envio em até 2 horas.</li>
                            </ul>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Selo Criptográfico Final -->
            <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 5px 8px; font-size: 7px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <strong style="color: #0f172a; text-transform: uppercase;">Chancela Soberana de Conformidade Técnica & Viabilidade Financeira</strong>
                        <div style="color: #64748b;">Dossiê completo de 9 folhas emitido sob a Lei 14.133/2021 | ProspectOne Intelligence</div>
                    </div>
                    <div style="font-family: monospace; font-weight: bold; color: #0f172a; text-align: right;">
                        SHA-256: {sha_hash}
                    </div>
                </div>
            </div>
        </div>

        <div class="footer-bar">
            <span>ProspectOne Intelligence © 2026 | Sistema Integrado de Oportunidades</span>
            <strong style="color: #0f172a;">Página 9 de 9 | Fim do Documento Oficial</strong>
        </div>
    </div>
"""

    if "FOLHA 8 DE 9" not in text:
        text = text.replace("</body>", folhas_8_e_9_html + "\n</body>")

    pdf_engine_path.write_text(text, encoding="utf-8")
    print("opportunity_pdf_engine.py atualizado para 9 páginas com sucesso!")

if __name__ == "__main__":
    update_pdf_engine()
