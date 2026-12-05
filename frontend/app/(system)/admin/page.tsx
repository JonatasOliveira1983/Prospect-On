"use client";

import React, { useEffect, useState } from "react";
import {
  ShieldCheck,
  Users,
  Search,
  Database,
  FileText,
  Download,
  Trash2,
  KeyRound,
  RefreshCw,
  Activity,
  Sparkles,
  CheckCircle2,
  AlertTriangle,
} from "lucide-react";
import { api } from "../../../lib/api";

export default function AdminControlPanelPage() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [searchFilter, setSearchFilter] = useState("");
  const [currentUser, setCurrentUser] = useState<any>(null);

  const [resetUserId, setResetUserId] = useState<number | null>(null);
  const [newPass, setNewPass] = useState("");
  const [msg, setMsg] = useState("");

  useEffect(() => {
    try {
      setCurrentUser(JSON.parse(localStorage.getItem("currentUser") || "{}"));
    } catch {}
    loadOverview();
  }, []);

  const loadOverview = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await api.adminOverview();
      if (!res.ok) {
        const e = await res.json().catch(() => ({}));
        throw new Error(e.detail || "Sem permissão administrativa");
      }
      setData(await res.json());
    } catch (err: any) {
      setError(err.message || "Erro ao carregar Painel ADM");
    } finally {
      setLoading(false);
    }
  };

  const handleResetPassword = async (uid: number) => {
    if (!newPass.trim()) return;
    const res = await api.adminResetPassword(uid, newPass.trim());
    if (res.ok) {
      setMsg(`Senha do usuário #${uid} atualizada!`);
      setResetUserId(null);
      setNewPass("");
      setTimeout(() => setMsg(""), 4000);
    }
  };

  const handleDeleteUser = async (uid: number, email: string) => {
    if (uid === currentUser?.id) return;
    if (!confirm(`Remover o usuário ${email}?`)) return;
    const res = await api.adminDeleteUser(uid);
    if (res.ok) {
      setMsg(`Usuário ${email} removido.`);
      loadOverview();
      setTimeout(() => setMsg(""), 4000);
    }
  };

  const handleExportCsv = () => {
    if (!data?.users) return;
    const headers = ["ID", "Nome", "Email", "Perfil", "Nicho", "Empresa", "UFs", "Buscas", "Salvas", "CriadoEm"];
    const rows = data.users.map((u: any) =>
      [u.id, u.name, u.email, u.role, u.niche, u.company_name, u.target_ufs, u.searches_count, u.saved_count, u.created_at]
        .map((v) => `"${String(v ?? "").replace(/"/g, '""')}"`)
        .join(",")
    );
    const csv = [headers.join(","), ...rows].join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `prospectone_usuarios_${new Date().toISOString().slice(0, 10)}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const filteredUsers = (data?.users || []).filter((u: any) => {
    const q = searchFilter.trim().toLowerCase();
    if (!q) return true;
    return (
      (u.name || "").toLowerCase().includes(q) ||
      (u.email || "").toLowerCase().includes(q) ||
      (u.niche || "").toLowerCase().includes(q) ||
      (u.company_name || "").toLowerCase().includes(q)
    );
  });

  const stats = data?.stats || {};
  const sys = data?.system || {};

  return (
    <div className="max-w-7xl mx-auto space-y-6 animate-fadeIn">
      {/* Cabeçalho ADM */}
      <div className="flex flex-wrap items-center justify-between gap-4 bg-slate-950/70 border border-yellow-400/25 rounded-3xl p-6 shadow-2xl">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 rounded-2xl bg-yellow-400/15 border border-yellow-400/30 flex items-center justify-center text-yellow-400">
            <ShieldCheck size={26} />
          </div>
          <div>
            <h1 className="text-2xl font-black text-white tracking-tight">Painel ADM Mestre</h1>
            <p className="text-xs text-slate-400">
              Controle geral da plataforma: usuários isolados, buscas PNCP, dossiês Hermes+Laya e saúde do sistema.
            </p>
          </div>
        </div>

        <div className="flex flex-wrap gap-2">
          <button
            onClick={handleExportCsv}
            className="px-4 py-2.5 rounded-xl bg-white/5 hover:bg-white/10 border border-white/10 text-xs font-bold text-slate-200 flex items-center gap-1.5 cursor-pointer"
          >
            <Download size={14} /> Exportar CSV
          </button>
          <button
            onClick={loadOverview}
            className="px-4 py-2.5 rounded-xl bg-yellow-400 hover:bg-yellow-300 text-slate-950 text-xs font-black flex items-center gap-1.5 cursor-pointer"
          >
            <RefreshCw size={14} /> Atualizar
          </button>
        </div>
      </div>

      {msg && (
        <div className="p-3 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 text-xs font-bold flex items-center gap-2">
          <CheckCircle2 size={15} /> {msg}
        </div>
      )}

      {error && (
        <div className="p-4 rounded-xl bg-red-500/15 border border-red-500/30 text-red-300 text-xs font-bold flex items-center gap-2">
          <AlertTriangle size={16} /> {error}
        </div>
      )}

      {loading ? (
        <div className="py-16 text-center text-slate-400 text-sm">Carregando telemetria administrativa...</div>
      ) : data && (
        <>
          {/* Cards de Métricas + Saúde */}
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
            <div className="bg-slate-900/70 border border-white/10 rounded-2xl p-4">
              <p className="text-[10px] font-bold uppercase text-slate-400">Usuários</p>
              <p className="text-2xl font-black text-white mt-1">{stats.total_users ?? 0}</p>
            </div>
            <div className="bg-slate-900/70 border border-white/10 rounded-2xl p-4">
              <p className="text-[10px] font-bold uppercase text-slate-400">Perfis c/ Nicho</p>
              <p className="text-2xl font-black text-yellow-400 mt-1">{stats.total_profiles ?? 0}</p>
            </div>
            <div className="bg-slate-900/70 border border-white/10 rounded-2xl p-4">
              <p className="text-[10px] font-bold uppercase text-slate-400">Buscas PNCP</p>
              <p className="text-2xl font-black text-cyan-400 mt-1">{stats.total_searches ?? 0}</p>
            </div>
            <div className="bg-slate-900/70 border border-white/10 rounded-2xl p-4">
              <p className="text-[10px] font-bold uppercase text-slate-400">Salvas Planilha</p>
              <p className="text-2xl font-black text-emerald-400 mt-1">{stats.total_saved ?? 0}</p>
            </div>
            <div className="bg-slate-900/70 border border-white/10 rounded-2xl p-4">
              <p className="text-[10px] font-bold uppercase text-slate-400">Dossiês A4</p>
              <p className="text-2xl font-black text-amber-300 mt-1">{stats.total_dossiers ?? 0}</p>
            </div>
            <div className="bg-slate-900/70 border border-emerald-500/20 rounded-2xl p-4">
              <p className="text-[10px] font-bold uppercase text-slate-400 flex items-center gap-1">
                <Database size={11} /> Banco Ativo
              </p>
              <p className="text-xs font-black text-emerald-300 mt-2">{sys.database}</p>
              <p className="text-[10px] text-slate-400 mt-0.5">
                Hermes IA: {sys.deepseek_configured ? "Ativo" : "Factual"}
              </p>
            </div>
          </div>

          {/* Lista de Usuários */}
          <div className="bg-slate-900/70 border border-white/10 rounded-3xl p-5 sm:p-6 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <h2 className="text-base font-black text-white flex items-center gap-2">
                <Users size={18} className="text-yellow-400" />
                <span>Usuários Cadastrados ({filteredUsers.length})</span>
              </h2>
              <div className="relative w-full sm:w-72">
                <Search size={14} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500" />
                <input
                  type="text"
                  value={searchFilter}
                  onChange={(e) => setSearchFilter(e.target.value)}
                  placeholder="Filtrar por nome, e-mail ou nicho..."
                  className="w-full bg-slate-950/80 border border-white/10 rounded-xl pl-9 pr-3 py-2 text-xs text-white placeholder-slate-500 focus:border-yellow-400 outline-none"
                />
              </div>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-white/10 text-slate-400 uppercase text-[10px]">
                    <th className="py-2.5 pr-3">ID / Usuário</th>
                    <th className="py-2.5 pr-3">Perfil</th>
                    <th className="py-2.5 pr-3">Nicho / Empresa</th>
                    <th className="py-2.5 pr-3">UFs</th>
                    <th className="py-2.5 pr-3">Uso</th>
                    <th className="py-2.5 text-right">Ações ADM</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/5">
                  {filteredUsers.map((u: any) => (
                    <tr key={u.id} className="hover:bg-white/[0.02]">
                      <td className="py-3 pr-3">
                        <div className="font-bold text-white">#{u.id} • {u.name}</div>
                        <div className="text-[11px] text-slate-400">{u.email}</div>
                      </td>
                      <td className="py-3 pr-3">
                        <span className={`px-2 py-0.5 rounded-full text-[10px] font-black uppercase ${
                          u.role === "admin"
                            ? "bg-yellow-400/20 text-yellow-300 border border-yellow-400/30"
                            : "bg-white/10 text-slate-300"
                        }`}>
                          {u.role}
                        </span>
                      </td>
                      <td className="py-3 pr-3">
                        <div className="text-slate-200 font-semibold">{u.niche || "Sem nicho"}</div>
                        <div className="text-[11px] text-slate-500">{u.company_name || "-"}</div>
                      </td>
                      <td className="py-3 pr-3 text-slate-300">{u.target_ufs}</td>
                      <td className="py-3 pr-3 text-slate-300">
                        <div>{u.searches_count} buscas</div>
                        <div className="text-[11px] text-emerald-400">{u.saved_count} salvas</div>
                      </td>
                      <td className="py-3 text-right">
                        <div className="inline-flex items-center gap-1.5">
                          {resetUserId === u.id ? (
                            <div className="inline-flex items-center gap-1">
                              <input
                                type="text"
                                value={newPass}
                                onChange={(e) => setNewPass(e.target.value)}
                                placeholder="Nova senha"
                                className="w-24 bg-slate-950 border border-yellow-400/40 rounded-lg px-2 py-1 text-[11px] text-white"
                              />
                              <button
                                onClick={() => handleResetPassword(u.id)}
                                className="px-2 py-1 rounded-lg bg-yellow-400 text-slate-950 font-black text-[10px] cursor-pointer"
                              >
                                OK
                              </button>
                            </div>
                          ) : (
                            <button
                              onClick={() => { setResetUserId(u.id); setNewPass(""); }}
                              className="p-1.5 rounded-lg bg-white/5 hover:bg-white/10 text-slate-300 cursor-pointer"
                              title="Redefinir senha"
                            >
                              <KeyRound size={14} />
                            </button>
                          )}
                          {u.id !== currentUser?.id && (
                            <button
                              onClick={() => handleDeleteUser(u.id, u.email)}
                              className="p-1.5 rounded-lg bg-red-500/10 hover:bg-red-500/20 text-red-400 cursor-pointer"
                              title="Excluir usuário"
                            >
                              <Trash2 size={14} />
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Últimas Buscas Globais */}
          <div className="bg-slate-900/70 border border-white/10 rounded-3xl p-5 sm:p-6 space-y-3">
            <h2 className="text-base font-black text-white flex items-center gap-2">
              <Activity size={18} className="text-cyan-400" />
              <span>Últimas Buscas PNCP na Plataforma</span>
            </h2>
            <div className="space-y-2">
              {(data.recent_searches || []).length === 0 ? (
                <p className="text-xs text-slate-500">Nenhuma busca registrada ainda.</p>
              ) : (
                data.recent_searches.map((s: any) => (
                  <div key={s.id} className="flex flex-wrap items-center justify-between gap-2 bg-slate-950/60 border border-white/5 rounded-xl px-4 py-2.5 text-xs">
                    <div>
                      <span className="font-bold text-white">{s.query || "Geral"}</span>
                      <span className="text-slate-400"> • {s.uf}{s.city ? `/${s.city}` : ""}</span>
                      <span className="text-slate-500"> • por {s.user_email}</span>
                    </div>
                    <span className="text-emerald-400 font-bold">{s.total_found} editais</span>
                  </div>
                ))
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
