"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Lock, User, ArrowRight, ShieldCheck, Sparkles, Building2 } from "lucide-react";
import { BACKEND } from "../lib/api";

export default function Home() {
  const router = useRouter();
  const [email, setEmail] = useState("jonatasprojetos2013@gmail.com");
  const [password, setPassword] = useState("123");
  const [name, setName] = useState("");
  const [document, setDocument] = useState("");
  const [isRegisterMode, setIsRegisterMode] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [savedUser, setSavedUser] = useState<any>(null);

  useEffect(() => {
    try {
      const userJson = localStorage.getItem("currentUser");
      if (userJson) {
        setSavedUser(JSON.parse(userJson));
      }
    } catch (e) {
      console.error(e);
    }
  }, []);

  const handleLogin = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    const cleanUser = email.trim().toLowerCase();
    const cleanPass = password.trim();

    if (!cleanUser || !cleanPass) {
      setError("Preencha usuário e senha para acessar");
      return;
    }

    try {
      setLoading(true);
      setError("");

      const endpoint = isRegisterMode ? `${BACKEND}/api/auth/register` : `${BACKEND}/api/auth/login`;
      const payload = isRegisterMode
        ? { email: cleanUser, password: cleanPass, name: name.trim() || cleanUser.split("@")[0], document: document.trim() }
        : { email: cleanUser, password: cleanPass };

      const res = await fetch(endpoint, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        setError(errData.detail || (isRegisterMode ? "Erro ao criar conta" : "E-mail ou senha incorretos"));
        setLoading(false);
        return;
      }

      const data = await res.json();
      if (data.success && data.user) {
        localStorage.setItem("currentUser", JSON.stringify(data.user));
        window.location.href = isRegisterMode ? "/minha-conta" : "/dashboard";
      } else {
        setError("Erro ao autenticar no servidor");
        setLoading(false);
      }
    } catch (err) {
      console.error(err);
      setError("Sem conexão com o servidor da API");
      setLoading(false);
    }
  };

  const handleQuickEnter = () => {
    if (savedUser) {
      window.location.href = "/dashboard";
    } else {
      handleLogin();
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 flex flex-col items-center justify-center p-6 relative overflow-hidden font-['Outfit'] select-none">
      {/* Background glow effects */}
      <div className="absolute top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[500px] h-[500px] bg-yellow-500/10 rounded-full blur-[130px] pointer-events-none" />
      <div className="absolute bottom-1/4 left-1/2 -translate-x-1/2 translate-y-1/2 w-[400px] h-[400px] bg-cyan-500/5 rounded-full blur-[120px] pointer-events-none" />

      {/* Main Container */}
      <div className="relative z-10 w-full max-w-md flex flex-col items-center">
        {/* Brand Header */}
        <div className="flex flex-col items-center text-center mb-8">
          <div className="w-14 h-14 rounded-2xl bg-gradient-to-tr from-yellow-500 to-amber-300 p-[1px] shadow-2xl shadow-yellow-500/20 mb-4 flex items-center justify-center">
            <div className="w-full h-full bg-slate-950 rounded-2xl flex items-center justify-center">
              <Building2 className="text-yellow-400" size={28} />
            </div>
          </div>
          
          <h1 className="text-3xl sm:text-4xl font-black text-white tracking-tight flex items-center gap-1.5">
            PROSPECT<span className="text-yellow-400">ONE</span>
          </h1>
          <p className="text-xs uppercase tracking-[0.25em] text-slate-400 font-bold mt-1.5">
            Inteligência & Prospecção Ativa
          </p>
        </div>

        {/* Login Box */}
        <div className="w-full bg-slate-900/80 backdrop-blur-2xl border border-white/10 rounded-3xl p-6 sm:p-8 shadow-[0_20px_50px_rgba(0,0,0,0.6)]">
          {savedUser ? (
            <div className="flex flex-col gap-4">
              <div className="p-4 rounded-2xl bg-white/5 border border-white/10 flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-yellow-400/20 text-yellow-400 flex items-center justify-center font-black text-sm">
                  {savedUser.name ? savedUser.name.charAt(0).toUpperCase() : "U"}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-white text-sm font-bold truncate">{savedUser.name || "Usuário"}</p>
                  <p className="text-slate-400 text-xs truncate">{savedUser.email}</p>
                </div>
                <ShieldCheck size={18} className="text-emerald-400 shrink-0" />
              </div>

              {error && (
                <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-xs font-bold text-center">
                  {error}
                </div>
              )}

              <button
                onClick={handleQuickEnter}
                disabled={loading}
                className="w-full bg-yellow-400 hover:bg-yellow-300 active:scale-[0.98] text-slate-950 font-black py-3.5 px-6 rounded-2xl transition-all duration-200 text-sm flex items-center justify-center gap-2 shadow-[0_0_25px_rgba(250,204,21,0.3)] hover:shadow-[0_0_35px_rgba(250,204,21,0.5)] cursor-pointer"
              >
                <span>{loading ? "Acessando..." : (isRegisterMode ? "Criar Conta Gratuita" : "Entrar no Sistema")}</span>
                <ArrowRight size={18} />
              </button>

              <button
                onClick={() => {
                  localStorage.removeItem("currentUser");
                  setSavedUser(null);
                }}
                className="text-xs text-slate-500 hover:text-slate-300 transition-colors text-center mt-1"
              >
                Alternar conta de acesso
              </button>
            </div>
          ) : (
            <form onSubmit={handleLogin} className="flex flex-col gap-4">
              <div className="flex rounded-2xl bg-slate-950/70 p-1 border border-white/10">
                <button
                  type="button"
                  onClick={() => { setIsRegisterMode(false); setError(""); }}
                  className={`flex-1 py-2 rounded-xl text-xs font-black transition-all ${!isRegisterMode ? "bg-yellow-400 text-slate-950" : "text-slate-400 hover:text-white"}`}
                >
                  Entrar
                </button>
                <button
                  type="button"
                  onClick={() => { setIsRegisterMode(true); setEmail(""); setPassword(""); setError(""); }}
                  className={`flex-1 py-2 rounded-xl text-xs font-black transition-all ${isRegisterMode ? "bg-yellow-400 text-slate-950" : "text-slate-400 hover:text-white"}`}
                >
                  Criar Conta Gratuita
                </button>
              </div>

              {error && (
                <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-xs font-bold text-center">
                  {error}
                </div>
              )}

              {isRegisterMode && (
                <>
                  <div className="space-y-1.5">
                    <label className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">Nome / Empresa</label>
                    <input
                      type="text"
                      value={name}
                      onChange={(e) => setName(e.target.value)}
                      placeholder="Seu nome ou Razão Social"
                      required
                      className="w-full bg-slate-950/80 border border-white/10 rounded-2xl px-4 py-3 text-sm text-white placeholder-slate-600 outline-none focus:border-yellow-400 focus:ring-1 focus:ring-yellow-400/20 transition-all"
                    />
                  </div>
                  <div className="space-y-1.5">
                    <label className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">CNPJ / CPF (opcional)</label>
                    <input
                      type="text"
                      value={document}
                      onChange={(e) => setDocument(e.target.value)}
                      placeholder="00.000.000/0001-00"
                      className="w-full bg-slate-950/80 border border-white/10 rounded-2xl px-4 py-3 text-sm text-white placeholder-slate-600 outline-none focus:border-yellow-400 focus:ring-1 focus:ring-yellow-400/20 transition-all"
                    />
                  </div>
                </>
              )}

              <div className="space-y-1.5">
                <label className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">E-mail</label>
                <div className="relative">
                  <User className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500" size={16} />
                  <input
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="jonatasprojetos2013@gmail.com"
                    required
                    className="w-full bg-slate-950/80 border border-white/10 rounded-2xl pl-11 pr-4 py-3 text-sm text-white placeholder-slate-600 outline-none focus:border-yellow-400 focus:ring-1 focus:ring-yellow-400/20 transition-all"
                  />
                </div>
              </div>

              <div className="space-y-1.5">
                <label className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">Senha</label>
                <div className="relative">
                  <Lock className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500" size={16} />
                  <input
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="••••••••"
                    required
                    className="w-full bg-slate-950/80 border border-white/10 rounded-2xl pl-11 pr-4 py-3 text-sm text-white placeholder-slate-600 outline-none focus:border-yellow-400 focus:ring-1 focus:ring-yellow-400/20 transition-all"
                  />
                </div>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full bg-yellow-400 hover:bg-yellow-300 active:scale-[0.98] text-slate-950 font-black py-3.5 px-6 rounded-2xl transition-all duration-200 text-sm flex items-center justify-center gap-2 shadow-[0_0_25px_rgba(250,204,21,0.3)] hover:shadow-[0_0_35px_rgba(250,204,21,0.5)] mt-2 cursor-pointer"
              >
                <span>{loading ? "Acessando..." : (isRegisterMode ? "Criar Conta Gratuita" : "Entrar no Sistema")}</span>
                <ArrowRight size={18} />
              </button>
            </form>
          )}
        </div>

        {/* Footer info */}
        <div className="mt-8 text-center text-slate-600 text-[11px] font-medium tracking-wide">
          ProspectOne &copy; {new Date().getFullYear()} &bull; Todos os direitos reservados
        </div>
      </div>
    </div>
  );
}
