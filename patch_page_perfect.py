with open('frontend/app/(system)/captacao-oportunidades/page.tsx', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add filtroAptidao state
target_state = 'const [filtroDistancia, setFiltroDistancia] = useState<number>(600);'
replacement_state = """const [filtroDistancia, setFiltroDistancia] = useState<number>(600);
  const [filtroAptidao, setFiltroAptidao] = useState<string>("apto");"""

if target_state in content:
    content = content.replace(target_state, replacement_state, 1)

# 2. Update oportunidadesFiltradas to filter by filtroAptidao
target_filter = """  // Filtragem
  const oportunidadesFiltradas = useMemo(() => {
    return OPORTUNIDADES_DATA.filter((item) => {
      const matchBusca =
        item.orgao.toLowerCase().includes(busca.toLowerCase()) ||
        item.cidade.toLowerCase().includes(busca.toLowerCase()) ||
        item.edital.toLowerCase().includes(busca.toLowerCase()) ||
        item.objeto.toLowerCase().includes(busca.toLowerCase());

      const matchRegiao =
        filtroRegiao === "todas" ? true : item.regiao === filtroRegiao;

      const matchDistancia = item.distanciaKm <= filtroDistancia;

      return matchBusca && matchRegiao && matchDistancia;
    });
  }, [busca, filtroRegiao, filtroDistancia]);"""

replacement_filter = """  // Filtragem com Auditoria de Aptidão Técnica do Escritório
  const oportunidadesFiltradas = useMemo(() => {
    return OPORTUNIDADES_DATA.filter((item) => {
      const matchAptidao =
        filtroAptidao === "todas"
          ? true
          : filtroAptidao === "apto"
          ? item.status_aptidao === "APTO"
          : item.status_aptidao === "INAPTO";

      const matchBusca =
        item.orgao.toLowerCase().includes(busca.toLowerCase()) ||
        item.cidade.toLowerCase().includes(busca.toLowerCase()) ||
        item.edital.toLowerCase().includes(busca.toLowerCase()) ||
        item.objeto.toLowerCase().includes(busca.toLowerCase());

      const matchRegiao =
        filtroRegiao === "todas" ? true : item.regiao === filtroRegiao;

      const matchDistancia = item.distanciaKm <= filtroDistancia;

      return matchAptidao && matchBusca && matchRegiao && matchDistancia;
    });
  }, [busca, filtroRegiao, filtroDistancia, filtroAptidao]);"""

if target_filter in content:
    content = content.replace(target_filter, replacement_filter, 1)
else:
    print("WARNING: target_filter not found!")

# 3. Add Auditoria Tabs above Search bar
target_search = """      {/* Barra de Filtros e Busca */"""
replacement_search = """      {/* Filtro de Auditoria de Aptidão Técnica (Base Forte / Delva Metais 350 m²) */}
      <div className={`p-4 rounded-2xl border transition-all ${
        isDark ? "bg-slate-900/80 border-white/10" : "bg-white border-slate-200 shadow-sm"
      }`}>
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <ShieldCheck className={isDark ? "text-emerald-400" : "text-emerald-700"} size={20} />
            <div>
              <h3 className={`text-sm font-black ${isDark ? "text-white" : "text-slate-900"}`}>
                Filtro de Elegibilidade Técnica (Atestado Real: 350 m² - Delva Metais)
              </h3>
              <p className={`text-xs ${isDark ? "text-slate-400" : "text-slate-600"}`}>
                Filtre apenas as licitações com 100% de conformidade legal e risco zero de inabilitação.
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

      {/* Barra de Filtros e Busca */"""

if target_search in content:
    content = content.replace(target_search, replacement_search, 1)
else:
    print("WARNING: target_search not found!")

# 4. Update the Atestado cell in the Table
target_cell = """                  {/* Filtro Atestado */}
                  <td className="py-3 px-2.5 align-top whitespace-nowrap">
                    <div className={`flex items-center gap-1.5 font-black ${
                      isDark ? "text-emerald-400" : "text-emerald-800"
                    }`}>
                      <CheckCircle2 size={15} />
                      <span className="text-xs">100% OK</span>
                    </div>
                    <span className={`text-[10px] font-medium block mt-0.5 ${
                      isDark ? "text-slate-400" : "text-slate-700"
                    }`}>
                      350 m² cobre
                    </span>
                  </td>"""

replacement_cell = """                  {/* Auditoria Técnica do Atestado */}
                  <td className="py-3 px-2.5 align-top whitespace-nowrap">
                    {item.status_aptidao === "APTO" ? (
                      <div>
                        <div className={`flex items-center gap-1 font-black ${
                          isDark ? "text-emerald-400" : "text-emerald-800"
                        }`}>
                          <CheckCircle2 size={14} />
                          <span className="text-xs font-black">100% APTO</span>
                        </div>
                        <span className={`text-[10px] font-bold block mt-0.5 max-w-[130px] truncate ${
                          isDark ? "text-emerald-300" : "text-emerald-700"
                        }`} title={item.atestadoMetragemMinima}>
                          {item.atestadoMetragemMinima}
                        </span>
                      </div>
                    ) : (
                      <div>
                        <div className={`flex items-center gap-1 font-black ${
                          isDark ? "text-red-400" : "text-red-700"
                        }`}>
                          <X size={14} />
                          <span className="text-xs font-black">INAPTO</span>
                        </div>
                        <span className={`text-[10px] font-semibold block mt-0.5 max-w-[130px] truncate ${
                          isDark ? "text-red-400" : "text-red-600"
                        }`} title={item.motivo_aptidao}>
                          {item.atestadoMetragemMinima}
                        </span>
                      </div>
                    )}
                  </td>"""

if target_cell in content:
    content = content.replace(target_cell, replacement_cell, 1)
else:
    print("WARNING: target_cell not found!")

# 5. In Modal, add Banner with Motivo da Aptidão
target_modal_header = """            {/* Modal Body */}
            <div className="p-6 space-y-6">"""

replacement_modal_header = """            {/* Modal Body */}
            <div className="p-6 space-y-6">
              {/* Auditoria Técnica Real */}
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
                        ? "PARECER TÉCNICO: 100% APTO PARA DISPUTA (CONFORMIDADE COM ATESTADO DELVA METAIS)"
                        : "PARECER TÉCNICO: DESQUALIFICADO NA AUDITORIA (NÃO PARTICIPAR)"}
                    </h4>
                    <p className="text-xs mt-1 leading-relaxed font-medium">
                      {oportunidadeModal.motivo_aptidao}
                    </p>
                  </div>
                </div>
              )}"""

if target_modal_header in content:
    content = content.replace(target_modal_header, replacement_modal_header, 1)
else:
    print("WARNING: target_modal_header not found!")

with open('frontend/app/(system)/captacao-oportunidades/page.tsx', 'w', encoding='utf-8') as f:
    f.write(content)

print("Patch applied to page.tsx!")
