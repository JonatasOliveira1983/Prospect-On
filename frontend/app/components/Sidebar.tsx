"use client";

import Link from "next/link";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import {
  User,
  LogOut,
  Compass,
  ShieldCheck,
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
import PwaInstallButton from "../../components/PwaInstallButton";
import AppVersionButton from "../../components/AppVersionButton";
import { useTheme } from "../../components/ThemeProvider";

const ADMIN_EMAIL = "jonatasprojetos2013@gmail.com";

function getInitials(name?: string, email?: string) {
  const clean = (name || "").trim();
  if (clean) {
    const parts = clean.split(/\s+/).filter(Boolean);
    if (parts.length >= 2) {
      return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
    }
    return clean.slice(0, 2).toUpperCase();
  }
  return (email || "US").slice(0, 2).toUpperCase();
}

function SidebarNavContent() {
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const router = useRouter();
  const { theme, toggleTheme, mounted } = useTheme();
  const [currentUser, setCurrentUser] = useState<any>(null);
  const [avatarUrl, setAvatarUrl] = useState<string>("");

  const loadUserFromStorage = () => {
    try {
      const userJson = localStorage.getItem("currentUser");
      if (userJson) {
        const u = JSON.parse(userJson);
        setCurrentUser(u);
        const emailKey = String(u?.email || "").trim().toLowerCase();
        const savedAvatar = emailKey ? localStorage.getItem(`userAvatar:${emailKey}`) : "";
        setAvatarUrl(u?.avatar_url || u?.picture || u?.photo_url || savedAvatar || "");
      }
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    loadUserFromStorage();
    window.addEventListener("userprofilechange", loadUserFromStorage);
    return () => window.removeEventListener("userprofilechange", loadUserFromStorage);
  }, []);

  const handleLogout = () => {
    localStorage.removeItem("currentUser");
    router.push("/");
  };

  const isAdmin =
    String(currentUser?.email || "").trim().toLowerCase() === ADMIN_EMAIL;
  const currentTab = searchParams.get("tab") || "search";

  const workspaceItems = [
    {
      icon: Building2,
      label: "Empresas Participantes",
      href: "/captacao-oportunidades?tab=vault",
      active: pathname === "/captacao-oportunidades" && currentTab === "vault",
    },
    {
      icon: Compass,
      label: "Captação PNCP",
      href: "/captacao-oportunidades?tab=search",
      active: pathname === "/captacao-oportunidades" && currentTab === "search",
    },
    {
      icon: FileSpreadsheet,
      label: "Planilha e Kanban",
      href: "/captacao-oportunidades?tab=saved",
      active: pathname === "/captacao-oportunidades" && currentTab === "saved",
    },
    {
      icon: Bell,
      label: "Boletim diário",
      href: "/captacao-oportunidades?tab=digest",
      active: pathname === "/captacao-oportunidades" && currentTab === "digest",
    },
    {
      icon: TrendingUp,
      label: "Mercado e Catmat",
      href: "/captacao-oportunidades?tab=market",
      active: pathname === "/captacao-oportunidades" && currentTab === "market",
    },
    {
      icon: Radio,
      label: "Sala de disputa",
      href: "/captacao-oportunidades?tab=dispute",
      active: pathname === "/captacao-oportunidades" && currentTab === "dispute",
    },
  ];

  const accountItems = [
    {
      icon: BookOpen,
      label: "Manual e agentes",
      href: "/manual",
      active: pathname === "/manual",
    },
    {
      icon: User,
      label: "Minha conta",
      href: "/minha-conta",
      active: pathname === "/minha-conta",
    },
    ...(isAdmin
      ? [
          {
            icon: ShieldCheck,
            label: "Painel admin",
            href: "/admin",
            active: pathname === "/admin",
          },
        ]
      : []),
  ];

  const switchToAppMode = () => {
    localStorage.setItem("viewMode", "app");
    window.dispatchEvent(new Event("viewmodechange"));
  };

  const navLinkClass = (active: boolean) =>
    `flex items-center gap-2.5 h-9 px-3 rounded-lg text-[13px] transition-colors ${
      active
        ? "bg-elevated text-ink font-medium border border-hairline shadow-sm"
        : "text-ink-secondary hover:text-ink hover:bg-elevated/60 font-normal border border-transparent"
    }`;

  const actionButtonClass =
    "w-full flex items-center justify-between h-9 px-3 rounded-lg text-[13px] text-ink-secondary hover:text-ink hover:bg-elevated/60 font-normal border border-transparent transition-colors cursor-pointer";

  return (
    <aside className="hidden lg:flex w-64 h-screen bg-surface border-r border-hairline flex-col p-4 fixed left-0 top-0 z-50">
      <div className="px-2 pt-1 pb-4 border-b border-hairline">
        <Link href="/captacao-oportunidades?tab=search" className="inline-flex items-center">
          <ProspectLogo height={26} />
        </Link>
        <p className="mt-2 text-xs text-ink-muted">Oráculo PNCP · v7.0</p>
      </div>

      <nav className="flex-1 overflow-y-auto py-4 space-y-6">
        <div>
          <p className="px-3 mb-2 text-xs font-medium text-ink-muted">Operação</p>
          <div className="space-y-1">
            {workspaceItems.map((item) => {
              const Icon = item.icon;
              return (
                <Link key={item.href} href={item.href} className={navLinkClass(item.active)}>
                  <Icon
                    size={16}
                    strokeWidth={1.5}
                    className={item.active ? "text-brand shrink-0" : "text-ink-muted shrink-0"}
                  />
                  <span className="truncate">{item.label}</span>
                </Link>
              );
            })}
          </div>
        </div>

        <div>
          <p className="px-3 mb-2 text-xs font-medium text-ink-muted">Sistema</p>
          <div className="space-y-1">
            {accountItems.map((item) => {
              const Icon = item.icon;
              return (
                <Link key={item.href} href={item.href} className={navLinkClass(item.active)}>
                  <Icon
                    size={16}
                    strokeWidth={1.5}
                    className={item.active ? "text-brand shrink-0" : "text-ink-muted shrink-0"}
                  />
                  <span className="truncate">{item.label}</span>
                </Link>
              );
            })}

            <button
              type="button"
              onClick={toggleTheme}
              className={actionButtonClass}
              aria-label={theme === "dark" ? "Ativar modo claro" : "Ativar modo escuro"}
            >
              <span className="inline-flex items-center gap-2.5 min-w-0">
                {mounted && theme === "dark" ? (
                  <Sun size={16} strokeWidth={1.5} className="text-ink-muted shrink-0" />
                ) : (
                  <Moon size={16} strokeWidth={1.5} className="text-ink-muted shrink-0" />
                )}
                <span className="truncate">
                  {mounted && theme === "dark" ? "Modo claro" : "Modo escuro"}
                </span>
              </span>
              <span className="font-mono text-[11px] text-ink-muted shrink-0">
                {mounted && theme === "dark" ? "Claro" : "Escuro"}
              </span>
            </button>

            <button
              type="button"
              onClick={switchToAppMode}
              className={actionButtonClass}
            >
              <span className="inline-flex items-center gap-2.5 min-w-0">
                <Smartphone size={16} strokeWidth={1.5} className="text-ink-muted shrink-0" />
                <span className="truncate">Modo aplicativo</span>
              </span>
            </button>

            <PwaInstallButton className={actionButtonClass} />
            <AppVersionButton className={actionButtonClass} />
          </div>
        </div>
      </nav>

      {/* Rodapé padrão: avatar circular + e-mail cadastrado + ícone de sair da conta */}
      {currentUser && (
        <div className="pt-3 border-t border-hairline flex items-center justify-between gap-2">
          <Link
            href="/minha-conta"
            className="flex items-center gap-2.5 px-1.5 py-1.5 rounded-lg hover:bg-elevated/70 transition-colors min-w-0 flex-1"
            title="Abrir Minha conta"
          >
            {avatarUrl ? (
              <img
                src={avatarUrl}
                alt={currentUser.name || "Avatar"}
                className="w-8 h-8 rounded-full object-cover border border-hairline shrink-0"
              />
            ) : (
              <div className="w-8 h-8 rounded-full bg-elevated border border-hairline flex items-center justify-center text-xs font-medium text-ink shrink-0">
                {getInitials(currentUser.name, currentUser.email)}
              </div>
            )}
            <span className="text-xs text-ink truncate">
              {currentUser.email || ""}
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
      )}
    </aside>
  );
}

export default function Sidebar() {
  return (
    <Suspense
      fallback={
        <aside className="hidden lg:flex w-64 h-screen bg-surface border-r border-hairline fixed left-0 top-0 z-50" />
      }
    >
      <SidebarNavContent />
    </Suspense>
  );
}
