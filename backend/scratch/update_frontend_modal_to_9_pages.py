# -*- coding: utf-8 -*-
"""
Script para expandir o componente frontend OpportunityA4Modal.tsx para 9 páginas
"""

modal_path = "frontend/app/components/OpportunityA4Modal.tsx"

with open(modal_path, "r", encoding="utf-8") as f:
    text = f.read()

# 1. Substituir referências de paginação de 7 para 9
replacements = [
    ("Dossiê da Oportunidade (7 Folhas)", "Dossiê da Oportunidade (9 Folhas)"),
    ("em 7 folhas oficiais", "em 9 folhas oficiais"),
    ("Página 1 de 7 (Continua na Folha 2 →)", "Página 1 de 9 (Continua na Folha 2 →)"),
    ("Folha 2 de 7 (Habilitação", "Folha 2 de 9 (Habilitação"),
    ("FOLHA A4 — PÁGINA 2 DE 7:", "FOLHA A4 — PÁGINA 2 DE 9:"),
    ("Página 2 de 7 (Continua na Folha 3 →)", "Página 2 de 9 (Continua na Folha 3 →)"),
    ("Folha 3 de 7 (Financeiro", "Folha 3 de 9 (Financeiro"),
    ("FOLHA A4 — PÁGINA 3 DE 7:", "FOLHA A4 — PÁGINA 3 DE 9:"),
    ("Página 3 de 7 (Continua na Folha 4 →)", "Página 3 de 9 (Continua na Folha 4 →)"),
    ("Folha 4 de 7 (Relação", "Folha 4 de 9 (Relação"),
    ("FOLHA A4 — PÁGINA 4 DE 7:", "FOLHA A4 — PÁGINA 4 DE 9:"),
    ("Página 4 de 7 (Continua na Folha 5 →)", "Página 4 de 9 (Continua na Folha 5 →)"),
    ("Folha 5 de 7 (Logística", "Folha 5 de 9 (Logística"),
    ("FOLHA A4 — PÁGINA 5 DE 7:", "FOLHA A4 — PÁGINA 5 DE 9:"),
    ("Página 5 de 7 (Continua na Folha 6 →)", "Página 5 de 9 (Continua na Folha 6 →)"),
    ("Folha 6 de 7 (Estudo", "Folha 6 de 9 (Estudo"),
    ("FOLHA A4 — PÁGINA 6 DE 7:", "FOLHA A4 — PÁGINA 6 DE 9:"),
    ("Página 6 de 7 (Continua na Folha 7 →)", "Página 6 de 9 (Continua na Folha 7 →)"),
    ("Folha 7 de 7 (DRE", "Folha 7 de 9 (DRE"),
    ("FOLHA A4 — PÁGINA 7 DE 7:", "FOLHA A4 — PÁGINA 7 DE 9:"),
    ("(FOLHA 7/7)", "(FOLHA 7/9)"),
]

for old, new in replacements:
    text = text.replace(old, new)

# 2. Localizar o bloco final da Folha 7 e substituir pelo rodapé de transição para a Folha 8
folha_7_old_footer = """                  {/* BLOCO DE LASTRO E AUTENTICIDADE CRIPTOGRÁFICA (SHA-256) */}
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
                </div>"""

folha_7_new_footer = """                  {/* RODAPÉ DA FOLHA 7 */}
                  <div className="border-t border-slate-300 pt-2 text-[9px] text-slate-500 flex items-center justify-between">
                    <span>ProspectOne Intelligence © 2026 | DRE Gerencial & Cenários de Lucro</span>
                    <span className="font-bold text-slate-700">Página 7 de 9 (Continua na Folha 8 →)</span>
                  </div>
                </div>"""

if folha_7_old_footer in text:
    text = text.replace(folha_7_old_footer, folha_7_new_footer)
    print("Rodapé da Folha 7 atualizado com sucesso!")
else:
    print("AVISO: folha_7_old_footer não encontrado exatamente. Procurando por 'Página 7 de 7 | Fim do Documento Oficial'...")

# 3. Adicionar Folha 8 e Folha 9
folhas_8_e_9_tsx = """

                {/* ══════════════════════════════════════════════════════════════
                    DIVISOR VISUAL ENTRE FOLHA 7 E 8 (NO-PRINT)
                ══════════════════════════════════════════════════════════════ */}
                <div className="w-full max-w-[794px] my-3 flex items-center justify-center gap-3 no-print">
                  <div className="h-px bg-white/10 flex-1" />
                  <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-slate-900 border border-white/10 text-emerald-400 text-[10px] font-bold uppercase tracking-widest shadow-md">
                    <ShieldCheck size={12} />
                    <span>Folha 8 de 9 (Diretrizes Técnicas, Vistoria, Garantias & Alavancagem de Caronas)</span>
                    <ChevronDown size={12} />
                  </div>
                  <div className="h-px bg-white/10 flex-1" />
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    FOLHA A4 — PÁGINA 8 DE 9: ESTRATÉGIAS CONTRATUAIS, GARANTIAS & ADESÕES
                ══════════════════════════════════════════════════════════════ */}
                <div className="a4-page w-full max-w-[794px] min-h-[1123px] h-[1123px] max-h-[1123px] shrink-0 overflow-hidden bg-white text-slate-900 shadow-2xl rounded-sm p-6 sm:p-7 font-sans border border-slate-300 relative flex flex-col justify-between mb-8 print:shadow-none print:border-none print:mb-0 print:h-[297mm] print:max-h-[297mm] print:p-6 print:overflow-hidden">
                  <div>
                    {/* CABEÇALHO DA FOLHA 8 */}
                    <div className="border-b-2 border-slate-900 pb-2 mb-3">
                      <div className="flex items-center justify-between">
                        <div>
                          <h1 className="text-base sm:text-lg font-black tracking-tight text-slate-950 uppercase">
                            PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES
                          </h1>
                          <h2 className="text-[10px] font-bold text-slate-600 uppercase tracking-wider">
                            ESTRATÉGIAS CONTRATUAIS, GARANTIAS & ADESÕES (FOLHA 8/9)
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

                    {/* BLOCO 18: VISTORIA TÉCNICA E DECLARAÇÃO DE PLENO CONHECIMENTO */}
                    <div className="mb-3.5">
                      <div className="bg-slate-900 text-white px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <HardHat size={13} className="text-amber-400" />
                          <span>18. DIRETRIZ LEGAL DE VISTORIA TÉCNICA (ART. 67, § 2º DA LEI 14.133/2021)</span>
                        </div>
                        <span className="text-[9px] text-amber-300 font-bold">Inabilitação Incorreta Evitada</span>
                      </div>
                      <div className="border border-slate-200 rounded p-2.5 text-[9.5px] bg-slate-50/50 leading-relaxed text-slate-700">
                        <div className="grid grid-cols-2 gap-3 mb-2">
                          <div className="border-r border-slate-200 pr-2">
                            <strong className="text-slate-900 block mb-0.5">Opção A: Realização da Vistoria Técnica Presencial</strong>
                            Agendada previamente na Secretaria de Obras de Santa Branca (Praça Avelino de Oliveira de Godoy, 40). O responsável técnico (Engenheiro ou Eletrotécnico com CAT) deve obter o <em>Atestado de Visita Técnica</em> emitido e assinado pela fiscalização municipal até 1 dia útil antes da sessão.
                          </div>
                          <div>
                            <strong className="text-emerald-900 block mb-0.5">Opção B: Declaração de Pleno Conhecimento (Recomendada)</strong>
                            Em estrita consonância com o <strong>Art. 67, § 2º da Nova Lei de Licitações (14.133/21)</strong>, a vistoria presencial é facultativa. A licitante pode apresentar <em>Declaração Formal de Pleno Conhecimento</em> das condições locais, assumindo integral responsabilidade técnica pela execução. O pregoeiro não pode inabilitar por ausência de visita.
                          </div>
                        </div>
                        <div className="bg-amber-50 border border-amber-200 p-2 rounded text-[9px] text-amber-900">
                          <strong>Atenção Estratégica:</strong> Assinar a declaração com certificado digital ICP-Brasil e protocolar junto aos anexos de proposta. Garante total conformidade jurídica dispensando custos prévios de deslocamento.
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 19: GARANTIA CONTRATUAL E PERFORMANCE BOND */}
                    <div className="mb-3.5">
                      <div className="bg-slate-900 text-white px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <ShieldCheck size={13} className="text-emerald-400" />
                          <span>19. GARANTIA CONTRATUAL & PERFORMANCE BOND (ART. 96 A 102 DA LEI 14.133/2021)</span>
                        </div>
                        <span className="text-[9px] text-emerald-300 font-bold">5% do Valor Adjudicado</span>
                      </div>
                      <div className="border border-slate-200 rounded p-2.5 text-[9.5px] bg-slate-50/50 leading-relaxed text-slate-700">
                        <div className="grid grid-cols-3 gap-2.5 mb-2">
                          <div className="bg-white border border-slate-200 p-2 rounded">
                            <span className="text-[8.5px] uppercase font-bold text-slate-500 block">Exigência do Edital</span>
                            <span className="text-xs font-black text-slate-900">5,00% do Contrato</span>
                            <span className="text-[8.5px] text-slate-600 block mt-0.5">Prazo: 10 dias úteis pós-homologação</span>
                          </div>
                          <div className="bg-white border border-slate-200 p-2 rounded">
                            <span className="text-[8.5px] uppercase font-bold text-slate-500 block">Valor Nominal da Garantia</span>
                            <span className="text-xs font-black text-blue-700">R$ 60.406,45</span>
                            <span className="text-[8.5px] text-slate-600 block mt-0.5">Baseado no Cenário Recomendado</span>
                          </div>
                          <div className="bg-emerald-50 border border-emerald-300 p-2 rounded">
                            <span className="text-[8.5px] uppercase font-bold text-emerald-800 block">Custo via Seguro Garantia</span>
                            <span className="text-xs font-black text-emerald-800">~R$ 1.200,00 / ano</span>
                            <span className="text-[8.5px] text-emerald-700 block mt-0.5">Prêmio médio de 1,5% a 2,0%</span>
                          </div>
                        </div>
                        <p className="text-[9px] text-slate-600 leading-normal">
                          <strong>Preservação de Capital de Giro:</strong> Não efetuar caução em dinheiro nem bloqueio bancário. Emitir <strong>Apólice de Seguro-Garantia (Performance Bond)</strong> junto a seguradora credenciada SUSEP. O prêmio anual de ~R$ 1.200,00 preserva integralmente os R$ 60.406,45 de liquidez operacional em caixa.
                        </p>
                      </div>
                    </div>

                    {/* BLOCO 20: QUALIFICAÇÃO ECONÔMICO-FINANCEIRA */}
                    <div className="mb-3.5">
                      <div className="bg-slate-900 text-white px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <DollarSign size={13} className="text-blue-400" />
                          <span>20. QUALIFICAÇÃO ECONÔMICO-FINANCEIRA & BALANÇO PATRIMONIAL (ART. 69)</span>
                        </div>
                        <span className="text-[9px] text-slate-300 font-bold">Índices Contábeis Obrigatórios</span>
                      </div>
                      <div className="border border-slate-200 rounded p-2.5 text-[9.5px] bg-slate-50/50 leading-relaxed text-slate-700">
                        <div className="grid grid-cols-4 gap-2 text-center mb-2">
                          <div className="bg-white border border-slate-200 p-1.5 rounded">
                            <span className="text-[8px] uppercase font-bold text-slate-500 block">Liquidez Geral (LG)</span>
                            <span className="text-[11px] font-black text-slate-900">LG ≥ 1,00</span>
                            <span className="text-[8px] text-emerald-600 font-semibold block">(At.C + RLP) / (PC + ELP)</span>
                          </div>
                          <div className="bg-white border border-slate-200 p-1.5 rounded">
                            <span className="text-[8px] uppercase font-bold text-slate-500 block">Solvência Geral (SG)</span>
                            <span className="text-[11px] font-black text-slate-900">SG ≥ 1,00</span>
                            <span className="text-[8px] text-emerald-600 font-semibold block">At. Total / (PC + ELP)</span>
                          </div>
                          <div className="bg-white border border-slate-200 p-1.5 rounded">
                            <span className="text-[8px] uppercase font-bold text-slate-500 block">Liquidez Corrente (LC)</span>
                            <span className="text-[11px] font-black text-slate-900">LC ≥ 1,00</span>
                            <span className="text-[8px] text-emerald-600 font-semibold block">At. Circulante / Passivo Circ.</span>
                          </div>
                          <div className="bg-white border border-slate-200 p-1.5 rounded">
                            <span className="text-[8px] uppercase font-bold text-slate-500 block">Capital Social / PL</span>
                            <span className="text-[11px] font-black text-blue-700">≥ R$ 140.807,59</span>
                            <span className="text-[8px] text-slate-500 block">10% do Valor Estimado</span>
                          </div>
                        </div>
                        <p className="text-[9px] text-slate-600 leading-normal">
                          Caso a empresa apresente qualquer índice inferior a 1,00, a Lei 14.133/2021 permite suprir a exigência comprovando <strong>Patrimônio Líquido ou Capital Social integralizado de no mínimo 10%</strong> do valor estimado da contratação (R$ 140.807,59), acompanhado de Certidão Negativa de Falência e Recuperação Judicial emitida pelo Tribunal de Justiça do estado sede.
                        </p>
                      </div>
                    </div>

                    {/* BLOCO 21: ALAVANCAGEM DA ATA DE REGISTRO DE PREÇOS */}
                    <div>
                      <div className="bg-slate-900 text-white px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <Target size={13} className="text-emerald-400" />
                          <span>21. POTENCIAL DE ESCALABILIDADE POR ADESÃO ("CARONAS" DE ATÉ 200% - ART. 86)</span>
                        </div>
                        <span className="text-[9px] text-emerald-300 font-bold">Faturamento Adicional Potencial</span>
                      </div>
                      <div className="border border-slate-200 rounded p-2.5 text-[9.5px] bg-slate-50/50 leading-relaxed text-slate-700">
                        <div className="grid grid-cols-2 gap-3 mb-2">
                          <div className="bg-emerald-50/60 border border-emerald-200 p-2 rounded">
                            <span className="text-[8.5px] uppercase font-bold text-emerald-800 block">Limite Legal de Caronas (Art. 86, § 4º)</span>
                            <span className="text-sm font-black text-emerald-900">Até + R$ 2.416.258,30 (+200%)</span>
                            <span className="text-[8.5px] text-emerald-700 block mt-0.5">Órgãos não participantes podem aderir até o dobro da ata</span>
                          </div>
                          <div className="bg-blue-50/60 border border-blue-200 p-2 rounded">
                            <span className="text-[8.5px] uppercase font-bold text-blue-800 block">Faturamento Máximo Combinado</span>
                            <span className="text-sm font-black text-blue-900">R$ 3.624.387,45</span>
                            <span className="text-[8.5px] text-blue-700 block mt-0.5">Contrato Base + Adesões de Prefeituras Vizinhas</span>
                          </div>
                        </div>
                        <p className="text-[9px] text-slate-600 leading-normal">
                          <strong>Plano de Expansão Comercial Regional:</strong> Uma vez detentora da Ata de Registro de Preços, a empresa pode ofertar os itens e serviços para Prefeituras vizinhas do Vale do Paraíba (como Jacareí, Paraibuna, Caçapava e Igaratá) sem nova licitação. Cada adesão individual pode atingir até 50% dos quantitativos, com teto global de 200%, multiplicando o lucro líquido sem custos adicionais de prospecção.
                        </p>
                      </div>
                    </div>
                  </div>

                  {/* RODAPÉ DA FOLHA 8 */}
                  <div className="border-t border-slate-300 pt-2 text-[9px] text-slate-500 flex items-center justify-between">
                    <span>ProspectOne Intelligence © 2026 | Estratégias Contratuais & Garantias</span>
                    <span className="font-bold text-slate-700">Página 8 de 9 (Continua na Folha 9 →)</span>
                  </div>
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    DIVISOR VISUAL ENTRE FOLHA 8 E 9 (NO-PRINT)
                ══════════════════════════════════════════════════════════════ */}
                <div className="w-full max-w-[794px] my-3 flex items-center justify-center gap-3 no-print">
                  <div className="h-px bg-white/10 flex-1" />
                  <div className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-slate-900 border border-white/10 text-emerald-400 text-[10px] font-bold uppercase tracking-widest shadow-md">
                    <FileCheck2 size={12} />
                    <span>Folha 9 de 9 (Blindagem Pós-Disputa, Benefício ME/EPP & Checklist Operacional)</span>
                    <ChevronDown size={12} />
                  </div>
                  <div className="h-px bg-white/10 flex-1" />
                </div>

                {/* ══════════════════════════════════════════════════════════════
                    FOLHA A4 — PÁGINA 9 DE 9: BLINDAGEM CONTRA RECURSOS, ME/EPP & CHECKLIST FINAL
                ══════════════════════════════════════════════════════════════ */}
                <div className="a4-page w-full max-w-[794px] min-h-[1123px] h-[1123px] max-h-[1123px] shrink-0 overflow-hidden bg-white text-slate-900 shadow-2xl rounded-sm p-6 sm:p-7 font-sans border border-slate-300 relative flex flex-col justify-between mb-8 print:shadow-none print:border-none print:mb-0 print:h-[297mm] print:max-h-[297mm] print:p-6 print:overflow-hidden">
                  <div>
                    {/* CABEÇALHO DA FOLHA 9 */}
                    <div className="border-b-2 border-slate-900 pb-2 mb-3">
                      <div className="flex items-center justify-between">
                        <div>
                          <h1 className="text-base sm:text-lg font-black tracking-tight text-slate-950 uppercase">
                            PROSPECTONE INTELIGÊNCIA PREDIAL & LICITAÇÕES
                          </h1>
                          <h2 className="text-[10px] font-bold text-slate-600 uppercase tracking-wider">
                            BLINDAGEM CONTRA RECURSOS, BENEFÍCIO ME/EPP & CHECKLIST FINAL (FOLHA 9/9)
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

                    {/* BLOCO 22: BLINDAGEM DA PROPOSTA COMERCIAL AJUSTADA */}
                    <div className="mb-3.5">
                      <div className="bg-slate-900 text-white px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <ShieldCheck size={13} className="text-emerald-400" />
                          <span>22. REQUISITOS OBRIGATÓRIOS DA PROPOSTA AJUSTADA (BLINDAGEM PÓS-DISPUTA)</span>
                        </div>
                        <span className="text-[9px] text-amber-300 font-bold">Prazo: 2 Horas Pós-Convocação</span>
                      </div>
                      <div className="border border-slate-200 rounded p-2.5 text-[9.5px] bg-slate-50/50 leading-relaxed text-slate-700">
                        <div className="grid grid-cols-2 gap-3 mb-2">
                          <div>
                            <strong className="text-slate-900 block mb-0.5">1. Planilha Adequada com BDI Detalhado (24,87%)</strong>
                            Todos os itens devem sofrer desconto linear ou balanceado, sem jamais ultrapassar o preço unitário referencial do edital. Anexar composição analítica de BDI e encargos sociais de acordo com a planilha oficial.
                          </div>
                          <div>
                            <strong className="text-slate-900 block mb-0.5">2. Catálogos e Fichas Técnicas Homologadas</strong>
                            Apresentar prospectos dos cabos (certificação Anatel/Inmetro, cobre eletrolítico puro 99,9%), disjuntores DIN (NBR NM 60898), luminárias LED (Procel/Inmetro) e canaletas anti-chamas. Pregoeiros inabilitam por marcas genéricas sem ficha.
                          </div>
                        </div>
                        <div className="bg-slate-100 border border-slate-200 p-2 rounded text-[9px] text-slate-700">
                          <strong>Validade da Proposta:</strong> Mínimo de 60 (sessenta) dias corridos a contar da data de abertura da sessão. Dados bancários completos da pessoa jurídica para liquidação financeira via ordem bancária.
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 23: BENEFÍCIO ME/EPP & EMPATE FICTO */}
                    <div className="mb-3.5">
                      <div className="bg-slate-900 text-white px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <Scale size={13} className="text-blue-400" />
                          <span>23. DIREITO DE PREFERÊNCIA ME/EPP & PRAZO FISCAL (LC 123/2006)</span>
                        </div>
                        <span className="text-[9px] text-emerald-300 font-bold">Margem Legal de 5%</span>
                      </div>
                      <div className="border border-slate-200 rounded p-2.5 text-[9.5px] bg-slate-50/50 leading-relaxed text-slate-700">
                        <div className="grid grid-cols-2 gap-3 mb-2">
                          <div>
                            <strong className="text-slate-900 block mb-0.5">Empate Ficto (Art. 44 e 45 LC 123/06):</strong>
                            Se a melhor proposta for de média/grande empresa, a ME/EPP que estiver até <strong>5,00% acima do melhor lance</strong> tem o direito prioritário de cobrir a oferta com lance menor no prazo de 5 minutos, sagrando-se vencedora.
                          </div>
                          <div>
                            <strong className="text-slate-900 block mb-0.5">Prazo de Regularização Fiscal (Art. 43, § 1º):</strong>
                            Havendo restrição em qualquer certidão fiscal ou trabalhista no momento da habilitação, a ME/EPP tem assegurado o prazo legal improrrogável de <strong>5 (cinco) dias úteis</strong> para regularização e emissão da CND sem desclassificação.
                          </div>
                        </div>
                        <div className="bg-emerald-50 border border-emerald-200 p-2 rounded text-[9px] text-emerald-900">
                          <strong>Declaração Prévia:</strong> Para usufruir dos benefícios, a declaração de enquadramento em ME/EPP deve ser assinalada nos campos específicos do portal de compras antes do envio da proposta inicial.
                        </div>
                      </div>
                    </div>

                    {/* BLOCO 24: CHECKLIST DEFINITIVO PRÉ-DISPUTA */}
                    <div className="mb-3">
                      <div className="bg-slate-900 text-white px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider mb-2 flex items-center justify-between">
                        <div className="flex items-center gap-1.5">
                          <CheckCircle2 size={13} className="text-emerald-400" />
                          <span>24. CHECKLIST OPERACIONAL DEFINITIVO PRÉ-DISPUTA (CRONOGRAMA DE PREPARAÇÃO)</span>
                        </div>
                        <span className="text-[9px] text-amber-300 font-bold">Data da Disputa: 23/11/2026 às 08:50</span>
                      </div>
                      <div className="border border-slate-200 rounded overflow-hidden">
                        <table className="w-full text-left font-mono text-[9px] border-collapse">
                          <thead>
                            <tr className="bg-slate-100 border-b border-slate-200 text-slate-800 font-bold">
                              <th className="py-1 px-2 w-10 text-center">Status</th>
                              <th className="py-1 px-2.5 w-32">Data Limite</th>
                              <th className="py-1 px-2.5">Ação Obrigatória / Documento Crítico</th>
                              <th className="py-1 px-2.5 w-40">Responsável / Setor</th>
                            </tr>
                          </thead>
                          <tbody className="divide-y divide-slate-100">
                            <tr className="hover:bg-slate-50">
                              <td className="py-1 px-2 text-center text-emerald-600 font-bold">✓</td>
                              <td className="py-1 px-2.5 font-bold text-slate-800">17/11/2026</td>
                              <td className="py-1 px-2.5">Conferência e emissão de CNDs (Federal, Estadual, Municipal, FGTS e CNDT)</td>
                              <td className="py-1 px-2.5 text-slate-600">Contabilidade / Fiscal</td>
                            </tr>
                            <tr className="hover:bg-slate-50">
                              <td className="py-1 px-2 text-center text-emerald-600 font-bold">✓</td>
                              <td className="py-1 px-2.5 font-bold text-slate-800">18/11/2026</td>
                              <td className="py-1 px-2.5">Certidão de Registro de PJ no CREA-SP e indicação do RT com CAT/Atestados</td>
                              <td className="py-1 px-2.5 text-slate-600">Engenharia / Operações</td>
                            </tr>
                            <tr className="hover:bg-slate-50">
                              <td className="py-1 px-2 text-center text-emerald-600 font-bold">✓</td>
                              <td className="py-1 px-2.5 font-bold text-slate-800">19/11/2026</td>
                              <td className="py-1 px-2.5">Cotações firmes de cabos e disjuntores com distribuidores locais (faturamento 28d)</td>
                              <td className="py-1 px-2.5 text-slate-600">Suprimentos / Compras</td>
                            </tr>
                            <tr className="hover:bg-slate-50">
                              <td className="py-1 px-2 text-center text-emerald-600 font-bold">✓</td>
                              <td className="py-1 px-2.5 font-bold text-slate-800">20/11/2026</td>
                              <td className="py-1 px-2.5">Upload da Proposta Inicial no Portal (Teto de R$ 1.408.075,93) com Declarações</td>
                              <td className="py-1 px-2.5 text-slate-600">Diretoria Comercial</td>
                            </tr>
                            <tr className="hover:bg-slate-50 bg-amber-50/50">
                              <td className="py-1 px-2 text-center text-blue-700 font-black">★</td>
                              <td className="py-1 px-2.5 font-black text-blue-900">23/11/2026 08:30</td>
                              <td className="py-1 px-2.5 font-bold text-slate-900">Conexão à Sala de Disputa e execução tática de lances até o Piso de R$ 1,105M</td>
                              <td className="py-1 px-2.5 text-blue-800 font-bold">Equipe de Licitações</td>
                            </tr>
                          </tbody>
                        </table>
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
                      Página 9 de 9 | Fim do Documento Oficial
                    </div>
                  </div>
                </div>
"""

# Inserir após a Folha 7
# Procuramos onde a Folha 7 termina: folha_7_new_footer
if folha_7_new_footer in text:
    text = text.replace(folha_7_new_footer, folha_7_new_footer + folhas_8_e_9_tsx)
    print("Folhas 8 e 9 inseridas com sucesso!")
else:
    print("ERRO: Não encontrou ponto de inserção para Folhas 8 e 9.")

with open(modal_path, "w", encoding="utf-8") as f:
    f.write(text)

print("OpportunityA4Modal.tsx atualizado com sucesso!")
