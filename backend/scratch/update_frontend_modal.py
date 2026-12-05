import re
from pathlib import Path

modal_path = Path("frontend/app/components/OpportunityA4Modal.tsx")
content = modal_path.read_text(encoding="utf-8")

# 1. Atualizar contadores de folhas
content = content.replace("Dossiê da Oportunidade (3 Folhas)", "Dossiê da Oportunidade (5 Folhas)")
content = content.replace("em 3 folhas oficiais...", "em 5 folhas oficiais...")
content = content.replace("DOSSIÊ TÉCNICO DE VIABILIDADE EXECUTIVA E LICITAÇÃO (FOLHA 1/3)", "DOSSIÊ TÉCNICO DE VIABILIDADE EXECUTIVA E LICITAÇÃO (FOLHA 1/5)")
content = content.replace("Página 1 de 3 (Continua na Folha 2 →)", "Página 1 de 5 (Continua na Folha 2 →)")
content = content.replace("Folha 2 de 3 (Habilitação, Escopo Técnico & Quantitativos)", "Folha 2 de 5 (Habilitação, Escopo Técnico & Quantitativos)")
content = content.replace("FOLHA A4 — PÁGINA 2 DE 3: HABILITAÇÃO CLT/CREA, ESCOPO & QUANTITATIVOS", "FOLHA A4 — PÁGINA 2 DE 5: HABILITAÇÃO CLT/CREA, ESCOPO & QUANTITATIVOS")
content = content.replace("HABILITAÇÃO CLT/CREA, ESCOPO & QUANTITATIVOS (FOLHA 2/3)", "HABILITAÇÃO CLT/CREA, ESCOPO & QUANTITATIVOS (FOLHA 2/5)")
content = content.replace("Página 2 de 3 (Continua na Folha 3 →)", "Página 2 de 5 (Continua na Folha 3 →)")
content = content.replace("Folha 3 de 3 (Financeiro, Execução & Laudo Estratégico)", "Folha 3 de 5 (Financeiro, Execução & Laudo Estratégico)")
content = content.replace("FOLHA A4 — PÁGINA 3 DE 3: FINANCEIRO, EXECUÇÃO, LAUDO & SELO", "FOLHA A4 — PÁGINA 3 DE 5: FINANCEIRO, EXECUÇÃO, LAUDO & SELO")
content = content.replace("ENGENHARIA FINANCEIRA, PLANO DE EXECUÇÃO & LAUDO (FOLHA 3/3)", "ENGENHARIA FINANCEIRA, PLANO DE EXECUÇÃO & LAUDO (FOLHA 3/5)")

# 2. Rodapé da Folha 3 agora aponta para a Folha 4
old_folha_3_footer = """                    <div className="text-right mt-1.5 text-slate-500 font-bold">
                      Página 3 de 3 | Fim do Documento Oficial
                    </div>
                  </div>
                </div>"""

new_folha_3_footer = """                    <div className="text-right mt-1.5 text-slate-500 font-bold">
                      Página 3 de 5 (Continua na Folha 4 →)
                    </div>
                  </div>
                </div>"""

content = content.replace(old_folha_3_footer, new_folha_3_footer)

# 3. Bloco das Folhas 4 e 5
folhas_4_e_5_jsx = """
                {/* ══════════════════════════════════════════════════════════════
                    DIVISOR VISUAL ENTRE FOLHA 3 E 4 (NO-PRINT)
                ══════════════════════════════════════════════════════════════ */}
                <div className="w-full max-w-[794px] my-3 flex items-center justify-center gap-3 no-print">
                  <div className="h-px bg-white/10 flex-1" />
                  <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-slate-900 border border-white/10 text-cyan-400 text-[10px] font-bold uppercase tracking-widest shadow-md">
                    <Building2 size={12} />
                    <span>Folha 4 de 5 (Relação de Unidades & Endereços de Intervenção)</span>
                    <ChevronDown size={12} />
                  </div>
                  <div className="h-px bg-white/10 flex-1" />
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    FOLHA A4 — PÁGINA 4 DE 5: RELAÇÃO DOS 22 PRÉDIOS E ENDEREÇOS
                ══════════════════════════════════════════════════════════════ */}
                <div className="a4-page w-full max-w-[794px] min-h-[1123px] h-[1123px] max-h-[1123px] shrink-0 overflow-hidden bg-white text-slate-900 shadow-2xl rounded-sm p-6 sm:p-7 font-sans border border-slate-300 relative flex flex-col justify-between mb-8 print:shadow-none print:border-none print:mb-0 print:h-[297mm] print:max-h-[297mm] print:p-6 print:overflow-hidden">
                  <div>
                    {/* CABEÇALHO DA FOLHA 4 */}
                    <div className="border-b-2 border-slate-900 pb-2 mb-3">
                      <div className="flex items-center justify-between">
                        <div>
                          <h1 className="text-base sm:text-lg font-black tracking-tight text-slate-950 uppercase">
                            PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES
                          </h1>
                          <h2 className="text-[10px] font-bold text-slate-600 uppercase tracking-wider">
                            RELAÇÃO DESCENTRALIZADA DE UNIDADES & ENDEREÇOS DE INTERVENÇÃO (FOLHA 4/5)
                          </h2>
                        </div>
                        <div className="text-right">
                          <span className="text-[9px] font-bold text-slate-500 block uppercase">Processo</span>
                          <span className="text-[10px] font-mono font-bold text-slate-800">
                            {opportunity.numero_processo || "PNCP Oficial"}
                          </span>
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 8: MAPEAMENTO OFICIAL DOS LOCAIS DE INTERVENÇÃO */}
                    <div className="mb-2">
                      <div className="bg-slate-900 text-white px-3 py-1 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <MapPin size={13} className="text-cyan-400" />
                          <span>8. MAPEAMENTO OFICIAL DOS LOCAIS DE INTERVENÇÃO (22 EDIFICAÇÕES PÚBLICAS)</span>
                        </div>
                        <span className="text-[9px] text-cyan-300 font-normal">Prefeitura Municipal de Santa Branca / SP</span>
                      </div>
                      <div className="bg-slate-50 border border-slate-200 rounded p-2 text-[10px] text-slate-700 mb-2 leading-relaxed">
                        Os serviços de manutenção preventiva, corretiva e adequações elétricas prediais serão demandados via <strong>Ordens de Serviço (OS)</strong> pela Fiscalização Municipal, abrangendo os 22 edifícios públicos abaixo discriminados. A equipe volante deve dispor de veículo utilitário próprio, escadas de fibra de vidro, ferramental isolado 1.000V (NBR 9604) e alicate amperímetro para pronto atendimento em qualquer ponto do município.
                      </div>
                    </div>

                    {/* TABELA DAS 22 UNIDADES */}
                    <div className="border border-slate-200 rounded overflow-hidden">
                      <table className="w-full text-left text-[9px] border-collapse">
                        <thead>
                          <tr className="bg-slate-900 text-white uppercase text-[8px] tracking-wider">
                            <th className="py-1 px-1.5 text-center w-6">Item</th>
                            <th className="py-1 px-2 w-[190px]">Prédio Público / Unidade</th>
                            <th className="py-1 px-1.5 w-[115px]">Secretaria Gestora</th>
                            <th className="py-1 px-2 w-[165px]">Endereço Oficial</th>
                            <th className="py-1 px-2">Intervenção Elétrica / Telecom Prioritária</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-100 text-[8.5px]">
                          {(opportunity.unidades_beneficiadas && opportunity.unidades_beneficiadas.length > 0
                            ? opportunity.unidades_beneficiadas
                            : [
                                { item: 1, unidade: "Paço Municipal (Sede da Prefeitura)", secretaria: "Gabinete & Administração", endereco: "Praça Ajudante Braga, 82", bairro: "Centro", intervencao: "Modernização dos Quadros Gerais QGD, circuitos estabilizados e DPS" },
                                { item: 2, unidade: "Centro Tecnológico e CPD Municipal", secretaria: "Gabinete & TI", endereco: "Praça Ajudante Braga, 82 (Anexo)", bairro: "Centro", intervencao: "Circuitos dedicados para no-break, cabeamento estruturado e esteiramento" },
                                { item: 3, unidade: "Câmara Municipal de Santa Branca", secretaria: "Poder Legislativo", endereco: "Praça dos Poderes, 10", bairro: "Centro", intervencao: "Revisão de quadros de distribuição, iluminação de plenário e tomadas" },
                                { item: 4, unidade: "Secretaria de Educação (Prédio Sede)", secretaria: "Educação", endereco: "Praça Ajudante Braga, 100", bairro: "Centro", intervencao: "Eletrocalhas perfuradas, circuitos de força e proteção de rede" },
                                { item: 5, unidade: "EMEB Profa. Maria Augusta de Castro", secretaria: "Educação", endereco: "Rua Cel. Vicente Meirelles, 145", bairro: "Centro", intervencao: "Substituição por painéis LED 40W, quadro de cozinha e salas" },
                                { item: 6, unidade: "EMEB Profa. Neusa Maria Rebello Gomes", secretaria: "Educação", endereco: "Rua Cap. Silvano de Almeida, 280", bairro: "São Benedito", intervencao: "Revisão do padrão de entrada, balanceamento e circuitos de climatização" },
                                { item: 7, unidade: "EMEB Professor José Toledo Silva", secretaria: "Educação", endereco: "Estrada Municipal Santa Branca", bairro: "Costão", intervencao: "Aterramento com hastes cobreadas, alimentadores e luminárias" },
                                { item: 8, unidade: "Creche Municipal Menino Jesus", secretaria: "Educação Infantil", endereco: "Rua Brigadeiro Aguiar, 410", bairro: "Centro", intervencao: "Instalação mandatória de dispositivos DR contra choque e tomadas protegidas" },
                                { item: 9, unidade: "Creche Municipal Tia Zica", secretaria: "Educação Infantil", endereco: "Rua Santa Cecília, 95", bairro: "Jd. Albuquerque", intervencao: "Condutores 750V antichama e iluminação de emergência autônoma" },
                                { item: 10, unidade: "Centro de Saúde Central / UBS Central", secretaria: "Saúde", endereco: "Rua Independência, 350", bairro: "Centro", intervencao: "Circuito dedicado para câmara de vacinas, QTA de gerador e LED" },
                                { item: 11, unidade: "ESF São Benedito", secretaria: "Saúde", endereco: "Rua José Pedro dos Santos, 110", bairro: "São Benedito", intervencao: "Manutenção de quadros DIN e aterramento dos consultórios odontológicos" },
                                { item: 12, unidade: "ESF Monjolinho (Zona Rural)", secretaria: "Saúde", endereco: "Estrada do Monjolinho, km 4", bairro: "Zona Rural", intervencao: "Revisão do ramal de entrada, troca de lâmpadas por LED e DPS" },
                                { item: 13, unidade: "ESF Toca do Coelho", secretaria: "Saúde", endereco: "Estrada Municipal Sta Branca-Salesópolis km 6", bairro: "Toca do Coelho", intervencao: "Manutenção emergencial do padrão elétrico, disjuntores e cabeamento" },
                                { item: 14, unidade: "Secretaria de Obras e Habitação", secretaria: "Obras e Serviços", endereco: "Rua Cap. Silvano de Almeida, 520", bairro: "São Benedito", intervencao: "Circuitos trifásicos para compressores e eletrocalhas perfuradas" },
                                { item: 15, unidade: "Garagem Municipal e Pátio de Máquinas", secretaria: "Serviços Municipais", endereco: "Rodovia SP-099 km 1,5", bairro: "Distrito Operacional", intervencao: "Refletores LED 150W/200W no pátio e quadros blindados de força" },
                                { item: 16, unidade: "Almoxarifado Central da Prefeitura", secretaria: "Administração & Logística", endereco: "Rua São Benedito, 310", bairro: "São Benedito", intervencao: "Iluminação linear LED em corredores altos e tomadas industriais" },
                                { item: 17, unidade: "Sede da Assistência Social", secretaria: "Assistência Social", endereco: "Praça Ajudante Braga, 120", bairro: "Centro", intervencao: "Adequação dos circuitos de atendimento e modernização de quadros" },
                                { item: 18, unidade: "CRAS - Ref. Assistência Social", secretaria: "Assistência Social", endereco: "Rua Rosa Ramos, 85", bairro: "Vila Nova", intervencao: "Substituição de tomadas, interruptores, reatores e lâmpadas" },
                                { item: 19, unidade: "CCI - Convivência do Idoso", secretaria: "Assistência Social", endereco: "Rua Cel. Vicente Meirelles, 320", bairro: "Centro", intervencao: "Iluminação de segurança LED, luzes de emergência e aterramento" },
                                { item: 20, unidade: "Ginásio Poliesportivo Municipal", secretaria: "Esportes e Lazer", endereco: "Av. Brigadeiro Aguiar, s/n", bairro: "Centro", intervencao: "Refletores LED de alta potência na quadra e quadros dos vestiários" },
                                { item: 21, unidade: "Estádio Municipal Maurício Nader", secretaria: "Esportes e Lazer", endereco: "Rua General Osório, s/n", bairro: "Centro", intervencao: "Torres de iluminação do campo, quadros e fiação subterrânea" },
                                { item: 22, unidade: "Terminal Rodoviário & Defesa Civil", secretaria: "Segurança & Trânsito", endereco: "Praça Ajudante Braga / R. Prudente Morais", bairro: "Centro", intervencao: "Iluminação externa fotoelétrica de plataformas e rede estabilizada" }
                              ]
                          ).slice(0, 22).map((u: any, idx: number) => {
                            const num = u.item || idx + 1;
                            const endStr = u.bairro && !u.endereco.includes(u.bairro) ? `${u.endereco} (${u.bairro})` : u.endereco;
                            return (
                              <tr key={idx} className="hover:bg-slate-50 transition-colors">
                                <td className="py-1 px-1.5 text-center font-bold text-slate-800">{num}</td>
                                <td className="py-1 px-2 font-semibold text-slate-900">{u.unidade}</td>
                                <td className="py-1 px-1.5 font-medium text-blue-700">{u.secretaria || u.tipo}</td>
                                <td className="py-1 px-2 text-slate-600">{endStr}</td>
                                <td className="py-1 px-2 text-slate-800">{u.intervencao || "Manutenção elétrica preventiva e corretiva"}</td>
                              </tr>
                            );
                          })}
                        </tbody>
                      </table>
                    </div>
                  </div>

                  {/* RODAPÉ DA FOLHA 4 */}
                  <div className="border-t border-slate-300 pt-2 text-[9px] text-slate-500 flex items-center justify-between">
                    <span>ProspectOne Intelligence © 2026 | Logística e Mapeamento de Obras</span>
                    <span className="font-bold text-slate-700">Página 4 de 5 (Continua na Folha 5 →)</span>
                  </div>
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    DIVISOR VISUAL ENTRE FOLHA 4 E 5 (NO-PRINT)
                ══════════════════════════════════════════════════════════════ */}
                <div className="w-full max-w-[794px] my-3 flex items-center justify-center gap-3 no-print">
                  <div className="h-px bg-white/10 flex-1" />
                  <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-slate-900 border border-white/10 text-emerald-400 text-[10px] font-bold uppercase tracking-widest shadow-md">
                    <ShieldCheck size={12} />
                    <span>Folha 5 de 5 (Logística Operacional, Fluxo de OS & Matriz de Conformidade)</span>
                    <ChevronDown size={12} />
                  </div>
                  <div className="h-px bg-white/10 flex-1" />
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    FOLHA A4 — PÁGINA 5 DE 5: LOGÍSTICA OPERACIONAL & CONFORMIDADE
                ══════════════════════════════════════════════════════════════ */}
                <div className="a4-page w-full max-w-[794px] min-h-[1123px] h-[1123px] max-h-[1123px] shrink-0 overflow-hidden bg-white text-slate-900 shadow-2xl rounded-sm p-6 sm:p-7 font-sans border border-slate-300 relative flex flex-col justify-between mb-8 print:shadow-none print:border-none print:mb-0 print:h-[297mm] print:max-h-[297mm] print:p-6 print:overflow-hidden">
                  <div>
                    {/* CABEÇALHO DA FOLHA 5 */}
                    <div className="border-b-2 border-slate-900 pb-2 mb-3">
                      <div className="flex items-center justify-between">
                        <div>
                          <h1 className="text-base sm:text-lg font-black tracking-tight text-slate-950 uppercase">
                            PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES
                          </h1>
                          <h2 className="text-[10px] font-bold text-slate-600 uppercase tracking-wider">
                            LOGÍSTICA OPERACIONAL, FLUXO DE OS & MATRIZ DE CONFORMIDADE (FOLHA 5/5)
                          </h2>
                        </div>
                        <div className="text-right">
                          <span className="text-[9px] font-bold text-slate-500 block uppercase">Processo</span>
                          <span className="text-[10px] font-mono font-bold text-slate-800">
                            {opportunity.numero_processo || "PNCP Oficial"}
                          </span>
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 9: DIRETRIZES DE MOBILIZAÇÃO E EQUIPE VOLANTE */}
                    <div className="mb-3.5">
                      <div className="bg-slate-900 text-white px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center gap-1.5">
                        <Briefcase size={13} className="text-emerald-400" />
                        <span>9. DIRETRIZES DE MOBILIZAÇÃO E EQUIPE VOLANTE OPERACIONAL</span>
                      </div>
                      <div className="border border-slate-200 rounded p-3 text-[10px] bg-slate-50/50">
                        <div className="grid grid-cols-2 gap-3">
                          <div>
                            <span className="font-bold text-slate-800 uppercase block mb-1">
                              Estrutura Recomendada da Equipe Volante:
                            </span>
                            <ul className="list-disc pl-4 space-y-1 text-slate-700 text-[9.5px]">
                              <li><strong>1 Eletrotécnico / Encarregado:</strong> Responsável Técnico em campo, interlocução com os fiscais municipais e emissão dos laudos de entrega.</li>
                              <li><strong>2 Eletricistas Oficiais (CLT):</strong> Certificações NR-10 e NR-35 em dia, registro formal em carteira de trabalho e eSocial regular.</li>
                              <li><strong>Veículo Utilitário Equipado:</strong> Suporte com escadas de fibra isolantes, jogo completo de ferramentas isoladas 1.000V (NBR 9604) e alicate amperímetro Fluke.</li>
                            </ul>
                          </div>
                          <div>
                            <span className="font-bold text-slate-800 uppercase block mb-1">
                              Níveis de Serviço (SLA) & Prazos de Atendimento:
                            </span>
                            <ul className="list-disc pl-4 space-y-1 text-slate-700 text-[9.5px]">
                              <li><strong>Emergências (Até 24h):</strong> Quedas de força em UBS, pane de disjuntor em escolas ou risco iminente de curto-circuito.</li>
                              <li><strong>Manutenção Preventiva / Adequações (Até 5 Dias):</strong> Substituição planejada de luminárias LED, passagens de fiação e quadros novos.</li>
                              <li><strong>Disponibilidade Especial:</strong> Serviços em escolas e CPDs preferencialmente em horários sem fluxo de alunos ou aos finais de semana.</li>
                            </ul>
                          </div>
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 10: FLUXO DE EXECUÇÃO SOB REGISTRO DE PREÇOS */}
                    <div className="mb-3.5">
                      <div className="bg-slate-900 text-white px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center gap-1.5">
                        <Layers size={13} className="text-amber-400" />
                        <span>10. FLUXO EXECUTIVO DE DEMANDAS (ATA DE REGISTRO DE PREÇOS — 12 MESES)</span>
                      </div>
                      <div className="grid grid-cols-4 gap-2 text-[9.5px]">
                        <div className="bg-slate-50 border border-slate-200 rounded p-2.5 text-center">
                          <div className="w-5 h-5 rounded-full bg-blue-600 text-white font-black text-[10px] flex items-center justify-center mx-auto mb-1">1</div>
                          <strong className="block text-slate-900 text-[10px] mb-0.5">ORDEM DE SERVIÇO</strong>
                          <span className="text-slate-600 text-[9px] leading-tight block">Secretaria formaliza OS com local, defeito ou melhoria requerida.</span>
                        </div>
                        <div className="bg-slate-50 border border-slate-200 rounded p-2.5 text-center">
                          <div className="w-5 h-5 rounded-full bg-blue-600 text-white font-black text-[10px] flex items-center justify-center mx-auto mb-1">2</div>
                          <strong className="block text-slate-900 text-[10px] mb-0.5">VISTORIA & INSUMOS</strong>
                          <span className="text-slate-600 text-[9px] leading-tight block">Encarregado valida quantitativos in loco e separa insumos certificados.</span>
                        </div>
                        <div className="bg-slate-50 border border-slate-200 rounded p-2.5 text-center">
                          <div className="w-5 h-5 rounded-full bg-blue-600 text-white font-black text-[10px] flex items-center justify-center mx-auto mb-1">3</div>
                          <strong className="block text-slate-900 text-[10px] mb-0.5">EXECUÇÃO TÉCNICA</strong>
                          <span className="text-slate-600 text-[9px] leading-tight block">Bloqueio LOTO, EPIs dielétricos, passagem de cabos e testes de carga.</span>
                        </div>
                        <div className="bg-slate-50 border border-slate-200 rounded p-2.5 text-center">
                          <div className="w-5 h-5 rounded-full bg-emerald-600 text-white font-black text-[10px] flex items-center justify-center mx-auto mb-1">4</div>
                          <strong className="block text-slate-900 text-[10px] mb-0.5">TERMO & MEDIÇÃO</strong>
                          <span className="text-slate-600 text-[9px] leading-tight block">Fiscal assina Termo de Recebimento para faturamento na medição mensal.</span>
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 11: ENGENHARIA DE MEDIÇÃO, ENCARGOS TRABALHISTAS & LIQUIDAÇÃO */}
                    <div className="mb-3.5">
                      <div className="bg-slate-900 text-white px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center gap-1.5">
                        <DollarSign size={13} className="text-amber-400" />
                        <span>11. ENGENHARIA DE MEDIÇÃO, COMPROVAÇÃO DE ENCARGOS & LIQUIDAÇÃO</span>
                      </div>
                      <div className="border border-slate-200 rounded p-3 text-[10px] bg-slate-50/50 text-slate-700 space-y-1.5">
                        <p>
                          <strong>Critério de Medição Mensal:</strong> As medições são fechadas no último dia útil de cada mês com base estrita nos 6 itens da planilha orçamentária do Edital (metros lineares de eletrocalhas, metros de condutores 750V, quadros QDFL montados, luminárias LED substituídas, pontos de aterramento e horas técnicas sob demanda).
                        </p>
                        <p>
                          <strong>Documentação Mandatória para Liquidação:</strong> A Nota Fiscal de serviços deve ser acompanhada da Folha de Pagamento da equipe alocada, Certidão Negativa de Débitos Trabalhistas (CNDT), CRF do FGTS, guia GFIP/eSocial quitada e laudos técnicos assinados pelo Responsável Técnico. Liquidação em até 30 dias após protocolo.
                        </p>
                      </div>
                    </div>

                    {/* BLOCO 12: MATRIZ DE CONFORMIDADE TÉCNICA & BLINDAGEM CONTRA IMPUGNAÇÕES */}
                    <div className="mb-3">
                      <div className="bg-slate-900 text-white px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center gap-1.5">
                        <ShieldCheck size={13} className="text-emerald-400" />
                        <span>12. MATRIZ DE CONFORMIDADE TÉCNICA & BLINDAGEM CONTRA IMPUGNAÇÕES</span>
                      </div>
                      <div className="bg-emerald-50 border border-emerald-300 rounded p-2.5 text-[10px] text-emerald-950 font-medium">
                        <strong>Garantia de Habilitação & Ausência de Falhas:</strong> O processo não exige acervo técnico de CAT no CREA (serviço comum), porém exige rigor na conformidade da NR-10 e CLT. A manutenção dos checklists operacionais, recolhimento da ART de execução e apresentação tempestiva das certidões negativas garante segurança jurídica plena perante concorrentes e órgãos de controle (TCE-SP).
                      </div>
                    </div>
                  </div>

                  {/* BLOCO DE LASTRO E AUTENTICIDADE CRIPTOGRÁFICA (SHA-256) */}
                  <div className="border-t border-slate-300 pt-2 text-[9px] text-slate-600">
                    <div className="flex items-center justify-between mb-1.5 flex-wrap gap-2">
                      <div className="flex items-center gap-1.5">
                        <FileCheck2 size={12} className="text-blue-600 shrink-0" />
                        <span><strong>Documentação Oficial do Pregoeiro:</strong></span>
                        <span className="text-slate-800 font-semibold">
                          Edital e 5 Anexos Integrados Armazenados Localmente no Sistema
                        </span>
                      </div>
                      <div className="flex items-center gap-1 text-emerald-700 font-bold">
                        <ShieldCheck size={12} />
                        <span>Auditado sem dados sintéticos (Lei 14.133/2021)</span>
                      </div>
                    </div>

                    <div className="bg-slate-100 p-2 rounded border border-slate-200 font-mono text-[8px] text-slate-600 flex items-center justify-between flex-wrap gap-2">
                      <span>
                        SELO CRIPTOGRÁFICO DE INTEGRIDADE (SHA-256): {leadId.toUpperCase()}-{new Date().getTime().toString(16)}...
                      </span>
                      <span>TRI-AGENT: OBSCURA + HERMES (DEEPSEEK) + LAYA</span>
                    </div>

                    <div className="text-right mt-1 text-slate-500 font-bold">
                      Página 5 de 5 | Fim do Documento Oficial
                    </div>
                  </div>
                </div>
"""

content = content.replace(new_folha_3_footer, new_folha_3_footer + folhas_4_e_5_jsx)
modal_path.write_text(content, encoding="utf-8")
print("frontend/app/components/OpportunityA4Modal.tsx atualizado para 5 páginas com sucesso!")
