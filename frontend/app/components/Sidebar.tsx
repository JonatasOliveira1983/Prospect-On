"use client";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { LayoutDashboard, Target, Users, User, LogOut, Bell, FileText, Flame, Building2, Compass, Sun, Moon, ShieldCheck, Smartphone } from "lucide-react";

import { BACKEND } from "@/lib/api";

export default function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const [currentUser, setCurrentUser] = useState<any>(null);
  const [pendingCount, setPendingCount] = useState(0);
  const [isDark, setIsDark] = useState(true);

  useEffect(() => {
    const saved = localStorage.getItem("theme");
    if (saved === "light") {
      setIsDark(false);
      document.documentElement.classList.add("light");
      document.documentElement.setAttribute("data-theme", "light");
    } else {
      setIsDark(true);
      document.documentElement.classList.remove("light");
      document.documentElement.setAttribute("data-theme", "dark");
    }
  }, []);

  const toggleTheme = () => {
    const nextDark = !isDark;
    setIsDark(nextDark);
    if (nextDark) {
      document.documentElement.classList.remove("light");
      document.documentElement.setAttribute("data-theme", "dark");
      localStorage.setItem("theme", "dark");
      window.dispatchEvent(new Event("themechange"));
    } else {
      document.documentElement.classList.add("light");
      document.documentElement.setAttribute("data-theme", "light");
      localStorage.setItem("theme", "light");
      window.dispatchEvent(new Event("themechange"));
    }
  };

  useEffect(() => {
    const userJson = localStorage.getItem("currentUser");
    if (userJson) {
      try {
        const user = JSON.parse(userJson);
        setCurrentUser(user);
      } catch (e) {
        console.error(e);
      }
    }
  }, []);

  useEffect(() => {
    if (!currentUser) return;
    const poll = async () => {
      try {
        const r = await fetch(`${BACKEND}/api/messages/unread`, {
          headers: { "X-User-Id": String(currentUser.id) }
        });
        const d = await r.json();
        setPendingCount(d.unread || 0);
      } catch (e) {}
    };
    poll();
    const iv = setInterval(poll, 10000);
    return () => clearInterval(iv);
  }, [currentUser]);

  const handleLogout = () => {
    localStorage.removeItem("currentUser");
    router.push("/");
  };

  const isAdmin = currentUser?.role === "admin";

  const menuItems = [
    { icon: LayoutDashboard, label: "Cockpit", href: "/dashboard" },
    { icon: Compass, label: "Captação de Oportunidades", href: "/captacao-oportunidades" },
    { icon: Flame, label: "Demandas Reais", href: "/demandas-ativas" },
    { icon: Target, label: "Leads Elite", href: "/leads-quentes" },
    { icon: FileText, label: "Documentos", href: "/documentos" },
    ...(isAdmin ? [
      { icon: ShieldCheck, label: "Painel ADM", href: "/admin" },
      { icon: Users, label: "Usuários", href: "/usuarios" },
    ] : []),
    { icon: User, label: "Minha Conta", href: "/minha-conta" }
  ];

  const switchToAppMode = () => {
    localStorage.setItem("viewMode", "app");
    window.dispatchEvent(new Event("viewmodechange"));
  };

  return (
    <aside className={`hidden lg:flex w-72 h-screen backdrop-blur-xl border-r flex-col p-6 fixed left-0 top-0 z-50 transition-colors duration-200 ${
      isDark ? "bg-slate-950/40 border-white/5" : "bg-white border-slate-200 shadow-sm"
    }`}>
      <Link href="/dashboard" className="flex items-center gap-3 px-2 mb-10 group select-none">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-yellow-500 to-amber-300 p-[1px] shadow-lg shadow-yellow-500/20 flex items-center justify-center shrink-0">
          <div className="w-full h-full bg-slate-950 rounded-xl flex items-center justify-center">
            <Building2 className="text-yellow-400 group-hover:scale-110 transition-transform" size={20} />
          </div>
        </div>
        <div className="flex flex-col">
          <span className={`font-black text-xl tracking-tight leading-tight ${
            isDark ? "text-white" : "text-slate-950"
          }`}>
            PROSPECT<span className="text-yellow-500">ONE</span>
          </span>
          <span className={`text-[9px] font-bold uppercase tracking-widest ${
            isDark ? "text-slate-500" : "text-slate-600"
          }`}>
            Inteligência Ativa
          </span>
        </div>
      </Link>

      <nav className="flex-1 space-y-1">
        {menuItems.map((item, i) => {
          const isActive = pathname === item.href;
          return (
            <Link
              key={i}
              href={item.href}
              className={`w-full flex items-center gap-3 px-4 py-3.5 rounded-xl transition-all duration-300 group ${
                isActive 
                  ? "bg-yellow-400 text-slate-950 font-black shadow-lg shadow-yellow-400/20" 
                  : isDark
                  ? "text-slate-400 hover:bg-yellow-400/5 hover:text-yellow-400 font-semibold"
                  : "text-slate-600 hover:bg-slate-100 hover:text-slate-950 font-bold"
              }`}
            >
              <item.icon size={20} className={isActive ? "text-slate-950" : isDark ? "group-hover:text-yellow-400" : "group-hover:text-slate-950"} />
              <span className="text-sm tracking-tight">{item.label}</span>
            </Link>
          );
        })}
      </nav>

      {pendingCount > 0 && (
        <div className="mb-4 p-3 bg-yellow-400/10 border border-yellow-400/20 rounded-xl animate-pulse">
          <div className="flex items-center gap-2 text-yellow-400 text-xs font-bold">
            <Bell size={14} />
            {pendingCount} mensagem{pendingCount > 1 ? 'ns' : ''} nova{pendingCount > 1 ? 's' : ''}
          </div>
          <p className="text-[9px] text-yellow-400/60 mt-1">{isAdmin ? "Mensagens dos leads" : "Respostas do administrador"}</p>
        </div>
      )}

      <div className={`mt-auto space-y-3 pt-4 border-t ${
        isDark ? "border-yellow-400/10" : "border-slate-200"
      }`}>
        <button
          onClick={toggleTheme}
          className={`w-full flex items-center justify-between px-3.5 py-2.5 rounded-xl transition-all duration-300 border ${
            isDark 
              ? "bg-slate-900/60 hover:bg-yellow-400/10 border-white/5 text-slate-300 hover:text-yellow-400" 
              : "bg-slate-100 hover:bg-slate-200 border-slate-300 text-slate-800 hover:text-slate-950 font-bold"
          }`}
          title="Alternar entre Modo Claro e Escuro"
        >
          <div className="flex items-center gap-2.5">
            {isDark ? <Sun size={17} className="text-yellow-400" /> : <Moon size={17} className="text-blue-600" />}
            <span className="font-bold text-xs tracking-tight">
              {isDark ? "Modo Claro" : "Modo Escuro"}
            </span>
          </div>
          <span className={`text-[10px] font-black uppercase px-1.5 py-0.5 rounded ${
            isDark ? "bg-slate-800 text-slate-400" : "bg-slate-200 text-slate-700"
          }`}>
            {isDark ? "Dark" : "Light"}
          </span>
        </button>

        <button
          onClick={switchToAppMode}
          className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-xl text-xs font-bold text-cyan-300 bg-cyan-500/10 hover:bg-cyan-500/20 border border-cyan-500/20 transition-all cursor-pointer"
        >
          <Smartphone size={14} />
          <span>Alternar para Modo App</span>
        </button>

        <button
          onClick={handleLogout}
          className={`w-full flex items-center gap-3 px-4 py-2.5 rounded-xl transition-all duration-300 text-red-500 hover:bg-red-500/10 font-bold`}
        >
          <LogOut size={18} />
          <span className="text-sm tracking-tight">Sair</span>
        </button>

        {/* OpenViking & MCP Engine Status Badge */}
        <div className={`p-3 rounded-xl border space-y-1 shadow-sm ${
          isDark ? "bg-slate-900/90 border-white/10" : "bg-slate-50 border-slate-200"
        }`}>
          <div className="flex items-center justify-between">
            <span className={`text-[10px] font-black uppercase tracking-wider flex items-center gap-1.5 ${
              isDark ? "text-white" : "text-slate-900"
            }`}>
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
              OpenViking Engine
            </span>
            <span className="text-[9px] font-black px-1.5 py-0.5 rounded bg-yellow-400/20 text-yellow-600 border border-yellow-400/40">
              MCP Online
            </span>
          </div>
          <div className={`text-[9px] font-mono truncate ${
            isDark ? "text-slate-400" : "text-slate-600"
          }`}>
            v4.0.0-PRO • VikingRAG (viking://)
          </div>
        </div>
      </div>
    </aside>
  );
}
