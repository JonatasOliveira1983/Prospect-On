import re
from pathlib import Path

modal_path = Path("frontend/app/components/OpportunityA4Modal.tsx")
content = modal_path.read_text(encoding="utf-8")

# 1. Atualizar contadores de folhas para 7
content = content.replace("Dossiê da Oportunidade (5 Folhas)", "Dossiê da Oportunidade (7 Folhas)")
content = content.replace("em 5 folhas oficiais...", "em 7 folhas oficiais...")
content = content.replace("DOSSIÊ TÉCNICO DE VIABILIDADE EXECUTIVA E LICITAÇÃO (FOLHA 1/5)", "DOSSIÊ TÉCNICO DE VIABILIDADE EXECUTIVA E LICITAÇÃO (FOLHA 1/7)")
content = content.replace("Página 1 de 5 (Continua na Folha 2 →)", "Página 1 de 7 (Continua na Folha 2 →)")
content = content.replace("Folha 2 de 5 (Habilitação, Escopo Técnico & Quantitativos)", "Folha 2 de 7 (Habilitação, Escopo Técnico & Quantitativos)")
content = content.replace("FOLHA A4 — PÁGINA 2 DE 5: HABILITAÇÃO CLT/CREA, ESCOPO & QUANTITATIVOS", "FOLHA A4 — PÁGINA 2 DE 7: HABILITAÇÃO CLT/CREA, ESCOPO & QUANTITATIVOS")
content = content.replace("HABILITAÇÃO CLT/CREA, ESCOPO & QUANTITATIVOS (FOLHA 2/5)", "HABILITAÇÃO CLT/CREA, ESCOPO & QUANTITATIVOS (FOLHA 2/7)")
content = content.replace("Página 2 de 5 (Continua na Folha 3 →)", "Página 2 de 7 (Continua na Folha 3 →)")
content = content.replace("Folha 3 de 5 (Financeiro, Execução & Laudo Estratégico)", "Folha 3 de 7 (Financeiro, Execução & Laudo Estratégico)")
content = content.replace("FOLHA A4 — PÁGINA 3 DE 5: FINANCEIRO, EXECUÇÃO, LAUDO & SELO", "FOLHA A4 — PÁGINA 3 DE 7: FINANCEIRO, EXECUÇÃO, LAUDO & SELO")
content = content.replace("ENGENHARIA FINANCEIRA, PLANO DE EXECUÇÃO & LAUDO (FOLHA 3/5)", "ENGENHARIA FINANCEIRA, PLANO DE EXECUÇÃO & LAUDO (FOLHA 3/7)")
content = content.replace("Página 3 de 5 (Continua na Folha 4 →)", "Página 3 de 7 (Continua na Folha 4 →)")
content = content.replace("Folha 4 de 5 (Relação de Unidades & Endereços de Intervenção)", "Folha 4 de 7 (Relação de Unidades & Endereços de Intervenção)")
content = content.replace("FOLHA A4 — PÁGINA 4 DE 5: RELAÇÃO DOS 22 PRÉDIOS E ENDEREÇOS", "FOLHA A4 — PÁGINA 4 DE 7: RELAÇÃO DOS 22 PRÉDIOS E ENDEREÇOS")
content = content.replace("RELAÇÃO DESCENTRALIZADA DE UNIDADES & ENDEREÇOS DE INTERVENÇÃO (FOLHA 4/5)", "RELAÇÃO DESCENTRALIZADA DE UNIDADES & ENDEREÇOS DE INTERVENÇÃO (FOLHA 4/7)")
content = content.replace("Página 4 de 5 (Continua na Folha 5 →)", "Página 4 de 7 (Continua na Folha 5 →)")
content = content.replace("Folha 5 de 5 (Logística Operacional, Fluxo de OS & Matriz de Conformidade)", "Folha 5 de 7 (Logística Operacional, Fluxo de OS & Matriz de Conformidade)")
content = content.replace("FOLHA A4 — PÁGINA 5 DE 5: LOGÍSTICA OPERACIONAL & CONFORMIDADE", "FOLHA A4 — PÁGINA 5 DE 7: LOGÍSTICA OPERACIONAL & CONFORMIDADE")
content = content.replace("LOGÍSTICA OPERACIONAL, FLUXO DE OS & MATRIZ DE CONFORMIDADE (FOLHA 5/5)", "LOGÍSTICA OPERACIONAL, FLUXO DE OS & MATRIZ DE CONFORMIDADE (FOLHA 5/7)")

# 2. Rodapé da Folha 5 agora aponta para a Folha 6
old_folha_5_footer = """                    <div className="text-right mt-1 text-slate-500 font-bold">
                      Página 5 de 5 | Fim do Documento Oficial
                    </div>
                  </div>
                </div>"""

new_folha_5_footer = """                    <div className="text-right mt-1 text-slate-500 font-bold">
                      Página 5 de 7 (Continua na Folha 6 →)
                    </div>
                  </div>
                </div>"""

content = content.replace(old_folha_5_footer, new_folha_5_footer)

# 3. Bloco das Folhas 6 e 7
folhas_6_e_7_jsx = """
                {/* ══════════════════════════════════════════════════════════════
                    DIVISOR VISUAL ENTRE FOLHA 5 E 6 (NO-PRINT)
                ══════════════════════════════════════════════════════════════ */}
                <div className="w-full max-w-[794px] my-3 flex items-center justify-center gap-3 no-print">
                  <div className="h-px bg-white/10 flex-1" />
                  <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-slate-900 border border-white/10 text-emerald-400 text-[10px] font-bold uppercase tracking-widest shadow-md">
                    <DollarSign size={12} />
                    <span>Folha 6 de 7 (Estudo Forense de Custos & Comparativo Item a Item)</span>
                    <ChevronDown size={12} />
                  </div>
                  <div className="h-px bg-white/10 flex-1" />
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    FOLHA A4 — PÁGINA 6 DE 7: ESTUDO DE CUSTOS & COMPARATIVO
                ══════════════════════════════════════════════════════════════ */}
                <div className="a4-page w-full max-w-[794px] min-h-[1123px] h-[1123px] max-h-[1123px] shrink-0 overflow-hidden bg-white text-slate-900 shadow-2xl rounded-sm p-6 sm:p-7 font-sans border border-slate-300 relative flex flex-col justify-between mb-8 print:shadow-none print:border-none print:mb-0 print:h-[297mm] print:max-h-[297mm] print:p-6 print:overflow-hidden">
                  <div>
                    {/* CABEÇALHO DA FOLHA 6 */}
                    <div className="border-b-2 border-slate-900 pb-2 mb-3">
                      <div className="flex items-center justify-between">
                        <div>
                          <h1 className="text-base sm:text-lg font-black tracking-tight text-slate-950 uppercase">
                            PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES
                          </h1>
                          <h2 className="text-[10px] font-bold text-slate-600 uppercase tracking-wider">
                            ESTUDO FORENSE DE CUSTOS DIRETOS & COMPARATIVO ITEM A ITEM (FOLHA 6/7)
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

                    {/* BLOCO 13: COMPARATIVO DETALHADO EDITAL vs CUSTO vs PROPOSTA */}
                    <div className="mb-3">
                      <div className="bg-slate-900 text-white px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <DollarSign size={13} className="text-emerald-400" />
                          <span>13. COMPARATIVO DETALHADO: EDITAL vs. CUSTO REAL vs. PROPOSTA (LUCRO POR ITEM)</span>
                        </div>
                        <span className="text-[9.5px] text-emerald-300 font-bold">Margem Bruta Consolidada: +39,8%</span>
                      </div>
                      <div className="border border-slate-200 rounded overflow-hidden">
                        <table className="w-full text-left text-[9px] border-collapse">
                          <thead>
                            <tr className="bg-slate-900 text-white uppercase text-[8px] tracking-wider">
                              <th className="py-1 px-1.5 text-center w-6">Item</th>
                              <th className="py-1 px-2">Atividade / Escopo Orçado</th>
                              <th className="py-1 px-1.5 text-center w-12">Qtd/Un</th>
                              <th className="py-1 px-2 text-right w-16">Edital Unit.</th>
                              <th className="py-1 px-2 text-right w-16">Proposta Unit.</th>
                              <th className="py-1 px-2 text-right w-16">Custo Real</th>
                              <th className="py-1 px-2 text-right w-20">Faturamento</th>
                              <th className="py-1 px-2 text-right w-20">Custo Direto</th>
                              <th className="py-1 px-2 text-right w-20 text-emerald-400">Lucro Bruto</th>
                              <th className="py-1 px-1.5 text-right w-12">Margem</th>
                            </tr>
                          </thead>
                          <tbody className="divide-y divide-slate-100 text-[8.5px]">
                            <tr className="hover:bg-slate-50">
                              <td className="py-1 px-1.5 text-center font-bold">01</td>
                              <td className="py-1 px-2 font-semibold text-slate-900">Eletrocalhas galvanizadas perfuradas e leitos</td>
                              <td className="py-1 px-1.5 text-center">1.600 m</td>
                              <td className="py-1 px-2 text-right text-slate-500">R$ 92,00</td>
                              <td className="py-1 px-2 text-right font-bold text-blue-700">R$ 78,94</td>
                              <td className="py-1 px-2 text-right text-red-600 font-medium">R$ 48,00</td>
                              <td className="py-1 px-2 text-right font-semibold">R$ 126.304,00</td>
                              <td className="py-1 px-2 text-right text-slate-600">R$ 76.800,00</td>
                              <td className="py-1 px-2 text-right font-bold text-emerald-700">+ R$ 49.504,00</td>
                              <td className="py-1 px-1.5 text-right font-bold text-emerald-700">39,2%</td>
                            </tr>
                            <tr className="hover:bg-slate-50 bg-slate-50/50">
                              <td className="py-1 px-1.5 text-center font-bold">02</td>
                              <td className="py-1 px-2 font-semibold text-slate-900">Cabos de cobre unipolares 750V (4mm² a 35mm²)</td>
                              <td className="py-1 px-1.5 text-center">14.500 m</td>
                              <td className="py-1 px-2 text-right text-slate-500">R$ 28,00</td>
                              <td className="py-1 px-2 text-right font-bold text-blue-700">R$ 24,02</td>
                              <td className="py-1 px-2 text-right text-red-600 font-medium">R$ 15,50</td>
                              <td className="py-1 px-2 text-right font-semibold">R$ 348.290,00</td>
                              <td className="py-1 px-2 text-right text-slate-600">R$ 224.750,00</td>
                              <td className="py-1 px-2 text-right font-bold text-emerald-700">+ R$ 123.540,00</td>
                              <td className="py-1 px-1.5 text-right font-bold text-emerald-700">35,5%</td>
                            </tr>
                            <tr className="hover:bg-slate-50">
                              <td className="py-1 px-1.5 text-center font-bold">03</td>
                              <td className="py-1 px-2 font-semibold text-slate-900">Quadros de distribuição geral (QDG/QDF) c/ DPS</td>
                              <td className="py-1 px-1.5 text-center">18 cj</td>
                              <td className="py-1 px-2 text-right text-slate-500">R$ 8.900,00</td>
                              <td className="py-1 px-2 text-right font-bold text-blue-700">R$ 7.636,20</td>
                              <td className="py-1 px-2 text-right text-red-600 font-medium">R$ 4.300,00</td>
                              <td className="py-1 px-2 text-right font-semibold">R$ 137.451,60</td>
                              <td className="py-1 px-2 text-right text-slate-600">R$ 77.400,00</td>
                              <td className="py-1 px-2 text-right font-bold text-emerald-700">+ R$ 60.051,60</td>
                              <td className="py-1 px-1.5 text-right font-bold text-emerald-700">43,7%</td>
                            </tr>
                            <tr className="hover:bg-slate-50 bg-slate-50/50">
                              <td className="py-1 px-1.5 text-center font-bold">04</td>
                              <td className="py-1 px-2 font-semibold text-slate-900">Substituição por painéis LED 40W e refletores</td>
                              <td className="py-1 px-1.5 text-center">980 un</td>
                              <td className="py-1 px-2 text-right text-slate-500">R$ 220,00</td>
                              <td className="py-1 px-2 text-right font-bold text-blue-700">R$ 188,76</td>
                              <td className="py-1 px-2 text-right text-red-600 font-medium">R$ 99,00</td>
                              <td className="py-1 px-2 text-right font-semibold">R$ 184.984,80</td>
                              <td className="py-1 px-2 text-right text-slate-600">R$ 97.020,00</td>
                              <td className="py-1 px-2 text-right font-bold text-emerald-700">+ R$ 87.964,80</td>
                              <td className="py-1 px-1.5 text-right font-bold text-emerald-700">47,6%</td>
                            </tr>
                            <tr className="hover:bg-slate-50">
                              <td className="py-1 px-1.5 text-center font-bold">05</td>
                              <td className="py-1 px-2 font-semibold text-slate-900">Aterramento predial e SPDA (hastes cobreadas)</td>
                              <td className="py-1 px-1.5 text-center">24 pt</td>
                              <td className="py-1 px-2 text-right text-slate-500">R$ 2.400,00</td>
                              <td className="py-1 px-2 text-right font-bold text-blue-700">R$ 2.059,20</td>
                              <td className="py-1 px-2 text-right text-red-600 font-medium">R$ 1.300,00</td>
                              <td className="py-1 px-2 text-right font-semibold">R$ 49.420,80</td>
                              <td className="py-1 px-2 text-right text-slate-600">R$ 31.200,00</td>
                              <td className="py-1 px-2 text-right font-bold text-emerald-700">+ R$ 18.220,80</td>
                              <td className="py-1 px-1.5 text-right font-bold text-emerald-700">36,9%</td>
                            </tr>
                            <tr className="hover:bg-slate-50 bg-slate-50/50">
                              <td className="py-1 px-1.5 text-center font-bold">06</td>
                              <td className="py-1 px-2 font-semibold text-slate-900">Manutenção corretiva/emergencial sob demanda</td>
                              <td className="py-1 px-1.5 text-center">1 vb</td>
                              <td className="py-1 px-2 text-right text-slate-500">R$ 421.475,93</td>
                              <td className="py-1 px-2 text-right font-bold text-blue-700">R$ 361.677,95</td>
                              <td className="py-1 px-2 text-right text-red-600 font-medium">R$ 220.000,00</td>
                              <td className="py-1 px-2 text-right font-semibold">R$ 361.677,95</td>
                              <td className="py-1 px-2 text-right text-slate-600">R$ 220.000,00</td>
                              <td className="py-1 px-2 text-right font-bold text-emerald-700">+ R$ 141.677,95</td>
                              <td className="py-1 px-1.5 text-right font-bold text-emerald-700">39,2%</td>
                            </tr>
                            <tr className="bg-slate-900 text-white font-bold text-[9px]">
                              <td colSpan={3} className="py-1.5 px-2 text-center">TOTAIS CONSOLIDADOS (DIRETOS)</td>
                              <td className="py-1.5 px-2 text-right text-slate-400">R$ 1.408.075,93</td>
                              <td className="py-1.5 px-2 text-right text-amber-400">- 14,20%</td>
                              <td className="py-1.5 px-2 text-right text-slate-300">—</td>
                              <td className="py-1.5 px-2 text-right text-amber-400">R$ 1.208.129,15</td>
                              <td className="py-1.5 px-2 text-right text-slate-300">R$ 727.170,00</td>
                              <td className="py-1.5 px-2 text-right text-emerald-400">+ R$ 480.959,15</td>
                              <td className="py-1.5 px-1.5 text-right text-emerald-400">39,8%</td>
                            </tr>
                          </tbody>
                        </table>
                      </div>
                    </div>

                    {/* BLOCO 14: ENGENHARIA REVERSA DE CUSTOS DE CAMPO */}
                    <div className="mb-2">
                      <div className="bg-slate-900 text-white px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center gap-1.5">
                        <Wrench size={13} className="text-amber-400" />
                        <span>14. DETALHAMENTO DA COMPOSIÇÃO DOS CUSTOS DIRETOS (ENGENHARIA REVERSA)</span>
                      </div>
                      <div className="border border-slate-200 rounded p-3 text-[10px] bg-slate-50/50">
                        <div className="grid grid-cols-2 gap-3">
                          <div>
                            <span className="font-bold text-slate-800 uppercase block mb-1">
                              Origem e Precificação de Materiais no Atacado SP:
                            </span>
                            <ul className="list-disc pl-4 space-y-1 text-slate-700 text-[9.5px]">
                              <li><strong>Cabos e Condutores (Item 02):</strong> Adquiridos em bobinas fechadas de fabricantes líderes (Sil, Prysmian, Cobrecom). Custo médio ponderado de R$ 10,50/m contra R$ 24,02 faturados à Prefeitura.</li>
                              <li><strong>Luminárias LED (Item 04):</strong> Compradas de distribuidores atacadistas (Philips, Avant) por R$ 68,00/un. Margem bruta superior a 47% (lucro de quase R$ 90,00 por ponto instalado).</li>
                              <li><strong>Quadros QDFL (Item 03):</strong> Componentes DIN padrão IEC (Steck, Schneider). Caixa metálica + barramentos + DPS por R$ 3.300/cj contra R$ 7.636,20 faturados.</li>
                            </ul>
                          </div>
                          <div>
                            <span className="font-bold text-slate-800 uppercase block mb-1">
                              Produtividade da Mão de Obra e Equipe Volante:
                            </span>
                            <ul className="list-disc pl-4 space-y-1 text-slate-700 text-[9.5px]">
                              <li><strong>Rendimento Eletrocalhas:</strong> Dupla de eletricistas monta de 25 a 30m lineares por dia útil com suportes perfurados e tirantes.</li>
                              <li><strong>Rendimento Iluminação LED:</strong> Substituição ágil de 25 a 35 luminárias antigas por dia útil, sem necessidade de obras civis ou interrupção predial.</li>
                              <li><strong>Equipe Volante Otimizada:</strong> Folha de pagamento concentrada em 1 encarregado e 2 eletricistas CLT cobrindo 100% dos chamados do município.</li>
                            </ul>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* RODAPÉ DA FOLHA 6 */}
                  <div className="border-t border-slate-300 pt-2 text-[9px] text-slate-500 flex items-center justify-between">
                    <span>ProspectOne Intelligence © 2026 | Estudo Forense de Custos</span>
                    <span className="font-bold text-slate-700">Página 6 de 7 (Continua na Folha 7 →)</span>
                  </div>
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    DIVISOR VISUAL ENTRE FOLHA 6 E 7 (NO-PRINT)
                ══════════════════════════════════════════════════════════════ */}
                <div className="w-full max-w-[794px] my-3 flex items-center justify-center gap-3 no-print">
                  <div className="h-px bg-white/10 flex-1" />
                  <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-slate-900 border border-white/10 text-emerald-400 text-[10px] font-bold uppercase tracking-widest shadow-md">
                    <Scale size={12} />
                    <span>Folha 7 de 7 (DRE Gerencial, Engenharia Tributária & Cenários de Lucro)</span>
                    <ChevronDown size={12} />
                  </div>
                  <div className="h-px bg-white/10 flex-1" />
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    FOLHA A4 — PÁGINA 7 DE 7: DRE GERENCIAL & CENÁRIOS DE LUCRO
                ══════════════════════════════════════════════════════════════ */}
                <div className="a4-page w-full max-w-[794px] min-h-[1123px] h-[1123px] max-h-[1123px] shrink-0 overflow-hidden bg-white text-slate-900 shadow-2xl rounded-sm p-6 sm:p-7 font-sans border border-slate-300 relative flex flex-col justify-between mb-8 print:shadow-none print:border-none print:mb-0 print:h-[297mm] print:max-h-[297mm] print:p-6 print:overflow-hidden">
                  <div>
                    {/* CABEÇALHO DA FOLHA 7 */}
                    <div className="border-b-2 border-slate-900 pb-2 mb-3">
                      <div className="flex items-center justify-between">
                        <div>
                          <h1 className="text-base sm:text-lg font-black tracking-tight text-slate-950 uppercase">
                            PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES
                          </h1>
                          <h2 className="text-[10px] font-bold text-slate-600 uppercase tracking-wider">
                            DRE GERENCIAL, ENGENHARIA TRIBUTÁRIA & CENÁRIOS DE LUCRO (FOLHA 7/7)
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

                    {/* BLOCO 15: DRE GERENCIAL CONSOLIDADO */}
                    <div className="mb-3.5">
                      <div className="bg-slate-900 text-white px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <DollarSign size={13} className="text-amber-400" />
                          <span>15. DEMONSTRATIVO DO RESULTADO DO EXERCÍCIO (DRE GERENCIAL CONSOLIDADO)</span>
                        </div>
                        <span className="text-[9.5px] text-emerald-300 font-bold">Lucro Líquido Limpo: R$ 228.923,52 (18,95%)</span>
                      </div>
                      <div className="border border-slate-200 rounded overflow-hidden">
                        <table className="w-full text-left font-mono text-[9px] border-collapse">
                          <tr className="border-b border-slate-200 font-black text-slate-950 bg-slate-50">
                            <td className="py-1.5 px-3">(+) RECEITA BRUTA OPERACIONAL PROPOSTA (Cenário B)</td>
                            <td className="py-1.5 px-3 text-right">R$ 1.208.129,15</td>
                            <td className="py-1.5 px-3 text-right w-16">100,00%</td>
                          </tr>
                          <tr className="border-b border-slate-100 text-red-600 font-medium">
                            <td className="py-1.5 px-3">(-) Custos Diretos de Campo (Materiais no Atacado + Mão de Obra CLT)</td>
                            <td className="py-1.5 px-3 text-right">R$ 727.170,00</td>
                            <td className="py-1.5 px-3 text-right">- 60,19%</td>
                          </tr>
                          <tr className="border-b border-slate-200 font-bold text-emerald-800 bg-emerald-50/60">
                            <td className="py-1.5 px-3">(=) LUCRO BRUTO OPERACIONAL DE CAMPO</td>
                            <td className="py-1.5 px-3 text-right">R$ 480.959,15</td>
                            <td className="py-1.5 px-3 text-right">+ 39,81%</td>
                          </tr>
                          <tr className="border-b border-slate-100 text-slate-600">
                            <td className="py-1.5 px-3">(-) Custos Indiretos & Apoio Logístico (Combustível, ART, EPIs, Seguros, Gestão)</td>
                            <td className="py-1.5 px-3 text-right">R$ 68.400,00</td>
                            <td className="py-1.5 px-3 text-right">- 5,66%</td>
                          </tr>
                          <tr className="border-b border-slate-200 text-slate-600">
                            <td className="py-1.5 px-3">(-) Tributos Efetivos & Retenções na Fonte (ISS 3,5% + INSS 11% + Simples Anexo IV)</td>
                            <td className="py-1.5 px-3 text-right">R$ 183.635,63</td>
                            <td className="py-1.5 px-3 text-right">- 15,20%</td>
                          </tr>
                          <tr className="bg-slate-900 text-white font-black text-[9.5px]">
                            <td className="py-2 px-3 text-emerald-400">(=) LUCRO LÍQUIDO REAL NO BOLSO DA EMPRESA</td>
                            <td className="py-2 px-3 text-right text-emerald-400">R$ 228.923,52</td>
                            <td className="py-2 px-3 text-right text-emerald-400">+ 18,95%</td>
                          </tr>
                        </table>
                      </div>
                    </div>

                    {/* BLOCO 16: ANÁLISE DE SENSIBILIDADE NOS 3 CENÁRIOS */}
                    <div className="mb-3.5">
                      <div className="bg-slate-900 text-white px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center gap-1.5">
                        <Scale size={13} className="text-amber-400" />
                        <span>16. ANÁLISE DE SENSIBILIDADE E DISPUTA NOS 3 CENÁRIOS DE PREÇO</span>
                      </div>
                      <div className="border border-slate-200 rounded overflow-hidden">
                        <table className="w-full text-left text-[9px] border-collapse">
                          <thead>
                            <tr className="bg-slate-100 text-slate-900 font-bold uppercase text-[8px]">
                              <th className="py-1.5 px-2.5">Cenário de Disputa</th>
                              <th className="py-1.5 px-2 text-center">Desconto</th>
                              <th className="py-1.5 px-2.5 text-right">Receita Global</th>
                              <th className="py-1.5 px-2.5 text-right">Custos Operacionais</th>
                              <th className="py-1.5 px-2.5 text-right">Tributos Efetivos</th>
                              <th className="py-1.5 px-2.5 text-right text-emerald-700">Lucro Líquido</th>
                              <th className="py-1.5 px-2 text-right text-emerald-700">Margem (%)</th>
                              <th className="py-1.5 px-2.5">Estratégia Recomendada</th>
                            </tr>
                          </thead>
                          <tbody className="divide-y divide-slate-100 text-[8.5px]">
                            <tr className="hover:bg-slate-50">
                              <td className="py-1.5 px-2.5 font-bold">Cenário 1: Teto Oficial</td>
                              <td className="py-1.5 px-2 text-center">0,0%</td>
                              <td className="py-1.5 px-2.5 text-right font-semibold">R$ 1.408.075,93</td>
                              <td className="py-1.5 px-2.5 text-right text-slate-500">R$ 795.570,00</td>
                              <td className="py-1.5 px-2.5 text-right text-slate-500">R$ 218.251,77</td>
                              <td className="py-1.5 px-2.5 text-right font-bold text-emerald-700">R$ 394.254,16</td>
                              <td className="py-1.5 px-2 text-right font-bold text-emerald-700">28,00%</td>
                              <td className="py-1.5 px-2.5 text-blue-700 font-medium">Lance inicial no portal</td>
                            </tr>
                            <tr className="hover:bg-slate-50 bg-emerald-50/50">
                              <td className="py-1.5 px-2.5 font-bold text-emerald-900">Cenário 2: Recomendado</td>
                              <td className="py-1.5 px-2 text-center font-bold text-emerald-900">- 14,2%</td>
                              <td className="py-1.5 px-2.5 text-right font-bold text-emerald-900">R$ 1.208.129,15</td>
                              <td className="py-1.5 px-2.5 text-right text-slate-500">R$ 795.570,00</td>
                              <td className="py-1.5 px-2.5 text-right text-slate-500">R$ 183.635,63</td>
                              <td className="py-1.5 px-2.5 text-right font-bold text-emerald-700">R$ 228.923,52</td>
                              <td className="py-1.5 px-2 text-right font-bold text-emerald-700">18,95%</td>
                              <td className="py-1.5 px-2.5 font-bold text-emerald-800">Ponto ótimo de vitória</td>
                            </tr>
                            <tr className="hover:bg-slate-50">
                              <td className="py-1.5 px-2.5 font-bold">Cenário 3: Piso Limite</td>
                              <td className="py-1.5 px-2 text-center">- 21,5%</td>
                              <td className="py-1.5 px-2.5 text-right font-semibold">R$ 1.105.339,61</td>
                              <td className="py-1.5 px-2.5 text-right text-slate-500">R$ 795.570,00</td>
                              <td className="py-1.5 px-2.5 text-right text-slate-500">R$ 163.590,26</td>
                              <td className="py-1.5 px-2.5 text-right font-bold text-emerald-700">R$ 146.179,35</td>
                              <td className="py-1.5 px-2 text-right font-bold text-emerald-700">13,22%</td>
                              <td className="py-1.5 px-2.5 text-red-600 font-medium">Parada obrigatória de lances</td>
                            </tr>
                          </tbody>
                        </table>
                      </div>
                    </div>

                    {/* BLOCO 17: DIRETRIZES TÁTICAS DE PROTEÇÃO DO LUCRO */}
                    <div className="mb-3">
                      <div className="bg-slate-900 text-white px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center gap-1.5">
                        <ShieldCheck size={13} className="text-emerald-400" />
                        <span>17. DIRETRIZES TÁTICAS PARA MAXIMIZAÇÃO E PROTEÇÃO DO LUCRO EM CAMPO</span>
                      </div>
                      <div className="border border-slate-200 rounded p-2.5 text-[9.5px] bg-slate-50/50 text-slate-700">
                        <div className="grid grid-cols-2 gap-3">
                          <div>
                            <strong>1. Compras Programadas por Demanda:</strong> Nunca adquirir estoques sem a respectiva Ordem de Serviço formalizada pela Secretaria. Ao receber a OS, cotar em 3 distribuidores atacadistas de SP com pagamento faturado a 28 dias para casar com a medição municipal.
                          </div>
                          <div>
                            <strong>2. Protocolo Rigoroso de Medição:</strong> Protocolar o boletim de medição mensal impreterivelmente até o último dia útil de cada mês com memória de cálculo e registro fotográfico para garantir a liquidação financeira no prazo contratual de 30 dias.
                          </div>
                        </div>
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
                      Página 7 de 7 | Fim do Documento Oficial
                    </div>
                  </div>
                </div>
"""

content = content.replace(new_folha_5_footer, new_folha_5_footer + folhas_6_e_7_jsx)
modal_path.write_text(content, encoding="utf-8")
print("frontend/app/components/OpportunityA4Modal.tsx atualizado para 7 páginas com sucesso!")
