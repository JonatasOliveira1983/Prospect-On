"use client";
import { useEffect, useState } from "react";
import {
  Flame,
  Building2,
  RefreshCw,
  Phone,
  MessageCircle,
  MapPin,
  ExternalLink,
  CheckCircle2,
  Search,
  Filter,
  ShieldCheck,
  ArrowRight,
  Clock,
  Layers,
  DollarSign,
  Briefcase,
  Camera,
  BookOpen
} from "lucide-react";
import { BACKEND, resolveLeadImageUrl } from "@/lib/api";
import { getCondoIntelligence, CondoIntel } from "@/lib/condoData";
import LeadDetailModal from "../../components/LeadDetailModal";

interface DemandItem {
  id: string;
  title: string;
  target_name: string;
  entity_type: "condominio" | "shopping" | "hospital";
  description: string;
  city: string;
  neighborhood: string;
  address: string;
  phone: string;
  email: string;
  source_url: string;
  urgency: string;
  score_urgencia: number;
  verified_at: string;
  created_at: string;
  is_mock: boolean;
  vision_image_url?: string;
  [key: string]: any;
}

export default function DemandasAtivasPage() {
  const [demands, setDemands] = useState<DemandItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [scanning, setScanning] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedCity, setSelectedCity] = useState<string>("todas");
  const [convertingId, setConvertingId] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState("");

  // Estado para o CRM
  const [selectedLeadForCrm, setSelectedLeadForCrm] = useState<any | null>(null);
  const [isCrmOpen, setIsCrmOpen] = useState(false);

  const loadDemands = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${BACKEND}/api/private-demands?limit=100`);
      const data = await res.json();
      if (data.success) {
        setDemands(data.data);
      }
    } catch (e) {
      console.error("Erro ao carregar demandas:", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDemands();
  }, []);

  const handleScan = async () => {
    setScanning(true);
    try {
      await fetch(`${BACKEND}/api/private-demands/scan`, { method: "POST" });
      setSuccessMsg("Varredura de Fachadas e Torres Prediais finalizada! Dados atualizados.");
      setTimeout(() => {
        loadDemands();
        setScanning(false);
        setTimeout(() => setSuccessMsg(""), 5000);
      }, 3000);
    } catch (e) {
      console.error(e);
      setScanning(false);
    }
  };

  const handleOpenCrm = async (demand: DemandItem) => {
    const userJson = localStorage.getItem("currentUser");
    const user = userJson ? JSON.parse(userJson) : null;
    const intel = getCondoIntelligence(demand.target_name);

    // Converte e garante que existe no banco
    try {
      await fetch(`${BACKEND}/api/private-demands/${demand.id}/convert`, {
        method: "POST",
        headers: {
          "X-User-Id": String(user?.id || 1)
        }
      });
    } catch (e) {
      console.error(e);
    }

    const resumoRico = (
      `🏛️ CNPJ: ${intel.cnpj} | Fundação: ${intel.fundacao} (${intel.idade} anos de existência).\n` +
      `⚠️ ALERTA LEI DE FACHADAS (NBR 5674): ${intel.ciclo_nbr}.\n` +
      `👤 Síndico / Gestão: ${intel.sindico}.\n` +
      `🌐 Website: ${intel.website} | Redes Sociais: ${intel.social}.\n` +
      `📝 Escopo de Obra: ${demand.description}`
    );

    const leadObject = {
      id: `conv_${demand.id}`,
      name: demand.target_name,
      address: demand.address,
      score: demand.score_urgencia,
      phone: demand.phone,
      responsavel_contato: demand.phone,
      responsavel_nome: intel.sindico,
      email: demand.email,
      website: intel.website,
      social_url: intel.social,
      source: `Inteligência Ativa NBR 5674 (${intel.idade} anos)`,
      pilar: "A",
      category: "condominio_vertical",
      intencao_ativa: 1,
      resumo_sinal: resumoRico,
      link_fonte: demand.source_url || intel.website,
      score_urgencia: demand.score_urgencia,
      categoria_demanda: `Pintura de Fachada (${intel.idade} anos de fundação)`,
      contact_status: "Aguardando Abordagem",
      is_favorite: 1,
      vision_image_url: intel.photo,
      cnpj: intel.cnpj,
      idade_anos: intel.idade,
      fundacao: intel.fundacao,
      torres: intel.torres,
      andares: intel.andares,
      area_fachada: intel.area_fachada_m2
    };

    setSelectedLeadForCrm(leadObject);
    setIsCrmOpen(true);
  };

  const handleConvert = async (demand: DemandItem) => {
    setConvertingId(demand.id);
    try {
      const userJson = localStorage.getItem("currentUser");
      const user = userJson ? JSON.parse(userJson) : null;
      const res = await fetch(`${BACKEND}/api/private-demands/${demand.id}/convert`, {
        method: "POST",
        headers: {
          "X-User-Id": String(user?.id || 1)
        }
      });
      const data = await res.json();
      if (data.success) {
        setSuccessMsg(`"${demand.target_name}" adicionado com sucesso aos seus Leads Elite!`);
        setTimeout(() => setSuccessMsg(""), 4000);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setConvertingId(null);
    }
  };

  // Filtragem
  const filteredDemands = demands.filter((d) => {
    const matchesCity = selectedCity === "todas" || d.city.toLowerCase().includes(selectedCity.toLowerCase());
    const matchesQuery =
      searchQuery === "" ||
      d.target_name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      d.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      d.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
      d.neighborhood.toLowerCase().includes(searchQuery.toLowerCase()) ||
      d.city.toLowerCase().includes(searchQuery.toLowerCase());
    return matchesCity && matchesQuery;
  });

  const citiesList = Array.from(new Set(demands.map((d) => d.city))).filter(Boolean);

  return (
    <div className="min-h-screen bg-slate-950 text-white p-6 md:p-10">
      {/* Cabeçalho */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-white/10 pb-6 mb-8">
        <div>
          <div className="flex items-center gap-2 mb-2">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-yellow-400/10 text-yellow-400 border border-yellow-400/30">
              <ShieldCheck className="w-3.5 h-3.5 text-yellow-400" />
              Alto Ticket • Obras de Fachadas, Torres e Condomínios Verticais
            </span>
          </div>
          <h1 className="text-3xl font-extrabold tracking-tight text-white flex items-center gap-3">
            <Flame className="w-8 h-8 text-yellow-400" />
            Demandas de Fachadas & Prédios
          </h1>
          <p className="text-slate-400 text-sm mt-1">
            Condomínios verticais e torres comerciais mapeados para recuperação de pastilhas, hidrojateamento, impermeabilização e pintura com balancim.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <a
            href={`${BACKEND}/api/manual-tatico-pintura/pdf`}
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center gap-2 px-3.5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-bold transition shadow-lg shadow-blue-600/20 text-xs sm:text-sm cursor-pointer"
            title="Abrir Manual Tático de 8 Páginas A4 com Cartas na Manga e Minutas"
          >
            <BookOpen className="w-4 h-4 text-blue-200" />
            <span>Manual Tático (8 Folhas A4)</span>
          </a>

          <button
            onClick={loadDemands}
            className="p-2.5 rounded-xl bg-slate-900 border border-white/10 text-slate-300 hover:text-white hover:bg-slate-800 transition cursor-pointer"
            title="Atualizar lista"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
          </button>

          <button
            onClick={handleScan}
            disabled={scanning}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-yellow-400 hover:bg-yellow-300 text-slate-950 font-bold transition shadow-lg shadow-yellow-400/20 disabled:opacity-50 text-sm cursor-pointer"
          >
            <RefreshCw className={`w-4 h-4 ${scanning ? "animate-spin" : ""}`} />
            {scanning ? "Sincronizando..." : "Sincronizar Fachadas"}
          </button>
        </div>
      </div>

      {/* Alerta de Sucesso */}
      {successMsg && (
        <div className="mb-6 p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 flex items-center gap-3 text-sm">
          <CheckCircle2 className="w-5 h-5 text-emerald-400 shrink-0" />
          <span>{successMsg}</span>
        </div>
      )}

      {/* Painel de Métricas de Alto Ticket */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
        <div className="p-5 rounded-2xl border bg-slate-900/60 border-white/10">
          <div className="flex items-center justify-between text-slate-400 mb-1">
            <span className="text-xs uppercase tracking-wider font-semibold">Torres & Condomínios Mapeados</span>
            <Building2 className="w-4 h-4 text-yellow-400" />
          </div>
          <div className="text-3xl font-black text-white">{demands.length}</div>
          <div className="text-xs text-yellow-400 font-medium mt-1">100% Obras de Fachada Vertical</div>
        </div>

        <div className="p-5 rounded-2xl border bg-slate-900/60 border-white/10">
          <div className="flex items-center justify-between text-slate-400 mb-1">
            <span className="text-xs uppercase tracking-wider font-semibold">Pólos Regionais</span>
            <MapPin className="w-4 h-4 text-sky-400" />
          </div>
          <div className="text-3xl font-black text-white">{citiesList.length}</div>
          <div className="text-xs text-slate-400 mt-1">Santos, SP, Campinas, SJC, Alphaville, Guarujá</div>
        </div>

        <div className="p-5 rounded-2xl border bg-slate-900/60 border-white/10">
          <div className="flex items-center justify-between text-slate-400 mb-1">
            <span className="text-xs uppercase tracking-wider font-semibold">Faixa Estimada de Contrato</span>
            <DollarSign className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-2xl font-bold text-white">R$ 60k a R$ 450k+</div>
          <div className="text-xs text-emerald-400 font-medium mt-1">Alta comissão por fechamento</div>
        </div>
      </div>

      {/* Barra de Busca e Filtro de Cidade */}
      <div className="flex flex-col sm:flex-row items-center gap-3 mb-6 bg-slate-900/60 p-3 rounded-2xl border border-white/5">
        <div className="relative flex-1 w-full">
          <Search className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Buscar por condomínio, bairro (Gonzaga, Moema, Cambuí), escopo de obra..."
            className="w-full pl-10 pr-4 py-2.5 bg-slate-950 border border-white/10 rounded-xl text-sm text-white placeholder-slate-500 focus:outline-none focus:border-yellow-400 transition"
          />
        </div>

        <div className="flex items-center gap-2 w-full sm:w-auto">
          <Filter className="w-4 h-4 text-slate-400 shrink-0 ml-1" />
          <select
            value={selectedCity}
            onChange={(e) => setSelectedCity(e.target.value)}
            className="bg-slate-950 border border-white/10 rounded-xl px-3 py-2.5 text-sm text-white focus:outline-none focus:border-yellow-400 cursor-pointer"
          >
            <option value="todas">Todas as Cidades ({demands.length})</option>
            {citiesList.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </div>
      </div>

      {/* Grid de Cards de Fachadas Prediais */}
      {loading ? (
        <div className="flex flex-col items-center justify-center py-20 text-slate-500">
          <RefreshCw className="w-8 h-8 animate-spin mb-3 text-yellow-400" />
          <p>Carregando oportunidades prediais...</p>
        </div>
      ) : filteredDemands.length === 0 ? (
        <div className="text-center py-20 bg-slate-900/20 rounded-2xl border border-white/5">
          <p className="text-slate-400 text-base">Nenhum condomínio encontrado com os filtros selecionados.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
          {filteredDemands.map((demand) => {
            const rawPhone = demand.phone.replace(/\D/g, "");
            const whatsappMsg = encodeURIComponent(
              `Olá! Sou da ProspectOne. Identificamos que o ${demand.target_name} está avaliando propostas para ${demand.title}. Gostaríamos de apresentar nosso laudo técnico e portfólio de restauração predial.`
            );
            const whatsappUrl = `https://wa.me/55${rawPhone}?text=${whatsappMsg}`;
            const intel = getCondoIntelligence(demand.target_name);

            const cardMapsUrl = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(intel.maps_query || `${demand.target_name}, ${intel.address || demand.address}`)}`;
            const cardStreetViewUrl = `https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=${intel.street_lat},${intel.street_lng}`;

            return (
              <div
                key={demand.id}
                className="bg-slate-900/80 border border-white/10 hover:border-yellow-400/50 rounded-2xl p-6 flex flex-col justify-between transition-all duration-300 shadow-xl group hover:shadow-yellow-400/10"
              >
                <div>
                  {/* Thumbnail de Fachada Baixada */}
                  <div className="relative h-36 w-full rounded-xl overflow-hidden mb-3 bg-slate-950 border border-white/10">
                    <img
                      src={resolveLeadImageUrl(demand.vision_image_url || intel.photo)}
                      alt={demand.target_name}
                      className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
                      onError={(e) => {
                        (e.target as HTMLImageElement).src = "/static/vistorias/fachada_alphaclub.jpg";
                      }}
                    />
                    <div className="absolute inset-0 bg-gradient-to-t from-slate-950/80 via-transparent to-transparent" />
                    <div className="absolute top-2 left-2 bg-black/75 backdrop-blur-md text-[9px] font-black uppercase tracking-wider text-emerald-400 px-2 py-0.5 rounded border border-emerald-500/30">
                      Foto Baixada • Obscura
                    </div>
                    <div className="absolute bottom-2 left-2 bg-slate-950/90 backdrop-blur-md text-[9px] font-mono font-bold text-white px-2 py-0.5 rounded border border-white/10">
                      CNPJ: {intel.cnpj}
                    </div>
                    <div className="absolute bottom-2 right-2 bg-amber-400/90 text-slate-950 text-[9px] font-black uppercase px-2 py-0.5 rounded">
                      {intel.idade} anos
                    </div>
                  </div>

                  {/* Tempo de Vida da Demanda & Solicitante Oficial */}
                  <div className="mb-3 p-2.5 rounded-xl bg-slate-950 border border-yellow-400/30 space-y-1.5 shadow-sm">
                    <div className="flex items-center justify-between text-xs gap-1">
                      <div className="flex items-center gap-1.5 text-yellow-300 font-bold truncate">
                        <Clock className="w-3.5 h-3.5 text-yellow-400 shrink-0" />
                        <span className="truncate">Pedido: {intel.data_pedido}</span>
                      </div>
                      <span className="text-[10px] font-black uppercase text-amber-300 bg-amber-500/20 border border-amber-500/40 px-2 py-0.5 rounded shrink-0">
                        Restam {intel.dias_restantes}d
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-[11px] text-slate-400 pt-1 border-t border-white/5 gap-1">
                      <span className="truncate">
                        👤 <strong className="text-white">{intel.solicitante_nome}</strong> ({intel.solicitante_cargo.split('(')[0].trim()})
                      </span>
                      <span className="text-emerald-400 font-bold shrink-0 text-[10px]">
                        Janela Aberta
                      </span>
                    </div>
                  </div>

                  {/* Topo: Tipo de Edificação e Score */}
                  <div className="flex items-center justify-between gap-2 mb-2">
                    <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-lg text-xs font-bold bg-sky-500/10 text-sky-300 border border-sky-500/30">
                      <Layers className="w-3 h-3 text-sky-400" />
                      {intel.torres} {intel.torres > 1 ? "Torres" : "Torre"} • {intel.andares} Andares
                    </span>
                    <span className="text-xs font-extrabold px-2.5 py-0.5 rounded-full bg-yellow-400/10 text-yellow-400 border border-yellow-400/30">
                      Score {demand.score_urgencia}
                    </span>
                  </div>

                  {/* Nome do Condomínio / Edifício */}
                  <h3 className="text-lg font-bold text-white group-hover:text-yellow-400 transition-colors line-clamp-1 mb-1">
                    {demand.target_name}
                  </h3>

                  {/* Título da Obra */}
                  <div className="text-xs text-yellow-400/90 font-semibold mb-3">
                    {demand.title}
                  </div>

                  {/* Escopo Técnico Detalhado com CNPJ e Idade */}
                  <div className="p-4 rounded-xl bg-slate-950 border border-white/10 text-xs text-slate-300 leading-relaxed mb-4 min-h-[90px]">
                    <div className="text-[11px] font-bold text-slate-400 uppercase tracking-wider mb-1.5 flex items-center justify-between">
                      <span className="flex items-center gap-1.5 text-yellow-400">
                        <Building2 className="w-3.5 h-3.5" />
                        Escopo da Obra
                      </span>
                      <span className="text-[10px] text-amber-400 font-mono">
                        {intel.ciclo_nbr}
                      </span>
                    </div>
                    {demand.description}
                  </div>

                  {/* Localização e Auditoria */}
                  <div className="space-y-2 text-xs text-slate-400 mb-4">
                    <div className="flex items-center gap-1.5">
                      <MapPin className="w-3.5 h-3.5 text-slate-500 shrink-0" />
                      <span className="truncate">{intel.address || demand.address}</span>
                    </div>
                    <div className="flex items-center justify-between text-[11px] pt-1.5 border-t border-white/5">
                      <a
                        href={cardStreetViewUrl}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 text-sky-400 hover:text-sky-300 font-bold hover:underline"
                        title="Ver fachada real no Google Street View 360°"
                      >
                        <Camera className="w-3.5 h-3.5 text-sky-400" /> Street View 360°
                      </a>
                      <a
                        href={cardMapsUrl}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 text-yellow-400 hover:text-yellow-300 font-bold hover:underline"
                        title="Ver ponto exato do prédio no Google Maps"
                      >
                        <MapPin className="w-3.5 h-3.5 text-yellow-400" /> Ponto Exato <ExternalLink className="w-3 h-3" />
                      </a>
                    </div>
                  </div>
                </div>

                {/* Ações Comerciais de Fechamento */}
                <div className="space-y-3 pt-3 border-t border-white/5">
                  {/* Botão de Abrir CRM com Informações Detalhadas */}
                  <button
                    onClick={() => handleOpenCrm(demand)}
                    className="w-full flex items-center justify-center gap-2 py-2.5 px-3 rounded-xl bg-gradient-to-r from-yellow-400 to-amber-500 hover:from-yellow-300 hover:to-amber-400 text-slate-950 text-xs font-black uppercase tracking-wider transition shadow-lg shadow-yellow-400/20 cursor-pointer"
                  >
                    <Briefcase className="w-4 h-4" />
                    Abrir CRM & Detalhes Completos
                  </button>

                  <div className="grid grid-cols-2 gap-2">
                    <a
                      href={`tel:${demand.phone}`}
                      className="flex items-center justify-center gap-1.5 py-2.5 px-3 rounded-xl bg-slate-800 hover:bg-slate-700 text-white text-xs font-bold transition"
                    >
                      <Phone className="w-3.5 h-3.5 text-emerald-400" />
                      Ligar ({demand.phone.split(" ")[0]})
                    </a>

                    <a
                      href={whatsappUrl}
                      target="_blank"
                      rel="noreferrer"
                      className="flex items-center justify-center gap-1.5 py-2.5 px-3 rounded-xl bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-300 border border-emerald-500/30 text-xs font-bold transition"
                    >
                      <MessageCircle className="w-3.5 h-3.5 text-emerald-400" />
                      WhatsApp Síndico
                    </a>
                  </div>

                  <button
                    onClick={() => handleConvert(demand)}
                    disabled={convertingId === demand.id}
                    className="w-full flex items-center justify-center gap-2 py-2.5 px-3 rounded-xl bg-slate-800/80 hover:bg-slate-700 text-slate-300 hover:text-white text-xs font-semibold transition border border-white/5 cursor-pointer disabled:opacity-50"
                  >
                    {convertingId === demand.id ? (
                      <RefreshCw className="w-3.5 h-3.5 animate-spin" />
                    ) : (
                      <ArrowRight className="w-3.5 h-3.5" />
                    )}
                    Mover para Meus Leads Elite
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Modal do CRM com Informações Detalhadas */}
      {selectedLeadForCrm && (
        <LeadDetailModal
          lead={selectedLeadForCrm}
          isOpen={isCrmOpen}
          onClose={() => {
            setIsCrmOpen(false);
            setSelectedLeadForCrm(null);
          }}
          onSave={() => {
            setIsCrmOpen(false);
            setSelectedLeadForCrm(null);
            loadDemands();
          }}
        />
      )}
    </div>
  );
}
