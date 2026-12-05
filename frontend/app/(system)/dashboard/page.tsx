"use client";

import { useEffect, useState, useCallback, useMemo } from "react";
import LeadTable from "../../components/LeadTable";
import {
  Loader2,
  Search,
  Phone,
  Star,
  CloudDownload,
  RefreshCw,
  Database,
  Users,
  X,
  MapPin,
  Compass,
  Building,
  Building2,
  Trees,
  Factory,
  Hotel,
  GraduationCap,
  Landmark,
  ShieldCheck,
  CheckCircle2,
  Zap,
  Paintbrush
} from 'lucide-react';
import { api } from '@/lib/api';

interface Lead {
  id: string;
  name: string;
  address: string;
  phone: string;
  email: string;
  score: number;
  category: string;
  source: string;
  pilar: string;
  contact_status: string;
  is_favorite: number;
  created_at?: string;
}

const STATUS_FILTERS = [
  { key: 'all', label: 'Todos os Status' },
  { key: 'Aguardando Abordagem', label: 'Aguardando' },
  { key: 'Contato Iniciado', label: 'Em Contato' },
  { key: 'favorites', label: 'Meus Favoritos' },
];

const CATEGORY_FILTERS = [
  { key: 'all', label: 'Todas as Tipologias', icon: <Building2 size={13} /> },
  { key: 'hospital', label: 'Hospitais', icon: <Building2 size={13} className="text-rose-400" /> },
  { key: 'hotel', label: 'Hotéis', icon: <Hotel size={13} className="text-amber-400" /> },
  { key: 'orgao_publico', label: 'Órgãos Públicos', icon: <Landmark size={13} className="text-blue-400" /> },
  { key: 'escola', label: 'Escolas & Univ.', icon: <GraduationCap size={13} className="text-emerald-400" /> },
];

const PILAR_FILTERS = [
  { key: 'all', label: 'Todas as Modalidades' },
  { key: 'A', label: '🏛️ Licitações Públicas' },
  { key: 'B', label: '🏢 Obras Privadas' },
];

export const isTelecomLead = (lead: any): boolean => {
  const text = `${lead.name} ${lead.resumo_sinal || ''} ${lead.categoria_demanda || ''} ${lead.demand_json || ''} ${lead.category || ''}`.toLowerCase();
  return /telecom|el[eé]tric|cabeamento|fibra|subesta[cç][aã]o|rede l[oó]gica|dados|qta|qdfl|pgbt|no-break|ups|datacenter/i.test(text);
};

const SP_CAPITAL_BAIRROS: Record<string, string> = {
  "aclimacao": "Zona Sul", "alto da boa vista": "Zona Sul", "alto da lapa": "Zona Oeste",
  "alto da mooca": "Zona Leste", "alto de pinheiros": "Zona Oeste", "anhangabau": "Centro",
  "aricanduva": "Zona Leste", "artur alvim": "Zona Leste", "barra funda": "Zona Oeste",
  "bela vista": "Centro", "belenzinho": "Zona Leste", "bom retiro": "Centro",
  "bosque da saude": "Zona Sul", "bras": "Centro", "brasilandia": "Zona Norte",
  "brooklin": "Zona Sul", "butanta": "Zona Oeste", "cambuci": "Centro",
  "campo belo": "Zona Sul", "campo grande": "Zona Sul", "campo limpo": "Zona Sul",
  "cangaiba": "Zona Leste", "carandiru": "Zona Norte", "casa verde": "Zona Norte",
  "caxingui": "Zona Oeste", "centro historico": "Centro", "cerqueira cesar": "Centro",
  "consolacao": "Centro", "cursino": "Zona Sul", "freguesia do o": "Zona Norte",
  "granja julieta": "Zona Sul", "higienopolis": "Centro", "ibirapuera": "Zona Sul",
  "ipiranga": "Zona Sul", "itaim bibi": "Zona Sul", "itaquera": "Zona Leste",
  "jabaquara": "Zona Sul", "jardim america": "Zona Sul", "jardim europa": "Zona Sul",
  "jardim paulista": "Zona Sul", "jardim paulistano": "Zona Sul", "jardins": "Zona Sul",
  "lapa": "Zona Oeste", "liberdade": "Centro", "limao": "Zona Norte",
  "mandaqui": "Zona Norte", "moema": "Zona Sul", "mooca": "Zona Leste",
  "morumbi": "Zona Sul", "paraiso": "Zona Sul", "pari": "Centro",
  "penha": "Zona Leste", "perdizes": "Zona Oeste", "pinheiros": "Zona Oeste",
  "pirituba": "Zona Norte", "republica": "Centro", "sacoma": "Zona Sul",
  "santa cecilia": "Centro", "santana": "Zona Norte", "santo amaro": "Zona Sul",
  "saude": "Zona Sul", "se": "Centro", "tatuape": "Zona Leste", "tucuruvi": "Zona Norte",
  "vila andrade": "Zona Sul", "vila buarque": "Centro", "vila clementino": "Zona Sul",
  "vila formosa": "Zona Leste", "vila leopoldina": "Zona Oeste", "vila madalena": "Zona Oeste",
  "vila maria": "Zona Norte", "vila mariana": "Zona Sul", "vila nova conceicao": "Zona Sul",
  "vila olimpia": "Zona Sul", "vila prudente": "Zona Leste", "vila romana": "Zona Oeste",
  "vila sonia": "Zona Oeste"
};

interface LocationMeta {
  region: string;
  city: string;
  subLocation: string;
  bairro: string;
}

export function parseLeadLocation(address: string = "", source: string = "", name: string = ""): LocationMeta {
  const full = `${name} ${address} ${source}`.toLowerCase()
    .normalize("NFD").replace(/[\u0300-\u036f]/g, "");

  let city = "São Paulo";
  let region = "São Paulo (Capital)";

  if (full.includes("osasco")) {
    city = "Osasco";
    region = "Osasco";
  } else if (
    full.includes("santo andre") ||
    full.includes("sao bernardo") ||
    full.includes("sao caetano") ||
    full.includes("diadema") ||
    full.includes("maua") ||
    full.includes("abc")
  ) {
    if (full.includes("santo andre")) city = "Santo André";
    else if (full.includes("sao bernardo")) city = "São Bernardo do Campo";
    else if (full.includes("sao caetano")) city = "São Caetano do Sul";
    else if (full.includes("diadema")) city = "Diadema";
    else if (full.includes("maua")) city = "Mauá";
    else city = "ABC Paulista";
    region = "ABC Paulista";
  } else if (full.includes("atibaia")) {
    city = "Atibaia";
    region = "Atibaia";
  } else if (
    full.includes("francisco morato") ||
    full.includes("barueri") ||
    full.includes("guarulhos") ||
    full.includes("alphaville") ||
    full.includes("carapicuiba") ||
    full.includes("cotia") ||
    full.includes("taboao da serra") ||
    full.includes("embu") ||
    full.includes("itaquaquecetuba") ||
    full.includes("mogi das cruzes") ||
    full.includes("suzano") ||
    full.includes("santana de parnaiba") ||
    full.includes("grande sp") ||
    full.includes("grande sao paulo")
  ) {
    if (full.includes("francisco morato")) city = "Francisco Morato";
    else if (full.includes("barueri") || full.includes("alphaville")) city = "Barueri";
    else if (full.includes("guarulhos")) city = "Guarulhos";
    else city = "Grande São Paulo";
    region = "Grande São Paulo";
  } else {
    city = "São Paulo";
    region = "São Paulo (Capital)";
  }

  // Extração Universal de Bairro
  let bairro = "";
  const m = address.match(/-\s*([^,\n\-]+),\s*([^,\n\-]+)\s*-\s*SP/i);
  if (m) {
    let b = m[1].trim();
    const bparts = b.split("-");
    b = bparts[bparts.length - 1].trim();
    b = b.replace(/^\d+\s*/, "");
    if (b.length > 2) bairro = b;
  }

  let subLocation = city;
  if (region === "São Paulo (Capital)") {
    const bNorm = bairro.toLowerCase()
      .normalize("NFD").replace(/[\u0300-\u036f]/g, "")
      .replace(/[^a-z0-9 ]/g, "");
    for (const [k, z] of Object.entries(SP_CAPITAL_BAIRROS)) {
      if (bNorm.includes(k) || full.includes(k)) {
        subLocation = z;
        break;
      }
    }
    if (subLocation === "São Paulo") {
      if (full.includes("sul")) subLocation = "Zona Sul";
      else if (full.includes("oeste")) subLocation = "Zona Oeste";
      else if (full.includes("leste")) subLocation = "Zona Leste";
      else if (full.includes("norte")) subLocation = "Zona Norte";
      else if (full.includes("centro")) subLocation = "Centro";
      else subLocation = "Capital";
    }
  }

  return { region, city, subLocation, bairro };
}

export default function Dashboard() {
  const [leads, setLeads] = useState<Lead[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");
  const [categoryFilter, setCategoryFilter] = useState("all");
  const [pilarFilter, setPilarFilter] = useState("all");
  const [segmentFilter, setSegmentFilter] = useState("all");
  const [importLoading, setImportLoading] = useState(false);
  const [importMessage, setImportMessage] = useState("");
  const [isAdmin, setIsAdmin] = useState(false);
  
  // Filtros Geográficos
  const [regionFilter, setRegionFilter] = useState<string | null>(null);
  const [subLocationFilter, setSubLocationFilter] = useState<string | null>(null);

  const fetchLeads = useCallback(async () => {
    try {
      const resp = await api.leads();
      setLeads(await resp.json());
    } catch (e) {
      console.error(e);
    }
    setLoading(false);
  }, []);

  useEffect(() => {
    fetchLeads();
    if (typeof window !== "undefined") {
      try {
        const u = JSON.parse(localStorage.getItem("currentUser") || "{}");
        setIsAdmin(u.role === "admin");
      } catch (e) {}
    }
  }, [fetchLeads]);

  const handleImport = async () => {
    setImportLoading(true);
    setImportMessage("Consultando agentes de mineração e Diários Oficiais...");
    try {
      const resp = await api.apifyImport();
      const data = await resp.json();
      setImportMessage(data.success ? data.message : "Erro na importação");
      const iv = setInterval(async () => {
        const r = await api.leads();
        setLeads(await r.json());
      }, 15000);
      setTimeout(() => clearInterval(iv), 60000);
    } catch (e) {
      setImportMessage("Erro de conexão com minerador");
    }
    setImportLoading(false);
    setTimeout(() => setImportMessage(""), 8000);
  };

  // Mapeamento geográfico dos leads reais
  const parsedLeads = useMemo(() => {
    return leads.map(l => ({
      ...l,
      loc: parseLeadLocation(l.address, l.source, l.name)
    }));
  }, [leads]);

  // Contagens por Região Macro
  const regionCounts = useMemo(() => {
    const counts: Record<string, number> = {
      "São Paulo (Capital)": 0,
      "Grande São Paulo": 0,
      "Osasco": 0,
      "ABC Paulista": 0,
      "Atibaia": 0
    };
    parsedLeads.forEach(l => {
      counts[l.loc.region] = (counts[l.loc.region] || 0) + 1;
    });
    return counts;
  }, [parsedLeads]);

  // Contagens por Sub-Localização / Cidade da Região Selecionada
  const subLocationCounts = useMemo(() => {
    const counts: Record<string, number> = {};
    parsedLeads.forEach(l => {
      if (!regionFilter || l.loc.region === regionFilter) {
        counts[l.loc.subLocation] = (counts[l.loc.subLocation] || 0) + 1;
      }
    });
    return counts;
  }, [parsedLeads, regionFilter]);

  // Filtros aplicados à tabela
  const filteredLeads = useMemo(() => {
    return parsedLeads.filter((lead) => {
      if (searchQuery) {
        const q = searchQuery.toLowerCase();
        if (!`${lead.name} ${lead.address} ${lead.phone} ${lead.source} ${lead.category}`.toLowerCase().includes(q)) return false;
      }
      if (statusFilter === "favorites" && !lead.is_favorite) return false;
      if (statusFilter !== "all" && statusFilter !== "favorites" && lead.contact_status !== statusFilter) return false;
      
      // Filtro de Tipologia
      if (categoryFilter !== "all" && lead.category !== categoryFilter) return false;

      // Filtro de Modalidade (Pilar A = Licitação, Pilar B = Privada)
      if (pilarFilter !== "all" && lead.pilar !== pilarFilter) return false;

      // Filtro de Especialidade / Segmento (Telecom & Elétrica vs Pintura Predial)
      if (segmentFilter === "telecom_eletrica" && !isTelecomLead(lead)) return false;
      if (segmentFilter === "pintura_civil" && isTelecomLead(lead)) return false;

      // Filtros geográficos
      if (regionFilter && lead.loc.region !== regionFilter) return false;
      if (subLocationFilter && lead.loc.subLocation !== subLocationFilter) return false;
      
      return true;
    });
  }, [parsedLeads, searchQuery, statusFilter, categoryFilter, pilarFilter, segmentFilter, regionFilter, subLocationFilter]);

  const totalLeads = leads.length;
  const telecomCount = useMemo(() => parsedLeads.filter(l => isTelecomLead(l)).length, [parsedLeads]);
  const pinturaCount = useMemo(() => parsedLeads.filter(l => !isTelecomLead(l)).length, [parsedLeads]);
  const availableLeads = leads.filter(l => !l.is_favorite && l.contact_status === "Aguardando Abordagem").length;
  const myFavorites = leads.filter(l => l.is_favorite).length;
  const inContact = leads.filter(l => l.contact_status === "Contato Iniciado").length;

  const regionIcons: Record<string, React.ReactNode> = {
    "São Paulo (Capital)": <Building2 size={13} className="text-amber-400" />,
    "Grande São Paulo": <Factory size={13} className="text-purple-400" />,
    "Osasco": <Building size={13} className="text-blue-400" />,
    "ABC Paulista": <Compass size={13} className="text-emerald-400" />,
    "Atibaia": <Trees size={13} className="text-cyan-400" />,
  };

  return (
    <div className="min-h-screen bg-slate-950 text-white p-4 sm:p-6 lg:p-8">
      {/* HEADER */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 mb-6">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <h1 className="text-2xl sm:text-3xl font-black text-white uppercase tracking-tighter">
              ProspectOne — Obras Reais & Licitações
            </h1>
            <span className="px-2.5 py-0.5 rounded-full bg-emerald-500/15 border border-emerald-400/30 text-emerald-300 text-[10px] font-black tracking-wider uppercase flex items-center gap-1">
              <ShieldCheck size={11} /> 100% Verificado
            </span>
          </div>
          <p className="text-xs text-slate-400 font-medium">
            São Paulo, Grande SP, Osasco, ABC & Atibaia · Hospitais, Hotéis, Órgãos Públicos e Escolas · <span className="text-blue-400 font-bold">{totalLeads}</span> obras reais catalogadas
          </p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => fetchLeads()}
            className="px-4 py-2 rounded-xl bg-slate-800 border border-white/10 text-xs font-bold text-slate-400 hover:text-white flex items-center gap-2 transition-colors shadow-sm"
          >
            <RefreshCw size={14} />
            Atualizar
          </button>
        </div>
      </div>

      {/* MÉTRICAS */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-6">
        <MetricCard icon={<Database size={16} />} value={totalLeads} label="Obras Reais" color="text-white" />
        <MetricCard icon={<Users size={16} />} value={availableLeads} label="Disponíveis" color="text-emerald-400" />
        <MetricCard icon={<Star size={16} />} value={myFavorites} label="Favoritas" color="text-yellow-400" />
        <MetricCard icon={<Phone size={16} />} value={inContact} label="Em Prospecção" color="text-blue-400" />
      </div>

      {/* PAINEL DE COBERTURA & FILTROS REGIONAIS HIERÁRQUICOS */}
      <div className="mb-5 p-4 bg-slate-900/60 border border-white/10 rounded-2xl shadow-xl">
        <div className="flex items-center justify-between mb-3">
          <span className="text-[10px] font-black text-slate-400 uppercase tracking-widest flex items-center gap-1.5">
            <Compass size={13} className="text-blue-400" />
            Regiões Alvo · SP, Grande SP, Osasco, ABC & Atibaia
          </span>
          {(regionFilter || subLocationFilter || categoryFilter !== "all" || pilarFilter !== "all" || segmentFilter !== "all") && (
            <button
              onClick={() => {
                setRegionFilter(null);
                setSubLocationFilter(null);
                setCategoryFilter("all");
                setPilarFilter("all");
                setSegmentFilter("all");
              }}
              className="px-2.5 py-1 rounded-lg bg-rose-500/10 border border-rose-400/30 text-rose-400 text-[10px] font-bold flex items-center gap-1 hover:bg-rose-500/20 transition-all"
            >
              <X size={11} /> Limpar Todos os Filtros
            </button>
          )}
        </div>

        {/* Nível 1: Macro-Regiões Exigidas */}
        <div className="flex flex-wrap gap-2 mb-3">
          <button
            onClick={() => { setRegionFilter(null); setSubLocationFilter(null); }}
            className={`px-3.5 py-2 rounded-xl text-xs font-black uppercase tracking-wider border transition-all flex items-center gap-1.5 ${
              !regionFilter
                ? 'bg-blue-600 border-blue-400 text-white shadow-[0_0_15px_rgba(37,99,235,0.4)]'
                : 'bg-slate-800/80 border-white/5 text-slate-400 hover:border-white/20 hover:text-slate-200'
            }`}
          >
            Todas as Regiões: <span className={!regionFilter ? 'text-white font-mono' : 'text-slate-300 font-mono'}>{totalLeads}</span>
          </button>
          {["São Paulo (Capital)", "Grande São Paulo", "Osasco", "ABC Paulista", "Atibaia"].map((reg) => {
            const count = regionCounts[reg] || 0;
            return (
              <button
                key={reg}
                onClick={() => {
                  setRegionFilter(regionFilter === reg ? null : reg);
                  setSubLocationFilter(null);
                }}
                className={`px-3.5 py-2 rounded-xl text-xs font-black uppercase tracking-wider border transition-all flex items-center gap-1.5 ${
                  regionFilter === reg
                    ? 'bg-blue-600 border-blue-400 text-white shadow-[0_0_15px_rgba(37,99,235,0.4)]'
                    : 'bg-slate-800/80 border-white/5 text-slate-400 hover:border-white/20 hover:text-slate-200'
                }`}
              >
                {regionIcons[reg] || <MapPin size={12} />}
                {reg}: <span className={regionFilter === reg ? 'text-white font-mono' : 'text-slate-300 font-mono'}>{count}</span>
              </button>
            );
          })}
        </div>

        {/* Nível 2: Cidades / Sub-regiões */}
        {Object.keys(subLocationCounts).length > 0 && (
          <div className="p-3 bg-slate-950/60 rounded-xl border border-white/5 mb-3">
            <div className="text-[9px] font-bold text-slate-500 uppercase tracking-wider mb-2 flex items-center gap-1">
              <Building size={11} className="text-slate-400" />
              {regionFilter ? `Cidades / Zonas de ${regionFilter}:` : "Todas as Cidades & Setores:"}
            </div>
            <div className="flex flex-wrap gap-1.5">
              {Object.entries(subLocationCounts)
                .sort((a, b) => b[1] - a[1])
                .map(([loc, count]) => (
                  <button
                    key={loc}
                    onClick={() => setSubLocationFilter(subLocationFilter === loc ? null : loc)}
                    className={`px-2.5 py-1.5 rounded-lg text-[11px] font-bold border transition-all flex items-center gap-1.5 ${
                      subLocationFilter === loc
                        ? 'bg-cyan-500/20 border-cyan-400 text-cyan-300 shadow-[0_0_10px_rgba(6,182,212,0.3)]'
                        : 'bg-slate-900 border-white/5 text-slate-400 hover:border-white/20 hover:text-slate-200'
                    }`}
                  >
                    <span>{loc}</span>
                    <span className="text-[10px] font-mono px-1.5 py-0.2 rounded bg-white/5 text-slate-300">{count}</span>
                  </button>
                ))}
            </div>
          </div>
        )}

        {/* Nível 2.5: Especialidade Técnica / Segmento */}
        <div className="pt-2.5 pb-2 border-t border-white/5 flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-[10px] font-black text-slate-300 uppercase tracking-wider mr-1 flex items-center gap-1">
              <Zap size={13} className="text-yellow-400" /> Segmento:
            </span>
            <button
              onClick={() => setSegmentFilter("all")}
              className={`px-3 py-1.5 rounded-lg text-xs font-black uppercase tracking-wider border transition-all flex items-center gap-1.5 ${
                segmentFilter === "all"
                  ? 'bg-slate-700/80 border-slate-500 text-white shadow-md'
                  : 'bg-slate-900 border-white/5 text-slate-400 hover:border-white/20 hover:text-white'
              }`}
            >
              Todos os Segmentos
              <span className="text-[10px] font-mono font-bold px-1.5 py-0.2 rounded bg-white/10 text-slate-200">
                {parsedLeads.length}
              </span>
            </button>
            <button
              onClick={() => setSegmentFilter("telecom_eletrica")}
              className={`px-3.5 py-1.5 rounded-lg text-xs font-black uppercase tracking-wider border transition-all flex items-center gap-1.5 ${
                segmentFilter === "telecom_eletrica"
                  ? 'bg-gradient-to-r from-amber-500/30 to-yellow-500/30 border-amber-400 text-yellow-300 shadow-[0_0_15px_rgba(245,158,11,0.4)]'
                  : 'bg-slate-900 border-white/5 text-slate-400 hover:border-amber-400/40 hover:text-amber-300'
              }`}
            >
              <Zap size={13} className="text-yellow-400 animate-pulse" />
              <span>⚡ Telecom & Elétrica</span>
              <span className="text-[10px] font-mono font-bold px-1.5 py-0.2 rounded bg-yellow-400/20 text-yellow-300">
                {telecomCount}
              </span>
            </button>
            <button
              onClick={() => setSegmentFilter("pintura_civil")}
              className={`px-3.5 py-1.5 rounded-lg text-xs font-black uppercase tracking-wider border transition-all flex items-center gap-1.5 ${
                segmentFilter === "pintura_civil"
                  ? 'bg-blue-600/30 border-blue-400 text-blue-200 shadow-[0_0_15px_rgba(59,130,246,0.3)]'
                  : 'bg-slate-900 border-white/5 text-slate-400 hover:border-blue-400/30 hover:text-blue-300'
              }`}
            >
              <Paintbrush size={13} className="text-blue-400" />
              <span>🎨 Pintura & Revitalização</span>
              <span className="text-[10px] font-mono font-bold px-1.5 py-0.2 rounded bg-blue-400/20 text-blue-300">
                {pinturaCount}
              </span>
            </button>
          </div>
        </div>

        {/* Nível 3: Tipologia de Edificação */}
        <div className="pt-2 border-t border-white/5 flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-1.5">
            <span className="text-[9px] font-black text-slate-400 uppercase tracking-wider mr-1">Tipologia:</span>
            {CATEGORY_FILTERS.map((cat) => (
              <button
                key={cat.key}
                onClick={() => setCategoryFilter(cat.key)}
                className={`px-2.5 py-1.5 rounded-lg text-[11px] font-bold border transition-all flex items-center gap-1.5 ${
                  categoryFilter === cat.key
                    ? 'bg-amber-500/20 border-amber-400 text-amber-300 shadow-[0_0_10px_rgba(245,158,11,0.25)]'
                    : 'bg-slate-900 border-white/5 text-slate-400 hover:border-white/20 hover:text-slate-200'
                }`}
              >
                {cat.icon}
                <span>{cat.label}</span>
              </button>
            ))}
          </div>

          <div className="flex flex-wrap items-center gap-1.5">
            <span className="text-[9px] font-black text-slate-400 uppercase tracking-wider mr-1">Modalidade:</span>
            {PILAR_FILTERS.map((pil) => (
              <button
                key={pil.key}
                onClick={() => setPilarFilter(pil.key)}
                className={`px-2.5 py-1.5 rounded-lg text-[11px] font-bold border transition-all ${
                  pilarFilter === pil.key
                    ? 'bg-blue-600/30 border-blue-400 text-blue-200'
                    : 'bg-slate-900 border-white/5 text-slate-400 hover:border-white/20'
                }`}
              >
                {pil.label}
              </button>
            ))}
          </div>
        </div>

        {/* Indicador de Filtro Ativo */}
        {(regionFilter || subLocationFilter || categoryFilter !== "all" || pilarFilter !== "all" || segmentFilter !== "all") && (
          <div className="mt-3 text-xs font-bold text-cyan-400 flex flex-wrap items-center gap-2 pt-2 border-t border-white/5">
            <span>Filtros Ativos:</span>
            {segmentFilter !== "all" && (
              <span className="px-2 py-0.5 rounded bg-amber-500/20 border border-amber-400/40 text-amber-300 flex items-center gap-1">
                <Zap size={11} className="text-yellow-400" />
                {segmentFilter === "telecom_eletrica" ? "⚡ Telecom & Elétrica" : "🎨 Pintura Predial"}
              </span>
            )}
            {regionFilter && <span className="px-2 py-0.5 rounded bg-blue-500/20 border border-blue-400/30">{regionFilter}</span>}
            {subLocationFilter && <span className="px-2 py-0.5 rounded bg-cyan-500/20 border border-cyan-400/30">{subLocationFilter}</span>}
            {categoryFilter !== "all" && <span className="px-2 py-0.5 rounded bg-amber-500/20 border border-amber-400/30">{CATEGORY_FILTERS.find(c => c.key === categoryFilter)?.label}</span>}
            {pilarFilter !== "all" && <span className="px-2 py-0.5 rounded bg-purple-500/20 border border-purple-400/30">{pilarFilter === 'A' ? 'Licitações' : 'Privadas'}</span>}
            <span className="text-slate-400 font-normal">({filteredLeads.length} obras exibidas)</span>
          </div>
        )}
      </div>

      {/* BARRA DE BUSCA + BOTÃO IMPORTAR */}
      <div className="flex flex-col lg:flex-row gap-4 mb-4">
        <div className="flex-1 relative">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Buscar por nome da obra, hospital, hotel, órgão, escola, endereço..."
            className="w-full bg-slate-900 border border-white/10 rounded-xl pl-10 pr-4 py-3 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-blue-400/50 transition-colors shadow-inner"
          />
        </div>
        {isAdmin && (
          <button
            onClick={handleImport}
            disabled={importLoading}
            className={`px-6 py-3 rounded-xl font-black text-xs uppercase tracking-wider flex items-center gap-2 transition-all whitespace-nowrap ${
              importLoading ? "bg-slate-800 text-slate-600 cursor-not-allowed" : "bg-blue-600 hover:bg-blue-500 text-white shadow-[0_8px_20px_rgba(37,99,235,0.25)]"
            }`}
          >
            {importLoading ? <Loader2 className="animate-spin" size={14} /> : <CloudDownload size={14} />}
            Minerar Novas Obras
          </button>
        )}
      </div>

      {importMessage && (
        <div className={`mb-4 px-4 py-2 rounded-xl text-xs font-bold ${importMessage.includes("Erro") ? "bg-red-500/10 text-red-400" : "bg-emerald-500/10 text-emerald-400"}`}>
          {importMessage}
        </div>
      )}

      {/* FILTROS DE STATUS DE CONTATO */}
      <div className="flex flex-wrap gap-2 mb-4">
        {STATUS_FILTERS.map((f) => (
          <button
            key={f.key}
            onClick={() => setStatusFilter(f.key)}
            className={`px-3.5 py-2 min-h-[36px] rounded-full text-[10px] lg:text-[11px] font-black uppercase tracking-wider border transition-all ${
              statusFilter === f.key ? "bg-amber-500/20 border-amber-400/50 text-amber-400 shadow-[0_0_12px_rgba(245,158,11,0.2)]" : "bg-slate-900 border-white/10 text-slate-400 hover:border-white/20"
            }`}
          >
            {f.label}
          </button>
        ))}
      </div>

      {/* TABELA DE LEADS */}
      <div className="bg-slate-900/50 border border-white/5 rounded-2xl overflow-hidden shadow-2xl">
        {loading ? (
          <div className="flex items-center justify-center py-20">
            <Loader2 className="animate-spin text-blue-400" size={32} />
          </div>
        ) : filteredLeads.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-20 text-slate-500">
            <Database size={48} className="mb-4 opacity-30" />
            <p className="text-sm font-bold">Nenhuma obra encontrada com estes filtros</p>
            <p className="text-xs mt-1">Experimente limpar os filtros de região ou tipologia</p>
          </div>
        ) : (
          <LeadTable leads={filteredLeads} onSave={fetchLeads} />
        )}
      </div>
    </div>
  );
}

function MetricCard({ icon, value, label, color }: { icon: React.ReactNode; value: number; label: string; color: string }) {
  return (
    <div className="bg-slate-900/60 border border-white/5 rounded-xl p-3 flex flex-col gap-1 shadow-sm">
      <div className={color}>{icon}</div>
      <span className={`text-xl font-black font-mono ${color}`}>{value.toLocaleString()}</span>
      <span className="text-[9px] text-slate-500 font-bold uppercase tracking-wider">{label}</span>
    </div>
  );
}
