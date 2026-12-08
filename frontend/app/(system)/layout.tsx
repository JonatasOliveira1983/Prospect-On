"use client";

import Sidebar from "../components/Sidebar";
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
  BookOpen,
  Sun,
  Moon,
  Building2,
} from "lucide-react";
import ProspectLogo from "../../components/ProspectLogo";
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
  const [currentUser, setCurrentUser] = useState<any>(null);
  const [viewMode, setViewMode] = useState<"desktop" | "app">("desktop");
  const [drawerOpen, setDrawerOpen] = useState(false);

  useEffect(() => {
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

  const toggleViewMode = (mode: "desktop" | "app") => {
    setViewMode(mode);
    localStorage.setItem("viewMode", mode);
    window.dispatchEvent(new Event("viewmodechange"));
    setDrawerOpen(false);
  };

  useEffect(() => {
    const userJson = localStorage.getItem("currentUser");
    if (!userJson) {
      router.push("/login");
      return;
    }

    try {
      const user = JSON.parse(userJson);
      setCurrentUser(user);

      const isAdminEmail =
        String(user?.email || "").trim().toLowerCase() === "jonatasprojetos2013@gmail.com";
      if ((pathname === "/admin" || pathname === "/configuracoes") && !isAdminEmail) {
        router.push("/captacao-oportunidades");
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
      <div className="bg-canvas min-h-screen flex items-center justify-center text-ink">
        <div className="flex flex-col items-center gap-4">
          <ProspectLogo height={30} />
          <p className="text-xs font-medium agent-text-shimmer">
            Carregando ambiente de trabalho
          </p>
        </div>
      </div>
    );
  }

  const isAdmin =
    String(currentUser?.email || "").trim().toLowerCase() === "jonatasprojetos2013@gmail.com";

  const handleLogout = () => {
    localStorage.removeItem("currentUser");
    router.push("/");
  };

  const drawerLinkClass =
    "flex items-center gap-2.5 h-9 px-3 rounded-lg text-[13px] text-ink-secondary hover:text-ink hover:bg-surface font-normal transition-colors";

  return (
    <div className="bg-canvas text-ink min-h-screen">
      <div className={`flex flex-col ${viewMode === "desktop" ? "lg:flex-row" : ""}`}>
        {viewMode === "desktop" && <Sidebar />}
        <main
          className={`flex-1 min-w-0 overflow-x-clip flex flex-col min-h-screen transition-colors duration-150 ${
            viewMode === "desktop"
              ? "lg:ml-64"
              : "w-full max-w-[480px] mx-auto border-x border-hairline bg-canvas"
          }`}
        >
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

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={toggleTheme}
                className="w-9 h-9 rounded-lg bg-surface border border-hairline text-ink-secondary hover:text-ink inline-flex items-center justify-center cursor-pointer"
                title={theme === "dark" ? "Ativar modo claro" : "Ativar modo escuro"}
                aria-label={theme === "dark" ? "Ativar modo claro" : "Ativar modo escuro"}
              >
                {mounted && theme === "dark" ? (
                  <Sun size={16} strokeWidth={1.5} />
                ) : (
                  <Moon size={16} strokeWidth={1.5} />
                )}
              </button>
              <button
                type="button"
                onClick={() => toggleViewMode(viewMode === "app" ? "desktop" : "app")}
                className="h-9 px-3 rounded-lg bg-surface border border-hairline text-ink-secondary hover:text-ink text-xs font-medium inline-flex items-center gap-1.5 cursor-pointer"
                title="Alternar modo Desktop / App"
              >
                {viewMode === "app" ? (
                  <Monitor size={16} strokeWidth={1.5} />
                ) : (
                  <Smartphone size={16} strokeWidth={1.5} />
                )}
                <span>{viewMode === "app" ? "Desktop" : "App"}</span>
              </button>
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
                      <span>Captação PNCP</span>
                    </Link>
                    <Link
                      onClick={() => setDrawerOpen(false)}
                      href="/captacao-oportunidades?tab=saved"
                      className={drawerLinkClass}
                    >
                      <FileSpreadsheet size={16} strokeWidth={1.5} className="text-ink-muted" />
                      <span>Planilha e Kanban</span>
                    </Link>
                    <Link
                      onClick={() => setDrawerOpen(false)}
                      href="/captacao-oportunidades?tab=digest"
                      className={drawerLinkClass}
                    >
                      <Bell size={16} strokeWidth={1.5} className="text-ink-muted" />
                      <span>Boletim diário</span>
                    </Link>
                    <Link
                      onClick={() => setDrawerOpen(false)}
                      href="/captacao-oportunidades?tab=market"
                      className={drawerLinkClass}
                    >
                      <TrendingUp size={16} strokeWidth={1.5} className="text-ink-muted" />
                      <span>Mercado e Catmat</span>
                    </Link>
                    <Link
                      onClick={() => setDrawerOpen(false)}
                      href="/captacao-oportunidades?tab=dispute"
                      className={drawerLinkClass}
                    >
                      <Radio size={16} strokeWidth={1.5} className="text-ink-muted" />
                      <span>Sala de disputa</span>
                    </Link>
                    <Link
                      onClick={() => setDrawerOpen(false)}
                      href="/manual"
                      className={drawerLinkClass}
                    >
                      <BookOpen size={16} strokeWidth={1.5} className="text-ink-muted" />
                      <span>Manual e agentes</span>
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
                  </nav>
                </div>

                <div className="space-y-2 border-t border-hairline pt-4">
                  <button
                    type="button"
                    onClick={toggleTheme}
                    className="w-full h-9 px-3 rounded-lg bg-surface border border-hairline text-ink text-xs font-medium flex items-center justify-center gap-2 cursor-pointer"
                  >
                    {mounted && theme === "dark" ? (
                      <Sun size={16} strokeWidth={1.5} />
                    ) : (
                      <Moon size={16} strokeWidth={1.5} />
                    )}
                    <span>{mounted && theme === "dark" ? "Ativar modo claro" : "Ativar modo escuro"}</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => toggleViewMode("desktop")}
                    className="w-full h-9 px-3 rounded-lg bg-surface border border-hairline text-ink text-xs font-medium flex items-center justify-center gap-2 cursor-pointer"
                  >
                    <Monitor size={16} strokeWidth={1.5} />
                    <span>Modo desktop</span>
                  </button>
                  <button
                    type="button"
                    onClick={handleLogout}
                    className="w-full h-9 px-3 rounded-lg bg-[var(--status-danger-bg)] text-[var(--status-danger)] text-xs font-medium flex items-center justify-center gap-2 cursor-pointer"
                  >
                    <LogOut size={16} strokeWidth={1.5} />
                    <span>Sair da conta</span>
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
