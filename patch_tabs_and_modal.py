with open('frontend/app/(system)/captacao-oportunidades/page.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Search tabs
target_control_bar = "{/* Control Bar: Search & Region Filters */}"
replacement_control_bar = """{/* Filtro de Auditoria de Aptidão Técnica (Base Forte / Delva Metais 350 m²) */}
      <div className={`p-4 rounded-2xl border transition-all no-print ${
        isDark ? "bg-slate-900/80 border-white/10" : "bg-white border-slate-200 shadow-sm"
      }`}>
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <ShieldCheck className={isDark ? "text-emerald-400" : "text-emerald-700"} size={20} />
            <div>
              <h3 className={`text-sm font-black ${isDark ? "text-white" : "text-slate-900"}`}>
                Filtro de Auditoria Técnica (Atestado Real Base Forte: 350 m² - Delva Metais)
              </h3>
              <p className={`text-xs ${isDark ? "text-slate-400" : "text-slate-600"}`}>
                Baseado no atestado emitido pela Delva Metais (Jaraguá do Sul/SC). Selecione o filtro abaixo:
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2 bg-slate-100 dark:bg-slate-800 p-1 rounded-xl">
            <button
              onClick={() => setFiltroAptidao("apto")}
              className={`px-3 py-1.5 rounded-lg text-xs font-black transition-all flex items-center gap-1.5 ${
                filtroAptidao === "apto"
                  ? "bg-emerald-600 text-white shadow-sm"
                  : isDark ? "text-slate-300 hover:text-white" : "text-slate-700 hover:text-slate-950"
              }`}
            >
              <CheckCircle2 size={14} className="text-emerald-300" />
              100% Aptas para Disputa (2)
            </button>
            <button
              onClick={() => setFiltroAptidao("inapto")}
              className={`px-3 py-1.5 rounded-lg text-xs font-black transition-all flex items-center gap-1.5 ${
                filtroAptidao === "inapto"
                  ? "bg-red-600 text-white shadow-sm"
                  : isDark ? "text-slate-300 hover:text-white" : "text-slate-700 hover:text-slate-950"
              }`}
            >
              <X size={14} className="text-red-300" />
              Descartadas pelo Escritório (11)
            </button>
            <button
              onClick={() => setFiltroAptidao("todas")}
              className={`px-3 py-1.5 rounded-lg text-xs font-black transition-all flex items-center gap-1.5 ${
                filtroAptidao === "todas"
                  ? "bg-blue-600 text-white shadow-sm"
                  : isDark ? "text-slate-300 hover:text-white" : "text-slate-700 hover:text-slate-950"
              }`}
            >
              Todas Auditadas (13)
            </button>
          </div>
        </div>
      </div>

      {/* Control Bar: Search & Region Filters */}"""

if target_control_bar in content:
    content = content.replace(target_control_bar, replacement_control_bar, 1)
    print("Replaced control bar!")
else:
    print("Could not find target_control_bar!")

# 2. Modal body banner
target_modal_body = '<div className="p-6 overflow-y-auto space-y-6 flex-1">'
replacement_modal_body = """<div className="p-6 overflow-y-auto space-y-6 flex-1">
              {/* Parecer de Auditoria Técnica Real */}
              {oportunidadeModal.motivo_aptidao && (
                <div className={`p-4 rounded-xl border flex items-start gap-3 ${
                  oportunidadeModal.status_aptidao === "APTO"
                    ? isDark ? "bg-emerald-950/40 border-emerald-500/40 text-emerald-200" : "bg-emerald-50 border-emerald-300 text-emerald-900"
                    : isDark ? "bg-red-950/40 border-red-500/40 text-red-200" : "bg-red-50 border-red-300 text-red-900"
                }`}>
                  {oportunidadeModal.status_aptidao === "APTO" ? (
                    <CheckCircle2 className="w-5 h-5 text-emerald-500 shrink-0 mt-0.5" />
                  ) : (
                    <X className="w-5 h-5 text-red-500 shrink-0 mt-0.5" />
                  )}
                  <div>
                    <h4 className="text-xs font-black uppercase tracking-wider">
                      {oportunidadeModal.status_aptidao === "APTO"
                        ? "PARECER TÉCNICO: 100% APTO PARA DISPUTA (CONFORME ATESTADO DELVA METAIS 350 M²)"
                        : "PARECER TÉCNICO: DESQUALIFICADO NA AUDITORIA (NÃO PARTICIPAR)"}
                    </h4>
                    <p className="text-xs mt-1 leading-relaxed font-medium">
                      {oportunidadeModal.motivo_aptidao}
                    </p>
                  </div>
                </div>
              )}"""

if target_modal_body in content:
    content = content.replace(target_modal_body, replacement_modal_body, 1)
    print("Replaced modal body!")
else:
    print("Could not find target_modal_body!")

with open('frontend/app/(system)/captacao-oportunidades/page.tsx', 'w', encoding='utf-8') as f:
    f.write(content)

print("Finished applying tabs and modal updates.")
