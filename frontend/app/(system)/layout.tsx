"use client";
import Sidebar from "../components/Sidebar";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { LayoutDashboard, Target, Users, User, FileText, LogOut, Compass, ShieldCheck, Menu, X, Monitor, Smartphone } from "lucide-react";

export default function SystemLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const pathname = usePathname();
  const router = useRouter();
  const [authorized, setAuthorized] = useState(false);
  const [currentUser, setCurrentUser] = useState<any>(null);
  const [viewMode, setViewMode] = useState<"desktop" | "app">("desktop");
  const [drawerOpen, setDrawerOpen] = useState(false);

  useEffect(() => {
    const savedMode = localStorage.getItem("viewMode");
    if (savedMode === "app" || (typeof window !== "undefined" && window.innerWidth < 1024 && !savedMode)) {
      setViewMode("app");
    }
    const onModeChange = () => {
      setViewMode(localStorage.getItem("viewMode") === "app" ? "app" : "desktop");
    };
    window.addEventListener("viewmodechange", onModeChange);
    return () => window.removeEventListener("viewmodechange", onModeChange);
  }, []);

  const toggleViewMode = (mode: "desktop" | "app") => {
    setViewMode(mode);
    localStorage.setItem("viewMode", mode);
    window.dispatchEvent(new Event("viewmodechange"));
    setDrawerOpen(false);
  };

  useEffect(() => {
    const userJson = localStorage.getItem("currentUser");
    if (!userJson) {
      router.push("/");
      return;
    }

    try {
      const user = JSON.parse(userJson);
      setCurrentUser(user);

      if ((pathname === "/admin" || pathname === "/usuarios" || pathname === "/configuracoes") && user.role !== "admin") {
        router.push("/dashboard");
        return;
      }

      setAuthorized(true);
    } catch (e) {
      console.error(e);
      router.push("/");
    }
  }, [pathname, router]);

  if (!authorized) {
    return (
      <div className="bg-otto-blue min-h-screen flex items-center justify-center text-white">
        <div className="flex flex-col items-center gap-4">
          <div className="w-10 h-10 border-4 border-yellow-400 border-t-transparent rounded-full animate-spin"></div>
          <p className="font-bold text-sm tracking-widest text-yellow-400 uppercase">Autenticando...</p>
        </div>
      </div>
    );
  }

  const isAdmin = currentUser?.role === "admin";

  const handleLogout = () => {
    localStorage.removeItem("currentUser");
    router.push("/");
  };

  return (
    <div className="bg-otto-blue text-foreground min-h-screen transition-colors duration-200">
      <div className={`flex flex-col ${viewMode === "desktop" ? "lg:flex-row" : ""}`}>
        {viewMode === "desktop" && <Sidebar />}
        <main className={`flex-1 flex flex-col min-h-screen transition-all duration-300 ${
          viewMode === "desktop" ? "lg:ml-72" : "w-full max-w-[480px] mx-auto border-x border-white/10 shadow-2xl bg-slate-950/60"
        }`}>
          {/* Top Header (Mobile + Modo Aplicativo) */}
          <header className={`${viewMode === "app" ? "flex" : "lg:hidden flex"} sticky top-0 z-40 w-full items-center justify-between px-4 py-3 bg-slate-950/95 backdrop-blur-xl border-b border-yellow-400/20 shadow-[0_10px_30px_rgba(0,0,0,0.5)]`}>
            <div className="flex items-center gap-3">
              <button
                onClick={() => setDrawerOpen(true)}
                className="p-2 rounded-xl bg-white/5 text-white hover:bg-white/10 cursor-pointer"
                aria-label="Abrir menu"
              >
                <Menu size={20} />
              </button>
              <Link href="/dashboard" className="flex items-center gap-2">
                <span className="font-black text-lg tracking-tight text-white">PROSPECT<span className="text-yellow-400">ONE</span></span>
              </Link>
            </div>

            <div className="flex items-center gap-2">
              {isAdmin && (
                <Link
                  href="/admin"
                  className="px-2.5 py-1.5 rounded-xl bg-yellow-400/15 border border-yellow-400/30 text-yellow-300 text-[10px] font-black uppercase flex items-center gap-1"
                >
                  <ShieldCheck size={13} /> ADM
                </Link>
              )}
              <button
                onClick={() => toggleViewMode(viewMode === "app" ? "desktop" : "app")}
                className="px-2.5 py-1.5 rounded-xl bg-cyan-500/15 border border-cyan-500/30 text-cyan-300 text-[10px] font-black uppercase flex items-center gap-1 cursor-pointer"
                title="Alternar Modo Desktop / App"
              >
                {viewMode === "app" ? <Monitor size={13} /> : <Smartphone size={13} />}
                <span>{viewMode === "app" ? "Desktop" : "App"}</span>
              </button>
            </div>
          </header>

          {/* Drawer Retrátil Modo App */}
          {drawerOpen && (
            <div className="fixed inset-0 z-[90] bg-slate-950/80 backdrop-blur-sm flex">
              <div className="w-72 h-full bg-slate-950 border-r border-white/10 p-5 flex flex-col justify-between">
                <div className="space-y-4">
                  <div className="flex items-center justify-between border-b border-white/10 pb-3">
                    <span className="font-black text-white text-lg">PROSPECT<span className="text-yellow-400">ONE</span></span>
                    <button onClick={() => setDrawerOpen(false)} className="p-1.5 text-slate-400 hover:text-white cursor-pointer">
                      <X size={20} />
                    </button>
                  </div>
                  <nav className="space-y-1.5 text-sm">
                    <Link onClick={() => setDrawerOpen(false)} href="/dashboard" className="flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-200 hover:bg-white/5 font-bold"><LayoutDashboard size={17} /> Cockpit</Link>
                    <Link onClick={() => setDrawerOpen(false)} href="/captacao-oportunidades" className="flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-200 hover:bg-white/5 font-bold"><Compass size={17} /> Captação PNCP</Link>
                    <Link onClick={() => setDrawerOpen(false)} href="/leads-quentes" className="flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-200 hover:bg-white/5 font-bold"><Target size={17} /> Leads Elite</Link>
                    <Link onClick={() => setDrawerOpen(false)} href="/documentos" className="flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-200 hover:bg-white/5 font-bold"><FileText size={17} /> Documentos</Link>
                    {isAdmin && (
                      <>
                        <Link onClick={() => setDrawerOpen(false)} href="/admin" className="flex items-center gap-3 px-3 py-2.5 rounded-xl text-yellow-300 bg-yellow-400/10 border border-yellow-400/20 font-black"><ShieldCheck size={17} /> Painel ADM</Link>
                        <Link onClick={() => setDrawerOpen(false)} href="/usuarios" className="flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-200 hover:bg-white/5 font-bold"><Users size={17} /> Usuários</Link>
                      </>
                    )}
                    <Link onClick={() => setDrawerOpen(false)} href="/minha-conta" className="flex items-center gap-3 px-3 py-2.5 rounded-xl text-slate-200 hover:bg-white/5 font-bold"><User size={17} /> Minha Conta</Link>
                  </nav>
                </div>

                <div className="space-y-2 border-t border-white/10 pt-4">
                  <button
                    onClick={() => toggleViewMode("desktop")}
                    className="w-full py-2.5 rounded-xl bg-cyan-500/15 text-cyan-300 text-xs font-black flex items-center justify-center gap-2 cursor-pointer"
                  >
                    <Monitor size={15} /> Modo Desktop
                  </button>
                  <button
                    onClick={handleLogout}
                    className="w-full py-2.5 rounded-xl bg-red-500/15 text-red-400 text-xs font-black flex items-center justify-center gap-2 cursor-pointer"
                  >
                    <LogOut size={15} /> Sair da Conta
                  </button>
                </div>
              </div>
              <div className="flex-1" onClick={() => setDrawerOpen(false)} />
            </div>
          )}

          <div className={`flex-1 ${viewMode === "app" ? "p-3 pb-24" : "p-4 lg:p-10 pb-24 lg:pb-10"}`}>
            {children}
          </div>
          <footer className="w-full bg-slate-950/30 border-t border-white/5 py-6 px-4 text-center text-slate-500 text-xs mt-auto pb-24 lg:pb-6">
            <p className="mb-2">&copy; {new Date().getFullYear()} ProspectOne. Todos os direitos reservados. Motor de Inteligência <span className="text-yellow-400 font-black tracking-widest text-[9px] border border-yellow-400/30 px-1 rounded">PROSPECTONE</span></p>
            <div className="flex justify-center gap-6 mt-3">
              <Link href="/politica-privacidade" className="hover:text-yellow-400 transition-colors">Política de Privacidade</Link>
              <Link href="/termos-uso" className="hover:text-yellow-400 transition-colors">Termos de Uso</Link>
            </div>
          </footer>
        </main>
      </div>
      
      {/* Mobile / Modo App Bottom Nav */}
      <div className={`${viewMode === "app" ? "flex" : "lg:hidden flex"} fixed bottom-0 left-0 right-0 h-16 bg-slate-950/95 backdrop-blur-xl border-t border-yellow-400/20 z-50 items-center justify-around px-2 shadow-[0_-10px_30px_rgba(0,0,0,0.5)]`}>
        <Link href="/dashboard" className={`p-2 min-h-[44px] transition-all flex flex-col items-center justify-center ${pathname === "/dashboard" ? "text-yellow-400 scale-105" : "text-slate-400 hover:text-yellow-400 active:scale-90"}`}>
          <LayoutDashboard size={19} />
          <span className="text-[9px] font-black mt-0.5 tracking-tighter uppercase">Cockpit</span>
        </Link>
        <Link href="/captacao-oportunidades" className={`p-2 min-h-[44px] transition-all flex flex-col items-center justify-center ${pathname === "/captacao-oportunidades" ? "text-yellow-400 scale-105" : "text-slate-400 hover:text-yellow-400 active:scale-90"}`}>
          <Compass size={19} />
          <span className="text-[9px] font-black mt-0.5 tracking-tighter uppercase">Captação</span>
        </Link>
        <Link href="/minha-conta" className={`p-2 min-h-[44px] transition-all flex flex-col items-center justify-center ${pathname === "/minha-conta" ? "text-yellow-400 scale-105" : "text-slate-400 hover:text-yellow-400 active:scale-90"}`}>
          <User size={19} />
          <span className="text-[9px] font-black mt-0.5 tracking-tighter uppercase">Conta</span>
        </Link>
        {isAdmin && (
          <Link href="/admin" className={`p-2 min-h-[44px] transition-all flex flex-col items-center justify-center ${pathname === "/admin" ? "text-yellow-400 scale-105" : "text-amber-300 hover:text-yellow-400 active:scale-90"}`}>
            <ShieldCheck size={19} />
            <span className="text-[9px] font-black mt-0.5 tracking-tighter uppercase">ADM</span>
          </Link>
        )}
        <button
          onClick={handleLogout}
          className="p-2 min-h-[44px] transition-all flex flex-col items-center justify-center text-red-400 hover:text-red-300 active:scale-90"
        >
          <LogOut size={19} />
          <span className="text-[9px] font-black mt-0.5 tracking-tighter uppercase">Sair</span>
        </button>
      </div>
    </div>
  );
}
