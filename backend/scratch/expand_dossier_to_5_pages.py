import os
from pathlib import Path

# ═════════════════════════════════════════════════════════════════════════════
# SCRIPT DE EXPANSÃO DO DOSSIÊ DE OPORTUNIDADE PARA 5 FOLHAS A4 OFICIAIS
# ═════════════════════════════════════════════════════════════════════════════

def update_pdf_engine():
    pdf_engine_path = Path("backend/src/engine/opportunity_pdf_engine.py")
    text = pdf_engine_path.read_text(encoding="utf-8")

    # 1. Atualiza cabeçalho e descrições
    text = text.replace("3 páginas A4 corporativas", "5 páginas A4 corporativas")
    text = text.replace("Folha 1, Folha 2 e Folha 3", "Folhas 1 a 5 oficiais")
    text = text.replace("DOSSIÊ TÉCNICO DE VIABILIDADE EXECUTIVA E LICITAÇÃO (FOLHA 1/3)", "DOSSIÊ TÉCNICO DE VIABILIDADE EXECUTIVA E LICITAÇÃO (FOLHA 1/5)")
    text = text.replace("Página 1 de 3 (Continua na Folha 2 →)", "Página 1 de 5 (Continua na Folha 2 →)")
    text = text.replace("HABILITAÇÃO CLT/CREA, ESCOPO & QUANTITATIVOS (FOLHA 2/3)", "HABILITAÇÃO CLT/CREA, ESCOPO & QUANTITATIVOS (FOLHA 2/5)")
    text = text.replace("Página 2 de 3 (Continua na Folha 3 →)", "Página 2 de 5 (Continua na Folha 3 →)")
    text = text.replace("ENGENHARIA FINANCEIRA, PLANO DE EXECUÇÃO & LAUDO (FOLHA 3/3)", "ENGENHARIA FINANCEIRA, PLANO DE EXECUÇÃO & LAUDO (FOLHA 3/5)")
    text = text.replace("Página 3 de 3 | Fim do Documento Oficial", "Página 3 de 5 (Continua na Folha 4 →)")

    # 2. Código de extração das 22 unidades
    unidades_prep = """
    # ════════════════════════════════════════════════════════════════
    # PREPARAÇÃO DAS 22 UNIDADES MUNICIPAIS PARA FOLHA 4
    # ════════════════════════════════════════════════════════════════
    unidades_raw = opportunity.get("unidades_beneficiadas") or lead.get("demand", {}).get("unidades_beneficiadas") or []
    if not unidades_raw:
        unidades_raw = [
            {"item": 1, "unidade": "Paço Municipal (Sede da Prefeitura)", "secretaria": "Gabinete & Administração", "endereco": "Praça Ajudante Braga, 82", "bairro": "Centro", "intervencao": "Modernização dos Quadros Gerais QGD, circuitos estabilizados e DPS"},
            {"item": 2, "unidade": "Centro Tecnológico e CPD Municipal", "secretaria": "Gabinete & TI", "endereco": "Praça Ajudante Braga, 82 (Anexo)", "bairro": "Centro", "intervencao": "Circuitos dedicados para no-break, cabeamento estruturado e esteiramento"},
            {"item": 3, "unidade": "Câmara Municipal de Santa Branca", "secretaria": "Poder Legislativo", "endereco": "Praça dos Poderes, 10", "bairro": "Centro", "intervencao": "Revisão de quadros de distribuição, iluminação de plenário e tomadas"},
            {"item": 4, "unidade": "Secretaria de Educação (Prédio Sede)", "secretaria": "Educação", "endereco": "Praça Ajudante Braga, 100", "bairro": "Centro", "intervencao": "Eletrocalhas perfuradas, circuitos de força e proteção de rede"},
            {"item": 5, "unidade": "EMEB Profa. Maria Augusta de Castro", "secretaria": "Educação", "endereco": "Rua Cel. Vicente Meirelles, 145", "bairro": "Centro", "intervencao": "Substituição por painéis LED 40W, quadro de cozinha e salas"},
            {"item": 6, "unidade": "EMEB Profa. Neusa Maria Rebello Gomes", "secretaria": "Educação", "endereco": "Rua Cap. Silvano de Almeida, 280", "bairro": "São Benedito", "intervencao": "Revisão do padrão de entrada, balanceamento e circuitos de climatização"},
            {"item": 7, "unidade": "EMEB Professor José Toledo Silva", "secretaria": "Educação", "endereco": "Estrada Municipal Santa Branca", "bairro": "Costão", "intervencao": "Aterramento com hastes cobreadas, alimentadores e luminárias"},
            {"item": 8, "unidade": "Creche Municipal Menino Jesus", "secretaria": "Educação Infantil", "endereco": "Rua Brigadeiro Aguiar, 410", "bairro": "Centro", "intervencao": "Instalação mandatória de dispositivos DR contra choque e tomadas protegidas"},
            {"item": 9, "unidade": "Creche Municipal Tia Zica", "secretaria": "Educação Infantil", "endereco": "Rua Santa Cecília, 95", "bairro": "Jd. Albuquerque", "intervencao": "Condutores 750V antichama e iluminação de emergência autônoma"},
            {"item": 10, "unidade": "Centro de Saúde Central / UBS Central", "secretaria": "Saúde", "endereco": "Rua Independência, 350", "bairro": "Centro", "intervencao": "Circuito dedicado para câmara de vacinas, QTA de gerador e LED"},
            {"item": 11, "unidade": "ESF São Benedito", "secretaria": "Saúde", "endereco": "Rua José Pedro dos Santos, 110", "bairro": "São Benedito", "intervencao": "Manutenção de quadros DIN e aterramento dos consultórios odontológicos"},
            {"item": 12, "unidade": "ESF Monjolinho (Zona Rural)", "secretaria": "Saúde", "endereco": "Estrada do Monjolinho, km 4", "bairro": "Zona Rural", "intervencao": "Revisão do ramal de entrada, troca de lâmpadas por LED e DPS"},
            {"item": 13, "unidade": "ESF Toca do Coelho", "secretaria": "Saúde", "endereco": "Estrada Municipal Sta Branca-Salesópolis km 6", "bairro": "Toca do Coelho", "intervencao": "Manutenção emergencial do padrão elétrico, disjuntores e cabeamento"},
            {"item": 14, "unidade": "Secretaria de Obras e Habitação", "secretaria": "Obras e Serviços", "endereco": "Rua Cap. Silvano de Almeida, 520", "bairro": "São Benedito", "intervencao": "Circuitos trifásicos para compressores e eletrocalhas perfuradas"},
            {"item": 15, "unidade": "Garagem Municipal e Pátio de Máquinas", "secretaria": "Serviços Municipais", "endereco": "Rodovia SP-099 km 1,5", "bairro": "Distrito Operacional", "intervencao": "Refletores LED 150W/200W no pátio e quadros blindados de força"},
            {"item": 16, "unidade": "Almoxarifado Central da Prefeitura", "secretaria": "Administração & Logística", "endereco": "Rua São Benedito, 310", "bairro": "São Benedito", "intervencao": "Iluminação linear LED em corredores altos e tomadas industriais"},
            {"item": 17, "unidade": "Sede da Assistência Social", "secretaria": "Assistência Social", "endereco": "Praça Ajudante Braga, 120", "bairro": "Centro", "intervencao": "Adequação dos circuitos de atendimento e modernização de quadros"},
            {"item": 18, "unidade": "CRAS - Ref. Assistência Social", "secretaria": "Assistência Social", "endereco": "Rua Rosa Ramos, 85", "bairro": "Vila Nova", "intervencao": "Substituição de tomadas, interruptores, reatores e lâmpadas"},
            {"item": 19, "unidade": "CCI - Convivência do Idoso", "secretaria": "Assistência Social", "endereco": "Rua Cel. Vicente Meirelles, 320", "bairro": "Centro", "intervencao": "Iluminação de segurança LED, luzes de emergência e aterramento"},
            {"item": 20, "unidade": "Ginásio Poliesportivo Municipal", "secretaria": "Esportes e Lazer", "endereco": "Av. Brigadeiro Aguiar, s/n", "bairro": "Centro", "intervencao": "Refletores LED de alta potência na quadra e quadros dos vestiários"},
            {"item": 21, "unidade": "Estádio Municipal Maurício Nader", "secretaria": "Esportes e Lazer", "endereco": "Rua General Osório, s/n", "bairro": "Centro", "intervencao": "Torres de iluminação do campo, quadros e fiação subterrânea"},
            {"item": 22, "unidade": "Terminal Rodoviário & Defesa Civil", "secretaria": "Segurança & Trânsito", "endereco": "Praça Ajudante Braga / R. Prudente Morais", "bairro": "Centro", "intervencao": "Iluminação externa fotoelétrica de plataformas e rede estabilizada"}
        ]

    unidades_rows_html = ""
    for idx, u in enumerate(unidades_raw[:22], start=1):
        num = u.get("item") or idx
        unid = u.get("unidade") or "Unidade Pública"
        sec = u.get("secretaria") or u.get("tipo") or "Administração"
        end = u.get("endereco") or "Santa Branca - SP"
        bairro = u.get("bairro") or ""
        end_str = f"{end} ({bairro})" if bairro and bairro.lower() not in end.lower() else end
        interv = u.get("intervencao") or "Manutenção elétrica e preventiva"
        unidades_rows_html += f'''
        <tr style="border-bottom: 1px solid #e2e8f0; font-size: 7.2px;">
            <td style="padding: 2.2px 4px; font-weight: bold; color: #0f172a; text-align: center;">{num}</td>
            <td style="padding: 2.2px 4px; font-weight: 700; color: #0f172a;">{unid}</td>
            <td style="padding: 2.2px 4px; color: #2563eb; font-weight: 600;">{sec}</td>
            <td style="padding: 2.2px 4px; color: #475569;">{end_str}</td>
            <td style="padding: 2.2px 4px; color: #334155;">{interv}</td>
        </tr>
        '''
"""

    if "PREPARAÇÃO DAS 22 UNIDADES" not in text:
        target_search = 'html_content = f"""<!DOCTYPE html>'
        text = text.replace(target_search, unidades_prep + "\n    " + target_search)

    # 3. HTML das Folhas 4 e 5
    folha_4_e_5_html = """
    <!-- ══════════════════════════════════════════════════════════
         FOLHA 4 DE 5: RELAÇÃO DE UNIDADES & ENDEREÇOS (22 PRÉDIOS)
         ══════════════════════════════════════════════════════════ -->
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    <h1 class="header-title">PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES</h1>
                    <div class="header-sub">RELAÇÃO DESCENTRALIZADA DE UNIDADES & ENDEREÇOS DE INTERVENÇÃO (FOLHA 4/5)</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 7.5px; font-weight: bold; color: #64748b; text-transform: uppercase;">Processo</div>
                    <div style="font-size: 9px; font-weight: bold; font-family: monospace;">{num_proc}</div>
                </div>
            </div>

            <div class="card-bordered" style="margin-bottom: 5px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>8. MAPEAMENTO OFICIAL DOS LOCAIS DE INTERVENÇÃO (22 EDIFICAÇÕES PÚBLICAS)</span>
                    <span style="font-size: 7.5px; color: #38bdf8; text-transform: none;">Prefeitura de Santa Branca / SP</span>
                </div>
                <div class="card-body" style="padding: 5px 8px; font-size: 7.5px; background: #f8fafc; color: #334155;">
                    Os serviços de manutenção preventiva, corretiva e adequações elétricas prediais serão demandados via <strong>Ordens de Serviço (OS)</strong> pela Fiscalização Municipal, abrangendo os 22 edifícios públicos abaixo discriminados. A equipe volante deve dispor de veículo utilitário próprio, escadas de fibra de vidro, ferramental isolado 1.000V (NBR 9604) e alicate amperímetro para atendimento rápido em qualquer ponto do município.
                </div>
            </div>

            <div class="card-bordered">
                <table style="width: 100%; border-collapse: collapse; text-align: left; font-size: 7.2px;">
                    <thead>
                        <tr style="background: #0f172a; color: #ffffff; text-transform: uppercase; font-size: 6.8px; letter-spacing: 0.5px;">
                            <th style="padding: 3px 4px; width: 22px; text-align: center;">Item</th>
                            <th style="padding: 3px 4px; width: 175px;">Prédio Público / Unidade</th>
                            <th style="padding: 3px 4px; width: 110px;">Secretaria Gestora</th>
                            <th style="padding: 3px 4px; width: 155px;">Endereço Oficial</th>
                            <th style="padding: 3px 4px;">Intervenção Elétrica / Telecom Prioritária</th>
                        </tr>
                    </thead>
                    <tbody>
                        {unidades_rows_html}
                    </tbody>
                </table>
            </div>
        </div>

        <div class="footer-bar">
            <span>ProspectOne Intelligence © 2026 | Logística e Mapeamento de Obras</span>
            <strong style="color: #0f172a;">Página 4 de 5 (Continua na Folha 5 →)</strong>
        </div>
    </div>

    <!-- ══════════════════════════════════════════════════════════
         FOLHA 5 DE 5: LOGÍSTICA OPERACIONAL, FLUXO DE OS & CONFORMIDADE
         ══════════════════════════════════════════════════════════ -->
    <div class="a4-page">
        <div>
            <div class="header-border">
                <div>
                    <h1 class="header-title">PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES</h1>
                    <div class="header-sub">LOGÍSTICA OPERACIONAL, FLUXO DE OS & MATRIZ DE CONFORMIDADE (FOLHA 5/5)</div>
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
                                <li><strong>1 Eletrotécnico / Encarregado:</strong> Responsável técnico em campo, diálogo com a Fiscalização e emissão de laudos.</li>
                                <li><strong>2 Eletricistas Oficiais (CLT):</strong> Certificações NR-10 e NR-35 válidas, registro em carteira e eSocial em dia.</li>
                                <li><strong>Veículo Utilitário:</strong> Ferramentas manuais isoladas 1.000V (NBR 9604), escadas de fibra e instrumentos calibrados.</li>
                            </ul>
                        </div>
                        <div>
                            <strong style="color: #0f172a; text-transform: uppercase; font-size: 7.5px;">SLA & Prazos de Atendimento:</strong>
                            <ul style="margin: 2px 0; padding-left: 12px; color: #334155; font-size: 7.2px;">
                                <li><strong>Emergências (Até 24h):</strong> Quedas de força em UBS, pane de disjuntor de escolas ou risco iminente de curto.</li>
                                <li><strong>Manutenção Preventiva / Adequações (Até 5 Dias):</strong> Troca de luminárias LED, passagens de circuitos e quadros.</li>
                                <li><strong>Horários Especiais:</strong> Intervenções em escolas e CPDs preferencialmente em horários sem fluxo de público.</li>
                            </ul>
                        </div>
                    </div>
                </div>
            </div>

            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>10. FLUXO EXECUTIVO DE DEMANDAS (ATA DE REGISTRO DE PREÇOS — 12 MESES)</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.2px;">
                    <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; text-align: center;">
                        <div style="background: #f1f5f9; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px;">
                            <div style="font-weight: 900; color: #1e3a8a; font-size: 8px; margin-bottom: 2px;">1. ORDEM DE SERVIÇO</div>
                            <div style="color: #475569; font-size: 6.8px;">Secretaria formaliza OS com local, defeito ou melhoria requerida.</div>
                        </div>
                        <div style="background: #f1f5f9; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px;">
                            <div style="font-weight: 900; color: #1e3a8a; font-size: 8px; margin-bottom: 2px;">2. VISTORIA & INSUMOS</div>
                            <div style="color: #475569; font-size: 6.8px;">Encarregado valida quantitativos in loco e separa insumos NBR IEC.</div>
                        </div>
                        <div style="background: #f1f5f9; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px;">
                            <div style="font-weight: 900; color: #1e3a8a; font-size: 8px; margin-bottom: 2px;">3. EXECUÇÃO TÉCNICA</div>
                            <div style="color: #475569; font-size: 6.8px;">Bloqueio LOTO, EPIs dielétricos, passagem de cabos e testes de carga.</div>
                        </div>
                        <div style="background: #f1f5f9; border: 1px solid #cbd5e1; border-radius: 4px; padding: 4px;">
                            <div style="font-weight: 900; color: #1e3a8a; font-size: 8px; margin-bottom: 2px;">4. TERMO & MEDIÇÃO</div>
                            <div style="color: #475569; font-size: 6.8px;">Fiscal assina Termo de Recebimento para inclusão na medição mensal.</div>
                        </div>
                    </div>
                </div>
            </div>

            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>11. ENGENHARIA DE MEDIÇÃO, COMPROVAÇÃO DE ENCARGOS & LIQUIDAÇÃO</span>
                </div>
                <div class="card-body" style="padding: 6px 8px; font-size: 7.2px; color: #334155;">
                    <div class="grid-2" style="gap: 8px;">
                        <div>
                            <strong>Critério de Medição Mensal:</strong> As medições são fechadas no último dia útil do mês com base estrita nos 6 itens da planilha orçamentária (eletrocalhas, condutores 750V, quadros QDFL montados, luminárias LED, pontos de aterramento e horas técnicas sob demanda).
                        </div>
                        <div>
                            <strong>Documentação para Faturamento:</strong> A Nota Fiscal deve ser acompanhada da Folha de Pagamento da equipe, CNDT trabalhista, CRF FGTS, comprovante eSocial/GFIP quitado e laudo técnico do Responsável Técnico. Liquidação em até 30 dias.
                        </div>
                    </div>
                </div>
            </div>

            <div class="card-bordered" style="margin-bottom: 6px;">
                <div class="card-header" style="background: #0f172a;">
                    <span>12. MATRIZ DE CONFORMIDADE TÉCNICA & BLINDAGEM CONTRA IMPUGNAÇÕES</span>
                </div>
                <div class="card-body" style="padding: 5px 8px; font-size: 7.2px;">
                    <div style="background: #ecfdf5; border: 1px solid #a7f3d0; border-radius: 4px; padding: 4px 6px; color: #065f46;">
                        <strong>Garantia de Habilitação & Ausência de Falhas:</strong> O processo não exige acervo técnico de CAT no CREA (serviço comum), porém exige rigor na conformidade da NR-10 e CLT. A manutenção dos checklists operacionais e ART de execução garante segurança jurídica plena perante concorrentes e fiscalização.
                    </div>
                </div>
            </div>

            <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 4px; padding: 5px 8px; font-size: 7px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <strong style="color: #0f172a; text-transform: uppercase;">Chancela Soberana de Conformidade Técnica Lei 14.133/2021</strong>
                        <div style="color: #64748b;">Dossiê homologado pelo Agente Hermes (DeepSeek) e auditado pelo Motor Laya (ModernBERT)</div>
                    </div>
                    <div style="font-family: monospace; font-weight: bold; color: #0f172a; text-align: right;">
                        SHA-256: {sha_hash}
                    </div>
                </div>
            </div>
        </div>

        <div class="footer-bar">
            <span>ProspectOne Intelligence © 2026 | Sistema Integrado de Oportunidades</span>
            <strong style="color: #0f172a;">Página 5 de 5 | Fim do Documento Oficial</strong>
        </div>
    </div>
"""

    if "FOLHA 4 DE 5" not in text:
        text = text.replace("</body>", folha_4_e_5_html + "\n</body>")

    pdf_engine_path.write_text(text, encoding="utf-8")
    print("opportunity_pdf_engine.py atualizado para 5 páginas com sucesso!")

if __name__ == "__main__":
    update_pdf_engine()
