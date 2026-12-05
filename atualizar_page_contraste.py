import json

with open('dados_20_obras.json', 'r', encoding='utf-8') as f:
    obras_json = f.read()

template = """\"use client\";

import React, { useState, useMemo, useEffect } from "react";
import {
  Compass,
  FileText,
  Download,
  ExternalLink,
  MapPin,
  Calendar,
  CheckCircle2,
  DollarSign,
  Truck,
  Building,
  Filter,
  Search,
  ChevronRight,
  TrendingUp,
  Clock,
  Layers,
  FileSpreadsheet,
  Maximize2,
  X,
  FileCheck,
  ShieldCheck,
  Fuel,
  Info,
  Printer,
  Sun,
  Moon,
  FileDown
} from "lucide-react";

interface DocumentoAnexo {
  nome: string;
  tipo: "Edital" | "ETP" | "TR" | "Memorial" | "Planilha" | "Cronograma" | "Projeto" | "Dossie" | "Outro";
  arquivo: string;
  tamanho?: string;
}

interface OportunidadeObra {
  id: string;
  num?: string;
  orgao: string;
  orgaoCurto: string;
  cidade: string;
  estado: string;
  regiao: "Grande SP / ABC" | "Vale do Paraíba" | "Sorocaba" | "Litoral SP" | "Interior SP";
  distanciaKm: number;
  tempoEstimado: string;
  custoLogisticoEstimado: number;
  edital: string;
  processo: string;
  objeto: string;
  valorEstimado: number;
  prazoSessao: string;
  site: "COMPRAS GOV" | "BLL COMPRAS" | "BNC" | "BEC SP" | "PRESENCIAL";
  urlSite?: string;
  uasg?: string;
  pasta: string;
  atestadoMetragemMinima: string;
  atestadoStatus: "100% Compatível (350 m²)" | "Compatível por Fracionamento";
  capitalSocialExigido: number;
  capitalSocialStatus: "100% Homologado (R$ 500k)";
  enquadramentoMeEpp: string;
  cenariosLucro: {
    minimo: { margem: string; valor: number };
    medio: { margem: string; valor: number };
    maximo: { margem: string; valor: number };
  };
  documentos: DocumentoAnexo[];
}

const SEDE_BASE_FORTE = "Rua Irmã Gabriela, 51, Sala 2 - Cidade Monções, São Paulo/SP - CEP 04571-130";
const CNPJ_BASE_FORTE = "66.646.535/0001-42";
const IE_BASE_FORTE = "159.645.880.119";

const OPORTUNIDADES_DATA: OportunidadeObra[] = __OBRAS_JSON__;

export default function CaptacaoOportunidades() {
  const [busca, setBusca] = useState("");
  const [filtroRegiao, setFiltroRegiao] = useState<string>("todas");
  const [filtroDistancia, setFiltroDistancia] = useState<number>(500);
  const [oportunidadeModal, setOportunidadeModal] = useState<OportunidadeObra | null>(null);
  const [isDark, setIsDark] = useState(true);

  // Sincronizar tema com localStorage e evento global
  useEffect(() => {
    const currentTheme = localStorage.getItem("theme");
    const isLightTheme = currentTheme === "light" || document.documentElement.classList.contains("light");
    setIsDark(!isLightTheme);

    const handleThemeChange = () => {
      const updatedTheme = localStorage.getItem("theme");
      setIsDark(updatedTheme !== "light");
    };

    window.addEventListener("themechange", handleThemeChange);
    return () => window.removeEventListener("themechange", handleThemeChange);
  }, []);

  const toggleTheme = () => {
    const nextDark = !isDark;
    setIsDark(nextDark);
    if (nextDark) {
      document.documentElement.classList.remove("light");
      document.documentElement.setAttribute("data-theme", "dark");
      localStorage.setItem("theme", "dark");
    } else {
      document.documentElement.classList.add("light");
      document.documentElement.setAttribute("data-theme", "light");
      localStorage.setItem("theme", "light");
    }
    window.dispatchEvent(new Event("themechange"));
  };

  // Impressão A4 Paisagem da lista
  const handlePrint = () => {
    document.body.classList.add("printing-captacao");
    window.print();
    setTimeout(() => {
      document.body.classList.remove("printing-captacao");
    }, 1000);
  };

  const handleDownloadPdf = () => {
    handlePrint();
  };

  // Filtragem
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
  }, [busca, filtroRegiao, filtroDistancia]);

  // Cálculos consolidados
  const valorTotalOportunidades = useMemo(() => {
    return OPORTUNIDADES_DATA.reduce((acc, curr) => acc + curr.valorEstimado, 0);
  }, []);

  const lucroTotalMedio = useMemo(() => {
    return OPORTUNIDADES_DATA.reduce((acc, curr) => acc + curr.cenariosLucro.medio.valor, 0);
  }, []);

  const formatarMoeda = (val: number) => {
    return val.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
  };

  const getDocUrl = (pasta: string, arquivo: string) => {
    return `/api/documentos-oportunidade?folder=${encodeURIComponent(pasta)}&file=${encodeURIComponent(arquivo)}`;
  };

  return (
    <div className="space-y-8 animate-fadeIn">
      {/* Printable Official Header (Apenas visível na impressão A4) */}
      <div className="hidden print:block mb-4 border-b-2 border-slate-900 pb-3">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-lg font-black text-slate-900 tracking-tight">
              BASE FORTE ENGENHARIA — PAINEL DE CAPTAÇÃO DE OPORTUNIDADES (2026)
            </h1>
            <p className="text-[10px] text-slate-800 mt-0.5">
              <strong>CNPJ:</strong> {CNPJ_BASE_FORTE} | <strong>IE:</strong> {IE_BASE_FORTE} | <strong>Sede:</strong> {SEDE_BASE_FORTE}
            </p>
          </div>
          <div className="text-right text-[10px] text-slate-800">
            <p><strong>Emissão:</strong> {new Date().toLocaleDateString("pt-BR")}</p>
            <p><strong>Total de Obras:</strong> {OPORTUNIDADES_DATA.length} | <strong>Volume Global:</strong> {formatarMoeda(valorTotalOportunidades)}</p>
          </div>
        </div>
      </div>

      {/* Top Header Card */}
      <div className={`relative overflow-hidden rounded-3xl p-6 lg:p-8 shadow-2xl transition-all duration-300 no-print ${
        isDark
          ? "bg-gradient-to-r from-slate-900 via-slate-950 to-slate-900 border border-yellow-400/20"
          : "bg-white border border-slate-300 text-slate-950 shadow-md"
      }`}>
        <div className="absolute top-0 right-0 w-96 h-96 bg-yellow-400/5 rounded-full blur-3xl pointer-events-none" />
        
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6 relative z-10">
          <div>
            <div className="flex items-center gap-3 mb-2">
              <span className={`p-2.5 rounded-xl border shadow-inner ${
                isDark ? "bg-yellow-400/10 text-yellow-400 border-yellow-400/20" : "bg-amber-100 text-amber-900 border-amber-300"
              }`}>
                <Compass size={24} />
              </span>
              <span className={`text-xs uppercase font-black tracking-widest px-3 py-1 rounded-full border ${
                isDark ? "text-yellow-400 bg-yellow-400/10 border-yellow-400/30" : "text-amber-900 bg-amber-100 border-amber-300"
              }`}>
                Radar de Licitações 2026 • Ordenado por Data
              </span>
            </div>
            <h1 className={`text-3xl lg:text-4xl font-black tracking-tight ${
              isDark ? "text-white" : "text-slate-950"
            }`}>
              Captação de <span className={isDark ? "text-yellow-400" : "text-amber-600"}>Oportunidades</span>
            </h1>
            <p className={`text-sm mt-1 max-w-2xl font-medium ${
              isDark ? "text-slate-400" : "text-slate-700"
            }`}>
              Central de monitoramento de editais de obras de pintura predial auditados para a{" "}
              <strong className={isDark ? "text-white font-bold" : "text-slate-950 font-black"}>Base Forte Engenharia</strong>.
              Todas as 20 oportunidades organizadas da sessão mais próxima para a mais distante.
            </p>
            <div className={`mt-3 flex items-center gap-2 text-xs w-fit px-3 py-1.5 rounded-lg border font-medium ${
              isDark ? "text-slate-300 bg-slate-800/60 border-white/5" : "text-slate-800 bg-slate-100 border-slate-300 shadow-sm"
            }`}>
              <MapPin size={14} className={isDark ? "text-yellow-400 shrink-0" : "text-amber-600 shrink-0"} />
              <span>
                <strong>Sede de Origem Logística:</strong> {SEDE_BASE_FORTE}
              </span>
            </div>
          </div>

          {/* Quick Metrics & Actions Bar */}
          <div className="flex flex-col gap-3">
            {/* Action Buttons: Imprimir A4, Baixar PDF, Alternar Tema */}
            <div className="flex items-center gap-2 self-start lg:self-end">
              <button
                onClick={handlePrint}
                className={`flex items-center gap-2 px-3.5 py-2 rounded-xl font-black text-xs transition-all shadow-sm active:scale-95 border ${
                  isDark
                    ? "bg-slate-800 hover:bg-slate-700 text-white border-white/10"
                    : "bg-slate-100 hover:bg-slate-200 text-slate-900 border-slate-300"
                }`}
                title="Imprimir Lista Completa no Formato A4 Paisagem"
              >
                <Printer size={15} className={isDark ? "text-yellow-400" : "text-amber-600"} />
                <span>Imprimir A4</span>
              </button>

              <button
                onClick={handleDownloadPdf}
                className="flex items-center gap-2 px-3.5 py-2 rounded-xl bg-yellow-400 hover:bg-yellow-300 text-slate-950 font-black text-xs transition-all shadow-md shadow-yellow-400/20 active:scale-95"
                title="Baixar Tabela Oficial em PDF"
              >
                <FileDown size={15} />
                <span>Baixar PDF</span>
              </button>

              <button
                onClick={toggleTheme}
                className={`p-2 rounded-xl border transition-all active:scale-95 ${
                  isDark
                    ? "bg-slate-800 hover:bg-slate-700 text-yellow-400 border-white/10"
                    : "bg-slate-100 hover:bg-slate-200 text-slate-900 border-slate-300 shadow-sm"
                }`}
                title={isDark ? "Mudar para Modo Claro" : "Mudar para Modo Escuro"}
              >
                {isDark ? <Sun size={17} /> : <Moon size={17} />}
              </button>
            </div>

            {/* Metrics */}
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
              <div className={`border rounded-2xl p-4 flex flex-col justify-center ${
                isDark ? "bg-slate-900/80 border-yellow-400/15" : "bg-slate-50 border-slate-300 shadow-sm"
              }`}>
                <span className={`text-xs font-black uppercase tracking-wider ${
                  isDark ? "text-slate-400" : "text-slate-700"
                }`}>
                  Pipeline Auditado
                </span>
                <span className={`text-2xl font-black mt-1 ${
                  isDark ? "text-white" : "text-slate-950"
                }`}>
                  {OPORTUNIDADES_DATA.length} Obras
                </span>
                <span className={`text-[10px] font-black mt-0.5 flex items-center gap-1 ${
                  isDark ? "text-emerald-400" : "text-emerald-800"
                }`}>
                  <CheckCircle2 size={12} /> 100% Habilitadas
                </span>
              </div>

              <div className={`border rounded-2xl p-4 flex flex-col justify-center ${
                isDark ? "bg-slate-900/80 border-yellow-400/15" : "bg-slate-50 border-slate-300 shadow-sm"
              }`}>
                <span className={`text-xs font-black uppercase tracking-wider ${
                  isDark ? "text-slate-400" : "text-slate-700"
                }`}>
                  Volume Estimado
                </span>
                <span className={`text-xl font-black mt-1 ${
                  isDark ? "text-yellow-400" : "text-amber-700"
                }`}>
                  {formatarMoeda(valorTotalOportunidades)}
                </span>
                <span className={`text-[10px] font-bold mt-0.5 ${
                  isDark ? "text-slate-400" : "text-slate-600"
                }`}>
                  Valores Oficiais SP
                </span>
              </div>

              <div className={`col-span-2 sm:col-span-1 border rounded-2xl p-4 flex flex-col justify-center ${
                isDark 
                  ? "bg-gradient-to-br from-emerald-950/40 to-slate-900/80 border-emerald-500/20" 
                  : "bg-emerald-50 border-emerald-300 shadow-sm"
              }`}>
                <span className={`text-xs font-black uppercase tracking-wider flex items-center gap-1 ${
                  isDark ? "text-emerald-400" : "text-emerald-900"
                }`}>
                  <TrendingUp size={14} /> Lucro Médio Prev.
                </span>
                <span className={`text-xl font-black mt-1 ${
                  isDark ? "text-emerald-300" : "text-emerald-900"
                }`}>
                  {formatarMoeda(lucroTotalMedio)}
                </span>
                <span className={`text-[10px] font-bold mt-0.5 ${
                  isDark ? "text-emerald-400/70" : "text-emerald-800"
                }`}>
                  ~29% Margem Líquida
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Audit Matriz Badge */}
      <div className={`border rounded-2xl p-4 flex flex-wrap items-center justify-between gap-4 no-print ${
        isDark ? "bg-slate-900/60 border-slate-800" : "bg-white border-slate-300 shadow-sm"
      }`}>
        <div className="flex items-center gap-3">
          <ShieldCheck size={28} className={isDark ? "text-emerald-400" : "text-emerald-700"} />
          <div>
            <h4 className={`text-sm font-black flex items-center gap-2 ${
              isDark ? "text-white" : "text-slate-950"
            }`}>
              Filtro Técnico Base Forte Aplicado Automaticamente
              <span className={`text-[10px] font-black uppercase px-2 py-0.5 rounded border ${
                isDark ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/30" : "bg-emerald-100 text-emerald-900 border-emerald-300"
              }`}>
                100% Homologado
              </span>
            </h4>
            <p className={`text-xs mt-0.5 font-medium ${
              isDark ? "text-slate-400" : "text-slate-700"
            }`}>
              Atestado Técnico de Pintura Predial (350 m²) cobre todas as 20 obras selecionadas | Capital Social Integralizado (R$ 500.000,00) excede o teto exigido de 10%.
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2 text-xs">
          <span className={`px-3 py-1.5 rounded-xl border font-bold flex items-center gap-1.5 ${
            isDark ? "bg-slate-800/80 border-white/5 text-slate-300" : "bg-slate-100 border-slate-300 text-slate-900"
          }`}>
            <CheckCircle2 size={14} className={isDark ? "text-emerald-400" : "text-emerald-700"} /> Atestado 350 m² OK
          </span>
          <span className={`px-3 py-1.5 rounded-xl border font-bold flex items-center gap-1.5 ${
            isDark ? "bg-slate-800/80 border-white/5 text-slate-300" : "bg-slate-100 border-slate-300 text-slate-900"
          }`}>
            <CheckCircle2 size={14} className={isDark ? "text-emerald-400" : "text-emerald-700"} /> Capital R$ 500k OK
          </span>
          <span className={`px-3 py-1.5 rounded-xl border font-bold flex items-center gap-1.5 ${
            isDark ? "bg-slate-800/80 border-white/5 text-slate-300" : "bg-slate-100 border-slate-300 text-slate-900"
          }`}>
            <CheckCircle2 size={14} className={isDark ? "text-emerald-400" : "text-emerald-700"} /> Benefício EPP Ativo
          </span>
        </div>
      </div>

      {/* Control Bar: Search & Region Filters */}
      <div className="flex flex-col md:flex-row items-stretch md:items-center justify-between gap-4 no-print">
        {/* Search Input */}
        <div className="relative flex-1">
          <Search className={`absolute left-4 top-1/2 -translate-y-1/2 ${
            isDark ? "text-slate-400" : "text-slate-600"
          }`} size={18} />
          <input
            type="text"
            value={busca}
            onChange={(e) => setBusca(e.target.value)}
            placeholder="Buscar por Órgão, Cidade, Edital ou Objeto..."
            className={`w-full rounded-xl pl-11 pr-4 py-3 text-sm focus:outline-none transition-all shadow-inner border ${
              isDark
                ? "bg-slate-900/90 border-white/10 text-white placeholder-slate-500 focus:border-yellow-400/50"
                : "bg-white border-slate-300 text-slate-950 placeholder-slate-500 font-medium focus:border-amber-500"
            }`}
          />
          {busca && (
            <button
              onClick={() => setBusca("")}
              className={`absolute right-3 top-1/2 -translate-y-1/2 ${
                isDark ? "text-slate-400 hover:text-white" : "text-slate-600 hover:text-slate-950"
              }`}
            >
              <X size={16} />
            </button>
          )}
        </div>

        {/* Region Tabs */}
        <div className={`flex items-center gap-1.5 p-1 rounded-xl border overflow-x-auto ${
          isDark ? "bg-slate-900/90 border-white/10" : "bg-white border-slate-300 shadow-sm"
        }`}>
          {[
            { id: "todas", label: `Todas (${OPORTUNIDADES_DATA.length})` },
            { id: "Grande SP / ABC", label: "Grande SP & ABC (6)" },
            { id: "Vale do Paraíba", label: "Vale do Paraíba (2)" },
            { id: "Sorocaba", label: "Sorocaba (3)" },
            { id: "Litoral SP", label: "Litoral SP (2)" },
            { id: "Interior SP", label: "Interior SP (7)" },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setFiltroRegiao(tab.id)}
              className={`px-3 py-2 text-xs font-black rounded-lg transition-all whitespace-nowrap ${
                filtroRegiao === tab.id
                  ? "bg-yellow-400 text-slate-950 shadow-md shadow-yellow-400/20"
                  : isDark
                  ? "text-slate-400 hover:text-white hover:bg-slate-800"
                  : "text-slate-700 hover:text-slate-950 hover:bg-slate-100"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Structured Spreadsheet Table */}
      <div className={`border rounded-2xl shadow-xl overflow-hidden backdrop-blur-md captacao-print-container ${
        isDark ? "bg-slate-900/80 border-white/10" : "bg-white border-slate-300"
      }`}>
        <div className={`p-4 border-b flex items-center justify-between no-print ${
          isDark ? "bg-slate-950/70 border-white/10" : "bg-slate-100 border-slate-300"
        }`}>
          <div className="flex items-center gap-2">
            <FileSpreadsheet size={18} className={isDark ? "text-yellow-400" : "text-amber-700"} />
            <h3 className={`text-sm font-black uppercase tracking-wider ${
              isDark ? "text-white" : "text-slate-950"
            }`}>
              Planilha Oficial de Oportunidades Auditadas
            </h3>
            <span className={`text-xs font-bold ${
              isDark ? "text-slate-400" : "text-slate-700"
            }`}>
              ({oportunidadesFiltradas.length} de {OPORTUNIDADES_DATA.length} listadas • Ordenadas por data)
            </span>
          </div>
          <div className={`text-xs font-bold ${
            isDark ? "text-slate-400" : "text-slate-700"
          }`}>
            Clique em <span className={isDark ? "text-yellow-400 font-bold" : "text-blue-700 font-black"}>Ver Anexos</span> para abrir editais, ETPs e planilhas oficiais
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse captacao-table">
            <thead>
              <tr className={`border-b text-[11px] font-black uppercase tracking-wider ${
                isDark ? "bg-slate-950 border-white/10 text-slate-300" : "bg-slate-100 border-slate-300 text-slate-950"
              }`}>
                <th className="py-3 px-3">Órgão</th>
                <th className="py-3 px-2.5">Cidade / UF</th>
                <th className="py-3 px-2.5">Distância / Logística</th>
                <th className="py-3 px-2.5">Edital / Processo</th>
                <th className="py-3 px-2.5">Valor Estimado</th>
                <th className="py-3 px-2.5">Prazo / Sessão</th>
                <th className="py-3 px-2.5">Site / Portal</th>
                <th className="py-3 px-2.5">Atestado 350 m²</th>
                <th className="py-3 px-3 text-right no-print">Ações & Anexos</th>
              </tr>
            </thead>
            <tbody className={`divide-y text-xs ${
              isDark ? "divide-white/5" : "divide-slate-300"
            }`}>
              {oportunidadesFiltradas.map((item) => (
                <tr
                  key={item.id}
                  className={`transition-colors group ${
                    isDark ? "hover:bg-yellow-400/[0.03]" : "hover:bg-amber-50/40"
                  }`}
                >
                  {/* Órgão */}
                  <td className="py-3 px-3 align-top">
                    <div className="flex flex-col">
                      <span className={`font-black transition-colors ${
                        isDark ? "text-white group-hover:text-yellow-400" : "text-slate-950 group-hover:text-blue-700"
                      }`}>
                        {item.orgaoCurto}
                      </span>
                      <span className={`text-[11px] line-clamp-2 mt-0.5 max-w-xs leading-snug font-medium ${
                        isDark ? "text-slate-400" : "text-slate-700"
                      }`}>
                        {item.objeto}
                      </span>
                    </div>
                  </td>

                  {/* Cidade / Estado */}
                  <td className="py-3 px-2.5 align-top whitespace-nowrap">
                    <div className="flex flex-col">
                      <span className={`font-black ${
                        isDark ? "text-slate-200" : "text-slate-950"
                      }`}>
                        {item.cidade}
                      </span>
                      <div className="flex items-center gap-1.5 mt-0.5">
                        <span className={`text-[10px] font-black uppercase ${
                          isDark ? "text-slate-400" : "text-slate-700"
                        }`}>
                          {item.estado}
                        </span>
                        <span className={`text-[9px] px-1.5 py-0.2 rounded font-black border ${
                          isDark ? "bg-slate-800 text-yellow-300 border-white/5" : "bg-slate-100 text-slate-800 border-slate-300"
                        }`}>
                          {item.regiao}
                        </span>
                      </div>
                    </div>
                  </td>

                  {/* Distância e Logística */}
                  <td className="py-3 px-2.5 align-top whitespace-nowrap">
                    <div className="flex flex-col">
                      <div className={`flex items-center gap-1.5 font-black ${
                        isDark ? "text-white" : "text-slate-950"
                      }`}>
                        <Truck size={13} className={isDark ? "text-yellow-400" : "text-amber-700"} />
                        <span>{item.distanciaKm} km</span>
                        <span className={`text-[10px] font-bold ${
                          isDark ? "text-slate-400" : "text-slate-600"
                        }`}>
                          ({item.tempoEstimado.split(" ")[0]})
                        </span>
                      </div>
                      <span className={`text-[11px] mt-0.5 font-medium ${
                        isDark ? "text-slate-400" : "text-slate-700"
                      }`}>
                        Frete: <strong className={isDark ? "text-emerald-400" : "text-emerald-800 font-black"}>{formatarMoeda(item.custoLogisticoEstimado)}</strong>
                      </span>
                    </div>
                  </td>

                  {/* Edital / Processo (ALTO CONTRASTE) */}
                  <td className="py-3 px-2.5 align-top whitespace-nowrap">
                    <div className="flex flex-col">
                      <span className={`font-black ${
                        isDark 
                          ? "text-yellow-400" 
                          : "text-blue-900 bg-blue-50/90 px-1.5 py-0.5 rounded border border-blue-200 w-fit"
                      }`}>
                        {item.edital}
                      </span>
                      <span className={`text-[11px] font-semibold mt-0.5 ${
                        isDark ? "text-slate-400" : "text-slate-700"
                      }`}>
                        {item.processo}
                      </span>
                    </div>
                  </td>

                  {/* Valor Estimado */}
                  <td className="py-3 px-2.5 align-top whitespace-nowrap">
                    <div className="flex flex-col">
                      <span className={`font-black text-sm ${
                        isDark ? "text-white" : "text-slate-950"
                      }`}>
                        {formatarMoeda(item.valorEstimado)}
                      </span>
                      <span className={`text-[10px] font-black ${
                        isDark ? "text-emerald-400" : "text-emerald-800"
                      }`}>
                        Médio: {formatarMoeda(item.cenariosLucro.medio.valor)}
                      </span>
                    </div>
                  </td>

                  {/* Prazo */}
                  <td className="py-3 px-2.5 align-top whitespace-nowrap">
                    <div className="flex flex-col">
                      <div className={`flex items-center gap-1 font-black ${
                        isDark ? "text-slate-200" : "text-slate-950"
                      }`}>
                        <Calendar size={12} className={isDark ? "text-yellow-400" : "text-amber-700"} />
                        <span>{item.prazoSessao}</span>
                      </div>
                      <span className={`inline-block mt-1 text-[9px] font-black uppercase px-2 py-0.5 rounded border w-fit ${
                        isDark 
                          ? "text-emerald-400 bg-emerald-500/10 border-emerald-500/20" 
                          : "text-emerald-900 bg-emerald-100 border-emerald-300"
                      }`}>
                        Edital Aberto
                      </span>
                    </div>
                  </td>

                  {/* SITE */}
                  <td className="py-3 px-2.5 align-top whitespace-nowrap">
                    <span className={`inline-flex items-center gap-1 text-[10px] font-black uppercase px-2 py-0.5 rounded border ${
                      isDark ? "bg-slate-800 text-slate-300 border-white/5" : "bg-slate-100 text-slate-900 border-slate-300 font-black"
                    }`}>
                      {item.site}
                    </span>
                    {item.uasg && (
                      <span className={`block text-[10px] font-semibold mt-0.5 ${
                        isDark ? "text-slate-400" : "text-slate-600"
                      }`}>
                        {item.uasg}
                      </span>
                    )}
                  </td>

                  {/* Filtro Atestado */}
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
                  </td>

                  {/* Ações */}
                  <td className="py-3 px-3 align-top text-right whitespace-nowrap no-print">
                    <button
                      onClick={() => setOportunidadeModal(item)}
                      className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-yellow-400 hover:bg-yellow-300 text-slate-950 font-black text-xs transition-all shadow-md shadow-yellow-400/20 active:scale-95 ml-auto"
                    >
                      <Layers size={13} />
                      <span>Ver Anexos ({item.documentos.length})</span>
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Cards de Inteligência Logística & Margens de Lucro */}
      <div className="space-y-4 no-print">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <TrendingUp size={20} className={isDark ? "text-yellow-400" : "text-amber-700"} />
            <h3 className={`text-lg font-black ${
              isDark ? "text-white" : "text-slate-950"
            }`}>
              Análise Detalhada dos 3 Cenários de Lucro e Logística
            </h3>
          </div>
          <span className={`text-xs font-medium ${
            isDark ? "text-slate-400" : "text-slate-700"
          }`}>
            Despesas de viagem, frete e combustível deduzidos em cada certame
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {oportunidadesFiltradas.slice(0, 9).map((item) => (
            <div
              key={`card-${item.id}`}
              className={`border rounded-2xl p-5 hover:border-yellow-400/40 transition-all flex flex-col justify-between shadow-lg group ${
                isDark ? "bg-slate-900/90 border-white/10" : "bg-white border-slate-300"
              }`}
            >
              <div>
                {/* Header */}
                <div className="flex items-start justify-between gap-2 mb-3">
                  <div>
                    <span className={`text-[10px] font-black uppercase px-2 py-0.5 rounded border ${
                      isDark ? "text-yellow-400 bg-yellow-400/10 border-yellow-400/20" : "text-amber-900 bg-amber-100 border-amber-300"
                    }`}>
                      {item.regiao} • {item.distanciaKm} km da sede
                    </span>
                    <h4 className={`font-black text-base mt-1.5 leading-snug group-hover:text-amber-600 transition-colors ${
                      isDark ? "text-white group-hover:text-yellow-400" : "text-slate-950"
                    }`}>
                      {item.orgaoCurto}
                    </h4>
                  </div>
                  <span className={`text-xs font-black px-2 py-1 rounded border ${
                    isDark ? "text-slate-300 bg-slate-800 border-white/5" : "text-slate-900 bg-slate-100 border-slate-300"
                  }`}>
                    {item.site}
                  </span>
                </div>

                <p className={`text-xs line-clamp-2 mb-4 leading-relaxed font-medium ${
                  isDark ? "text-slate-400" : "text-slate-700"
                }`}>
                  {item.objeto}
                </p>

                {/* Logística Quick View */}
                <div className={`rounded-xl p-3 border mb-4 text-xs space-y-1.5 ${
                  isDark ? "bg-slate-950/60 border-white/5" : "bg-slate-50 border-slate-300"
                }`}>
                  <div className="flex items-center justify-between">
                    <span className={`flex items-center gap-1.5 font-bold ${
                      isDark ? "text-slate-400" : "text-slate-700"
                    }`}>
                      <Truck size={14} className={isDark ? "text-yellow-400" : "text-amber-700"} /> Rota:
                    </span>
                    <span className={`font-black text-right ${
                      isDark ? "text-slate-200" : "text-slate-950"
                    }`}>{item.tempoEstimado}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className={`flex items-center gap-1.5 font-bold ${
                      isDark ? "text-slate-400" : "text-slate-700"
                    }`}>
                      <Fuel size={14} className={isDark ? "text-yellow-400" : "text-amber-700"} /> Custo Transporte:
                    </span>
                    <span className={`font-black ${
                      isDark ? "text-emerald-400" : "text-emerald-800"
                    }`}>
                      {formatarMoeda(item.custoLogisticoEstimado)}
                    </span>
                  </div>
                </div>

                {/* 3 Cenários de Lucro */}
                <div className="space-y-2 mb-4">
                  <span className={`text-[11px] font-black uppercase tracking-wider block ${
                    isDark ? "text-slate-400" : "text-slate-800"
                  }`}>
                    Cenários de Retorno Líquido Base Forte:
                  </span>
                  <div className="grid grid-cols-3 gap-2">
                    <div className={`p-2.5 rounded-xl border text-center ${
                      isDark ? "bg-slate-950/80 border-white/5" : "bg-slate-50 border-slate-300"
                    }`}>
                      <span className={`text-[9px] uppercase font-black block ${
                        isDark ? "text-slate-400" : "text-slate-700"
                      }`}>
                        Mínimo ({item.cenariosLucro.minimo.margem.split(" ")[0]})
                      </span>
                      <span className={`text-xs font-black mt-1 block ${
                        isDark ? "text-slate-200" : "text-slate-950"
                      }`}>
                        {formatarMoeda(item.cenariosLucro.minimo.valor)}
                      </span>
                    </div>

                    <div className={`p-2.5 rounded-xl border text-center ${
                      isDark ? "bg-yellow-400/10 border-yellow-400/30" : "bg-amber-50 border-amber-300"
                    }`}>
                      <span className={`text-[9px] uppercase font-black block ${
                        isDark ? "text-yellow-400" : "text-amber-900"
                      }`}>
                        Médio ({item.cenariosLucro.medio.margem.split(" ")[0]})
                      </span>
                      <span className={`text-xs font-black mt-1 block ${
                        isDark ? "text-yellow-400" : "text-amber-900"
                      }`}>
                        {formatarMoeda(item.cenariosLucro.medio.valor)}
                      </span>
                    </div>

                    <div className={`p-2.5 rounded-xl border text-center ${
                      isDark ? "bg-emerald-500/10 border-emerald-500/30" : "bg-emerald-50 border-emerald-300"
                    }`}>
                      <span className={`text-[9px] uppercase font-black block ${
                        isDark ? "text-emerald-400" : "text-emerald-900"
                      }`}>
                        Máximo ({item.cenariosLucro.maximo.margem.split(" ")[0]})
                      </span>
                      <span className={`text-xs font-black mt-1 block ${
                        isDark ? "text-emerald-400" : "text-emerald-900"
                      }`}>
                        {formatarMoeda(item.cenariosLucro.maximo.valor)}
                      </span>
                    </div>
                  </div>
                </div>
              </div>

              {/* Botões de Ação */}
              <div className={`pt-3 border-t flex items-center justify-between gap-2 ${
                isDark ? "border-white/5" : "border-slate-300"
              }`}>
                <button
                  onClick={() => setOportunidadeModal(item)}
                  className={`w-full flex items-center justify-center gap-2 py-2 px-3 rounded-xl text-xs font-black transition-all border ${
                    isDark
                      ? "bg-slate-800 hover:bg-slate-700 text-white border-white/10"
                      : "bg-slate-100 hover:bg-slate-200 text-slate-900 border-slate-300"
                  }`}
                >
                  <FileText size={14} className={isDark ? "text-yellow-400" : "text-amber-700"} />
                  <span>Central de Documentos & Anexos</span>
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Modal / Gaveta de Documentos Oficiais */}
      {oportunidadeModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md animate-fadeIn no-print">
          <div className={`relative w-full max-w-4xl border rounded-3xl shadow-2xl overflow-hidden flex flex-col max-h-[90vh] ${
            isDark ? "bg-slate-900 border-yellow-400/30" : "bg-white border-slate-300"
          }`}>
            {/* Modal Header */}
            <div className={`p-6 border-b flex items-start justify-between gap-4 ${
              isDark ? "bg-slate-950 border-white/10" : "bg-slate-50 border-slate-300"
            }`}>
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <span className={`text-[10px] uppercase font-black tracking-widest px-2.5 py-0.5 rounded border ${
                    isDark ? "text-yellow-400 bg-yellow-400/10 border-yellow-400/20" : "text-amber-900 bg-amber-100 border-amber-300"
                  }`}>
                    {oportunidadeModal.edital} • {oportunidadeModal.site}
                  </span>
                  <span className={`text-[10px] uppercase font-black px-2 py-0.5 rounded border ${
                    isDark ? "text-emerald-400 bg-emerald-500/10 border-emerald-500/20" : "text-emerald-900 bg-emerald-100 border-emerald-300"
                  }`}>
                    Sessão: {oportunidadeModal.prazoSessao}
                  </span>
                </div>
                <h2 className={`text-xl lg:text-2xl font-black ${
                  isDark ? "text-white" : "text-slate-950"
                }`}>
                  {oportunidadeModal.orgao}
                </h2>
                <p className={`text-xs mt-1 font-medium ${
                  isDark ? "text-slate-400" : "text-slate-700"
                }`}>
                  {oportunidadeModal.objeto}
                </p>
              </div>
              <button
                onClick={() => setOportunidadeModal(null)}
                className={`p-2 rounded-xl transition-colors ${
                  isDark ? "bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-white" : "bg-slate-200 hover:bg-slate-300 text-slate-800"
                }`}
              >
                <X size={20} />
              </button>
            </div>

            {/* Modal Body */}
            <div className="p-6 overflow-y-auto space-y-6 flex-1">
              {/* Resumo Logístico & Habilitação Técnica */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className={`p-4 rounded-2xl border space-y-2 ${
                  isDark ? "bg-slate-950/80 border-white/5" : "bg-slate-50 border-slate-300"
                }`}>
                  <h5 className={`text-xs font-black uppercase flex items-center gap-1.5 ${
                    isDark ? "text-yellow-400" : "text-amber-700"
                  }`}>
                    <Truck size={14} /> Análise Logística da Obra
                  </h5>
                  <div className={`text-xs space-y-1 font-medium ${
                    isDark ? "text-slate-300" : "text-slate-800"
                  }`}>
                    <p>
                      <strong>Origem:</strong> Sede Base Forte (Cidade Monções, SP)
                    </p>
                    <p>
                      <strong>Destino:</strong> {oportunidadeModal.cidade} / {oportunidadeModal.estado}
                    </p>
                    <p>
                      <strong>Distância:</strong> {oportunidadeModal.distanciaKm} km ({oportunidadeModal.tempoEstimado})
                    </p>
                    <p>
                      <strong>Custo Logístico Provisionado:</strong>{" "}
                      <span className={isDark ? "text-emerald-400 font-bold" : "text-emerald-800 font-black"}>
                        {formatarMoeda(oportunidadeModal.custoLogisticoEstimado)}
                      </span>
                    </p>
                  </div>
                </div>

                <div className={`p-4 rounded-2xl border space-y-2 ${
                  isDark ? "bg-slate-950/80 border-white/5" : "bg-slate-50 border-slate-300"
                }`}>
                  <h5 className={`text-xs font-black uppercase flex items-center gap-1.5 ${
                    isDark ? "text-emerald-400" : "text-emerald-800"
                  }`}>
                    <ShieldCheck size={14} /> Habilitação Base Forte
                  </h5>
                  <div className={`text-xs space-y-1 font-medium ${
                    isDark ? "text-slate-300" : "text-slate-800"
                  }`}>
                    <p>
                      <strong>Atestado Técnico:</strong> {oportunidadeModal.atestadoStatus}
                    </p>
                    <p>
                      <strong>Demanda da Obra:</strong> {oportunidadeModal.atestadoMetragemMinima}
                    </p>
                    <p>
                      <strong>Capital Exigido:</strong> {formatarMoeda(oportunidadeModal.capitalSocialExigido)} (Temos R$ 500k)
                    </p>
                    <p>
                      <strong>Enquadramento:</strong> {oportunidadeModal.enquadramentoMeEpp}
                    </p>
                  </div>
                </div>
              </div>

              {/* Lista de Documentos Oficiais Disponíveis */}
              <div>
                <h4 className={`text-sm font-black uppercase mb-3 flex items-center gap-2 ${
                  isDark ? "text-white" : "text-slate-950"
                }`}>
                  <FileSpreadsheet size={16} className={isDark ? "text-yellow-400" : "text-amber-700"} />
                  Arquivos Oficiais da Licitação & Dossiês Executivos
                </h4>

                <div className="space-y-2">
                  {oportunidadeModal.documentos.map((doc, idx) => (
                    <div
                      key={`doc-${idx}`}
                      className={`p-3.5 rounded-xl border flex items-center justify-between gap-3 transition-colors group ${
                        isDark
                          ? "bg-slate-950/60 border-white/5 hover:border-yellow-400/30"
                          : "bg-slate-50 border-slate-300 hover:border-blue-400"
                      }`}
                    >
                      <div className="flex items-center gap-3">
                        <span
                          className={`p-2 rounded-lg text-xs font-black uppercase ${
                            doc.tipo === "Edital"
                              ? "bg-blue-500/10 text-blue-500 border border-blue-500/20"
                              : doc.tipo === "ETP"
                              ? "bg-purple-500/10 text-purple-500 border border-purple-500/20"
                              : doc.tipo === "TR"
                              ? "bg-amber-500/10 text-amber-500 border border-amber-500/20"
                              : doc.tipo === "Memorial"
                              ? "bg-rose-500/10 text-rose-500 border border-rose-500/20"
                              : doc.tipo === "Planilha"
                              ? "bg-emerald-500/10 text-emerald-500 border border-emerald-500/20"
                              : doc.tipo === "Dossie"
                              ? "bg-yellow-400/10 text-yellow-500 border border-yellow-400/20"
                              : "bg-slate-200 text-slate-800 font-bold"
                          }`}
                        >
                          {doc.tipo}
                        </span>
                        <div>
                          <p className={`font-black text-xs transition-colors ${
                            isDark ? "text-white group-hover:text-yellow-400" : "text-slate-950 group-hover:text-blue-700"
                          }`}>
                            {doc.nome}
                          </p>
                          <p className={`text-[11px] font-mono mt-0.5 ${
                            isDark ? "text-slate-500" : "text-slate-600"
                          }`}>
                            {doc.arquivo}
                          </p>
                        </div>
                      </div>

                      <div className="flex items-center gap-2">
                        <a
                          href={getDocUrl(oportunidadeModal.pasta, doc.arquivo)}
                          target="_blank"
                          rel="noreferrer"
                          className="flex items-center gap-1.5 px-3 py-1.5 bg-yellow-400 hover:bg-yellow-300 text-slate-950 text-xs font-black rounded-lg transition-colors shadow-sm"
                        >
                          <ExternalLink size={13} />
                          <span>Abrir</span>
                        </a>
                        <a
                          href={getDocUrl(oportunidadeModal.pasta, doc.arquivo)}
                          download={doc.arquivo}
                          className={`p-1.5 rounded-lg transition-colors border ${
                            isDark
                              ? "bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white border-white/5"
                              : "bg-slate-200 hover:bg-slate-300 text-slate-800 border-slate-300"
                          }`}
                          title="Download"
                        >
                          <Download size={14} />
                        </a>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Modal Footer */}
            <div className={`p-4 border-t flex items-center justify-between text-xs font-medium ${
              isDark ? "bg-slate-950 border-white/10 text-slate-400" : "bg-slate-50 border-slate-300 text-slate-700"
            }`}>
              <span className="flex items-center gap-1.5">
                <Info size={14} className={isDark ? "text-yellow-400" : "text-amber-700"} />
                Pasta oficial: <code className="font-mono text-[10px]">C:\\Users\\jonat\\Desktop\\Oportunidades\\Base_Forte\\OBRAS\\...</code>
              </span>
              <button
                onClick={() => setOportunidadeModal(null)}
                className={`px-4 py-2 font-black rounded-xl transition-colors ${
                  isDark ? "bg-slate-800 hover:bg-slate-700 text-white" : "bg-slate-200 hover:bg-slate-300 text-slate-900"
                }`}
              >
                Fechar
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
"""

final_code = template.replace("__OBRAS_JSON__", obras_json)

with open('frontend/app/(system)/captacao-oportunidades/page.tsx', 'w', encoding='utf-8') as f:
    f.write(final_code)

print("Page.tsx regerada com alto contraste para Modo Claro e ordenação por data concluída com sucesso!")
