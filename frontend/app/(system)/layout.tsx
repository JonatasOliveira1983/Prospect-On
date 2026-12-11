"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import {
  User,
  LogOut,
  Compass,
  ShieldCheck,
  Menu,
  X,
  Monitor,
  Smartphone,
  FileSpreadsheet,
  Bell,
  TrendingUp,
  Radio,
  Settings,
  Lock,
  Building2,
  LayoutDashboard,
  Scale,
  Sparkles,
  Sun,
  Moon,
  Search,
} from "lucide-react";
import Sidebar from "../components/Sidebar";
import ProspectLogo from "../../components/ProspectLogo";
import ProspectLoader from "../../components/ProspectLoader";
import { useTheme } from "../../components/ThemeProvider";

export default function SystemLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const pathname = usePathname();
  const router = useRouter();
  const { theme, toggleTheme, mounted } = useTheme();
  const [authorized, setAuthorized] = useState(false);
  const [splashDone, setSplashDone] = useState(false);
  const [currentUser, setCurrentUser] = useState<any>(null);
  const [avatarUrl, setAvatarUrl] = useState<string>("");
  const [viewMode, setViewMode] = useState<"desktop" | "app">("desktop");
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [quickQuery, setQuickQuery] = useState("");

  useEffect(() => {
    const savedSidebar = localStorage.getItem("sidebarOpen");
    if (savedSidebar === "false") {
      setSidebarOpen(false);
    }
    const savedMode = localStorage.getItem("viewMode");
    if (
      savedMode === "app" ||
      (typeof window !== "undefined" && window.innerWidth < 1024 && !savedMode)
    ) {
      setViewMode("app");
    }
    const onModeChange = () => {
      setViewMode(localStorage.getItem("viewMode") === "app" ? "app" : "desktop");
    };
    window.addEventListener("viewmodechange", onModeChange);
    return () => window.removeEventListener("viewmodechange", onModeChange);
  }, []);

  const toggleSidebar = () => {
    setSidebarOpen((prev) => {
      const next = !prev;
      try {
        localStorage.setItem("sidebarOpen", String(next));
      } catch {}
      return next;
    });
  };

  const toggleViewMode = (mode: "desktop" | "app") => {
    setViewMode(mode);
    localStorage.setItem("viewMode", mode);
    window.dispatchEvent(new Event("viewmodechange"));
    setDrawerOpen(false);
  };

  useEffect(() => {
    const timer = setTimeout(() => setSplashDone(true), 1500);
    return () => clearTimeout(timer);
  }, []);

  useEffect(() => {
    const syncProfile = () => {
      const userJson = localStorage.getItem("currentUser");
      if (!userJson) {
        router.push("/login");
        return;
      }

      try {
        const user = JSON.parse(userJson);
        setCurrentUser(user);
        const emailKey = String(user?.email || "").trim().toLowerCase();
        const savedAvatar = emailKey ? localStorage.getItem(`userAvatar:${emailKey}`) : "";
        setAvatarUrl(user?.avatar_url || user?.picture || user?.photo_url || savedAvatar || "");

        const isAdminEmail = emailKey === "jonatasprojetos2013@gmail.com";
        if ((pathname === "/admin" || pathname === "/configuracoes") && !isAdminEmail) {
          router.push("/captacao-oportunidades");
          return;
        }

        setAuthorized(true);
      } catch (e) {
        console.error(e);
        router.push("/");
      }
    };

    syncProfile();
    window.addEventListener("userprofilechange", syncProfile);
    return () => window.removeEventListener("userprofilechange", syncProfile);
  }, [pathname, router]);

  if (!authorized || !splashDone) {
    return (
      <ProspectLoader
        label="Carregando ambiente de trabalho"
        sublabel="Validando sessão segura no Prospect-On"
      />
    );
  }

  const isAdmin =
    String(currentUser?.email || "").trim().toLowerCase() === "jonatasprojetos2013@gmail.com";

  const handleLogout = () => {
    localStorage.removeItem("currentUser");
    localStorage.removeItem("authToken");
    router.push("/");
  };

  const trialDaysLeft = (() => {
    const tier = String(currentUser?.plan_tier || "").toUpperCase();
    if (!["TRIAL_15D", "TRIAL_VOUCHER"].includes(tier) || !currentUser?.trial_expires_at) {
      return null;
    }
    const diff = new Date(currentUser.trial_expires_at).getTime() - Date.now();
    return Math.max(0, Math.ceil(diff / 86400000));
  })();

  const drawerLinkClass =
    "flex items-center gap-2.5 h-9 px-3 rounded-lg text-[13px] text-ink-secondary hover:text-ink hover:bg-surface font-normal transition-colors";

  const topNavClass = (active: boolean) =>
    `px-3 py-1.5 rounded-lg text-xs font-medium transition-colors inline-flex items-center gap-1.5 ${
      active
        ? "bg-brand/10 text-brand-ink font-semibold"
        : "text-ink-secondary hover:text-ink hover:bg-elevated/70"
    }`;

  const pageTitle = (() => {
    if (pathname === "/painel") return "Painel Executivo";
    if (pathname === "/captacao-oportunidades") return "Captação Nacional";
    if (pathname === "/dr-li") return "Dr. Li · Inteligência Jurídica";
    if (pathname === "/boletins") return "Boletim Diário";
    if (pathname === "/mercado") return "Mercado & CATMAT";
    if (pathname === "/sala-disputa") return "Sala de Disputa Stop-Loss";
    if (pathname === "/planos") return "Planos & Assinatura";
    if (pathname === "/minha-conta") return "Minha Conta & LGPD";
    if (pathname === "/admin") return "Painel Administrador";
    return "Prospect-On";
  })();

  const handleQuickSearch = (e: React.FormEvent) => {
    e.preventDefault();
    const q = quickQuery.trim();
    if (!q) {
      router.push("/captacao-oportunidades?tab=search");
      return;
    }
    router.push(`/captacao-oportunidades?tab=search&q=${encodeURIComponent(q)}`);
    setQuickQuery("");
  };

  return (
    <div className="bg-canvas text-ink min-h-screen">
      <div className="flex min-h-screen">
        {viewMode === "desktop" && sidebarOpen && <Sidebar />}
        <main
          className={`flex-1 min-w-0 overflow-x-clip flex flex-col min-h-screen transition-all duration-200 ${
            viewMode === "desktop"
              ? sidebarOpen
                ? "w-full lg:pl-64"
                : "w-full"
              : "w-full max-w-[480px] mx-auto border-x border-hairline bg-canvas"
          }`}
        >
          {/* Barra Superior Enxuta (Hambúrguer retrátil + Utilitários + Busca Rápida) */}
          {viewMode === "desktop" && (
            <header className="hidden lg:flex sticky top-0 z-40 w-full h-14 px-6 bg-surface/95 backdrop-blur-md border-b border-hairline items-center justify-between gap-4">
              <div className="flex items-center gap-3 min-w-0 flex-1">
                <button
                  type="button"
                  onClick={toggleSidebar}
                  title={sidebarOpen ? "Recolher menu lateral" : "Abrir menu lateral"}
                  aria-label={sidebarOpen ? "Recolher menu lateral" : "Abrir menu lateral"}
                  className="w-9 h-9 rounded-lg border border-hairline bg-elevated/70 hover:bg-elevated text-ink-secondary hover:text-ink inline-flex items-center justify-center shrink-0 transition-colors cursor-pointer"
                >
                  <Menu size={18} />
                </button>
                <span className="text-sm font-semibold text-ink whitespace-nowrap shrink-0">
                  {pageTitle}
                </span>
                <form onSubmit={handleQuickSearch} className="relative max-w-md w-full">
                  <Search
                    size={14}
                    className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-muted pointer-events-none"
                  />
                  <input
                    value={quickQuery}
                    onChange={(e) => setQuickQuery(e.target.value)}
                    placeholder="Buscar em 16+ portais, bolsas e Diários Oficiais..."
                    className="w-full h-9 pl-9 pr-3 rounded-lg bg-canvas border border-hairline text-xs text-ink placeholder:text-ink-muted focus:outline-none focus:border-brand transition-colors"
                  />
                </form>
              </div>

              <div className="flex items-center gap-2 shrink-0">
                <Link
                  href="/dr-li"
                  className={topNavClass(pathname === "/dr-li")}
                  title="Abrir Dr. Li Jurídico"
                >
                  <Scale size={14} />
                  <span>Dr. Li</span>
                </Link>
                {trialDaysLeft !== null && (
                  <Link
                    href="/planos"
                    className="h-8 px-3 rounded-lg bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 border border-emerald-500/30 text-xs font-semibold inline-flex items-center gap-1.5"
                  >
                    <Sparkles size={13} />
                    <span>
                      {trialDaysLeft > 0 ? `Trial: ${trialDaysLeft}d` : "Trial expirado"}
                    </span>
                  </Link>
                )}
                <Link
                  href="/planos"
                  className="h-8 px-3.5 rounded-lg bg-brand hover:bg-brand-hover text-white text-xs font-semibold inline-flex items-center gap-1.5 transition-colors"
                >
                  <span>Assinar Prospect-On</span>
                </Link>
                <button
                  type="button"
                  onClick={toggleTheme}
                  aria-label="Alternar tema"
                  className="w-8 h-8 rounded-lg border border-hairline bg-elevated hover:bg-canvas text-ink-secondary hover:text-ink inline-flex items-center justify-center cursor-pointer"
                >
                  {mounted && theme === "dark" ? <Sun size={14} /> : <Moon size={14} />}
                </button>
                {isAdmin && (
                  <Link
                    href="/admin"
                    className="h-8 px-2.5 rounded-lg border border-hairline bg-elevated hover:bg-canvas text-xs font-medium text-ink inline-flex items-center gap-1"
                  >
                    <ShieldCheck size={14} className="text-brand-ink" />
                    <span>Admin</span>
                  </Link>
                )}
                <Link
                  href="/minha-conta"
                  className="h-8 px-2.5 rounded-lg border border-hairline bg-elevated hover:bg-canvas text-xs font-medium text-ink inline-flex items-center gap-1.5"
                >
                  <User size={14} />
                  <span className="max-w-[110px] truncate">{currentUser?.name || "Conta"}</span>
                </Link>
                <button
                  type="button"
                  onClick={handleLogout}
                  title="Sair"
                  className="w-8 h-8 rounded-lg border border-hairline bg-elevated hover:bg-red-500/10 text-ink-muted hover:text-red-500 inline-flex items-center justify-center cursor-pointer"
                >
                  <LogOut size={14} />
                </button>
              </div>
            </header>
          )}

          {/* Top Header (Mobile + Modo Aplicativo) */}
          <header
            className={`${
              viewMode === "app" ? "flex" : "lg:hidden flex"
            } sticky top-0 z-40 w-full items-center justify-between px-4 h-14 bg-canvas/95 backdrop-blur-md border-b border-hairline`}
          >
            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={() => setDrawerOpen(true)}
                className="w-9 h-9 rounded-lg bg-surface border border-hairline text-ink-secondary hover:text-ink inline-flex items-center justify-center cursor-pointer"
                aria-label="Abrir menu"
              >
                <Menu size={18} strokeWidth={1.5} />
              </button>
              <Link href="/captacao-oportunidades" className="flex items-center">
                <ProspectLogo height={24} />
              </Link>
            </div>
          </header>

          {/* Drawer Retrátil */}
          {drawerOpen && (
            <div className="fixed inset-0 z-[90] bg-black/40 backdrop-blur-sm flex">
              <div className="w-72 h-full bg-elevated border-r border-hairline p-4 flex flex-col justify-between">
                <div className="space-y-4">
                  <div className="flex items-center justify-between border-b border-hairline pb-3">
                    <ProspectLogo height={24} />
                    <button
                      type="button"
                      onClick={() => setDrawerOpen(false)}
                      className="w-8 h-8 rounded-lg inline-flex items-center justify-center text-ink-muted hover:text-ink cursor-pointer"
                      aria-label="Fechar menu"
                    >
                      <X size={18} strokeWidth={1.5} />
                    </button>
                  </div>
                  <nav className="space-y-1">
                    <Link
                      onClick={() => setDrawerOpen(false)}
                      href="/captacao-oportunidades?tab=vault"
                      className={drawerLinkClass}
                    >
                      <Building2 size={16} strokeWidth={1.5} className="text-ink-muted" />
                      <span>Empresas Participantes</span>
                    </Link>
                    <Link
                      onClick={() => setDrawerOpen(false)}
                      href="/captacao-oportunidades?tab=search"
                      className={drawerLinkClass}
                    >
                      <Compass size={16} strokeWidth={1.5} className="text-ink-muted" />
                      <span>Captação Nacional</span>
                    </Link>
                    <Link
                      onClick={() => setDrawerOpen(false)}
                      href="/captacao-oportunidades?tab=saved"
                      className={drawerLinkClass}
                    >
                      <FileSpreadsheet size={16} strokeWidth={1.5} className="text-ink-muted" />
                      <span>Planilha e Kanban</span>
                    </Link>

                    {/* Módulos exclusivos de plano pago */}
                    {[
                      { icon: Bell, label: "Boletim diário" },
                      { icon: TrendingUp, label: "Mercado e Catmat" },
                      { icon: Radio, label: "Sala de disputa" },
                    ].map((mod) => {
                      const ModIcon = mod.icon;
                      return (
                        <Link
                          key={mod.label}
                          onClick={() => setDrawerOpen(false)}
                          href="/planos"
                          title="Exclusivo de planos pagos — clique para conhecer"
                          className="flex items-center justify-between gap-2 h-9 px-3 rounded-lg text-[13px] text-ink-muted hover:text-ink hover:bg-elevated/60 transition-colors"
                        >
                          <span className="inline-flex items-center gap-2.5 min-w-0">
                            <ModIcon size={16} strokeWidth={1.5} className="shrink-0 opacity-70" />
                            <span className="truncate">{mod.label}</span>
                          </span>
                          <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-surface border border-hairline text-[9px] font-semibold uppercase tracking-wide text-amber-600 dark:text-amber-300 shrink-0">
                            <Lock size={9} />
                            Plano Pago
                          </span>
                        </Link>
                      );
                    })}

                    <div className="pt-2 mt-2 border-t border-hairline space-y-1">
                      <Link
                        onClick={() => setDrawerOpen(false)}
                        href="/planos"
                        className={drawerLinkClass}
                      >
                        <TrendingUp size={16} strokeWidth={1.5} className="text-brand-ink" />
                        <span>Planos e Upgrade</span>
                      </Link>
                      <Link
                        onClick={() => setDrawerOpen(false)}
                        href="/minha-conta"
                        className={drawerLinkClass}
                      >
                        <User size={16} strokeWidth={1.5} className="text-ink-muted" />
                        <span>Minha conta</span>
                      </Link>
                      {isAdmin && (
                        <Link
                          onClick={() => setDrawerOpen(false)}
                          href="/admin"
                          className="flex items-center gap-2.5 h-9 px-3 rounded-lg text-[13px] text-brand-ink bg-brand-subtle font-medium"
                        >
                          <ShieldCheck size={16} strokeWidth={1.5} />
                          <span>Painel admin</span>
                        </Link>
                      )}
                      <Link
                        onClick={() => setDrawerOpen(false)}
                        href="/config"
                        className={drawerLinkClass}
                      >
                        <Settings size={16} strokeWidth={1.5} className="text-ink-muted" />
                        <span>Config</span>
                      </Link>
                    </div>
                  </nav>
                </div>

                {/* Rodapé: avatar circular + e-mail cadastrado + ícone de sair da conta */}
                <div className="border-t border-hairline pt-3 flex items-center justify-between gap-2">
                  <Link
                    href="/minha-conta"
                    onClick={() => setDrawerOpen(false)}
                    className="flex items-center gap-2.5 min-w-0 flex-1 px-1.5 py-1 rounded-lg hover:bg-surface transition-colors"
                    title="Abrir Minha conta"
                  >
                    {avatarUrl ? (
                      <img
                        src={avatarUrl}
                        alt={currentUser?.name || "Avatar"}
                        className="w-8 h-8 rounded-full object-cover border border-hairline shrink-0"
                      />
                    ) : (
                      <div className="w-8 h-8 rounded-full bg-surface border border-hairline flex items-center justify-center text-[11px] font-semibold text-ink shrink-0">
                        {(currentUser?.name || currentUser?.email || "U").slice(0, 2).toUpperCase()}
                      </div>
                    )}
                    <span className="text-xs text-ink truncate">
                      {currentUser?.email || ""}
                    </span>
                  </Link>
                  <button
                    type="button"
                    onClick={handleLogout}
                    className="w-8 h-8 rounded-lg text-[var(--status-danger)] hover:bg-[var(--status-danger-bg)] inline-flex items-center justify-center shrink-0 cursor-pointer transition-colors"
                    title="Sair da conta"
                    aria-label="Sair da conta"
                  >
                    <LogOut size={16} strokeWidth={1.5} />
                  </button>
                </div>
              </div>
              <div className="flex-1" onClick={() => setDrawerOpen(false)} />
            </div>
          )}

          <div
            className={`flex-1 min-w-0 flex flex-col ${
              viewMode === "app"
                ? "p-3 pb-2"
                : pathname === "/captacao-oportunidades"
                ? "p-3 sm:p-4 lg:p-6 pb-2 lg:pb-2"
                : "p-4 lg:p-6 pb-6"
            }`}
          >
            {children}
          </div>

          {/* Rodapé (oculto na tela de Captação/Chat para ancorar o composer no fundo) */}
          {pathname !== "/captacao-oportunidades" && (
            <footer className="w-full bg-surface border-t border-hairline py-4 px-6 text-ink-muted text-xs mt-auto pb-4">
              <div className="max-w-[1440px] mx-auto flex flex-col sm:flex-row items-center justify-between gap-4">
                <div className="flex items-center gap-3">
                  <ProspectLogo height={20} />
                  <span>© {new Date().getFullYear()} Prospect-On · Inteligência em licitações</span>
                </div>
                <div className="flex justify-center gap-6 font-medium">
                  <Link href="/politica-privacidade" className="hover:text-ink transition-colors">
                    Política de privacidade
                  </Link>
                  <Link href="/termos-uso" className="hover:text-ink transition-colors">
                    Termos de uso
                  </Link>
                </div>
              </div>
            </footer>
          )}
        </main>
      </div>
    </div>
  );
}
