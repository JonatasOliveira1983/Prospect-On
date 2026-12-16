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
  Settings,
  Lock,
  Building2,
  Sparkles,
  LayoutDashboard,
  Scale,
  X,
} from "lucide-react";
import ProspectLogo from "../../components/ProspectLogo";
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

interface SidebarProps {
  variant?: "desktop" | "drawer";
  onNavigate?: () => void;
  onClose?: () => void;
}

function SidebarNavContent({
  variant = "desktop",
  onNavigate,
  onClose,
}: SidebarProps) {
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const router = useRouter();
  const { theme, toggleTheme, mounted } = useTheme();
  const [currentUser, setCurrentUser] = useState<any>(null);
  const [avatarUrl, setAvatarUrl] = useState<string>("");
  const [updatingApp, setUpdatingApp] = useState(false);

  const handleForceAppUpdate = async () => {
    setUpdatingApp(true);
    try {
      if ("caches" in window) {
        const keys = await caches.keys();
        await Promise.all(keys.map((k) => caches.delete(k)));
      }
      if ("serviceWorker" in navigator) {
        const regs = await navigator.serviceWorker.getRegistrations();
        await Promise.all(
          regs.map(async (reg) => {
            reg.active?.postMessage({ type: "CLEAR_CACHE" });
            reg.waiting?.postMessage({ type: "SKIP_WAITING" });
            await reg.update().catch(() => {});
            await reg.unregister().catch(() => {});
          })
        );
      }
    } catch {
      // ignore
    } finally {
      const url = new URL(window.location.href);
      url.searchParams.set("_v", String(Date.now()));
      window.location.replace(url.toString());
    }
  };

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
    localStorage.removeItem("authToken");
    onNavigate?.();
    router.push("/");
  };

  const currentRole = String(currentUser?.role || "").trim().toLowerCase();
  const isAdmin =
    String(currentUser?.email || "").trim().toLowerCase() === ADMIN_EMAIL ||
    currentRole === "admin" ||
    currentRole === "master" ||
    currentRole === "superadmin";
  const currentTab = searchParams.get("tab") || "search";

  const workspaceItems = [
    {
      icon: LayoutDashboard,
      label: "Painel Executivo",
      href: "/painel",
      active: pathname === "/painel",
      locked: false,
    },
    {
      icon: Building2,
      label: "Empresas Participantes",
      href: "/captacao-oportunidades?tab=vault",
      active: pathname === "/captacao-oportunidades" && currentTab === "vault",
      locked: false,
    },
    {
      icon: ShieldCheck,
      label: "SICAF & Certificado",
      href: "/sicaf",
      active: pathname === "/sicaf",
      locked: false,
    },
    {
      icon: Sparkles,
      label: "Assessoria & Mentoria",
      href: "/assessoria",
      active: pathname === "/assessoria",
      locked: false,
    },
    {
      icon: Compass,
      label: "Captação Nacional",
      href: "/captacao-oportunidades?tab=search",
      active: pathname === "/captacao-oportunidades" && currentTab === "search",
      locked: false,
    },
    {
      icon: FileSpreadsheet,
      label: "Planilha e Kanban",
      href: "/captacao-oportunidades?tab=saved",
      active: pathname === "/captacao-oportunidades" && currentTab === "saved",
      locked: false,
    },
    {
      icon: Scale,
      label: "Dr. Li Jurídico",
      href: "/dr-li",
      active: pathname === "/dr-li",
      locked: false,
    },
    {
      icon: Bell,
      label: "Boletim diário",
      href: "/boletins",
      active: pathname === "/boletins",
      locked: false,
    },
    {
      icon: TrendingUp,
      label: "Mercado e Catmat",
      href: "/mercado",
      active: pathname === "/mercado",
      locked: false,
    },
    {
      icon: Radio,
      label: "Sala de disputa",
      href: "/sala-disputa",
      active: pathname === "/sala-disputa",
      locked: false,
    },
  ];

  const accountItems = [
    {
      icon: Sparkles,
      label: "Planos e Upgrade",
      href: "/planos",
      active: pathname === "/planos",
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
    {
      icon: Settings,
      label: "Config",
      href: "/config",
      active: pathname === "/config" || pathname === "/manual",
    },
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

  const trialDaysLeft = (() => {
    const tier = String(currentUser?.plan_tier || "").toUpperCase();
    if (!["TRIAL_15D", "TRIAL_VOUCHER"].includes(tier) || !currentUser?.trial_expires_at) {
      return null;
    }
    const diff = new Date(currentUser.trial_expires_at).getTime() - Date.now();
    return Math.max(0, Math.ceil(diff / 86400000));
  })();

  const isDrawer = variant === "drawer";

  return (
    <aside
      className={
        isDrawer
          ? "flex w-72 max-w-[85vw] h-full bg-surface border-r border-hairline flex-col p-4"
          : "hidden lg:flex w-64 h-screen bg-surface border-r border-hairline flex-col p-4 fixed left-0 top-0 z-50"
      }
    >
      <div className="px-2 pt-1 pb-4 border-b border-hairline">
        <div className="flex items-center justify-between gap-2">
          <Link href="/painel" onClick={onNavigate} className="inline-flex items-center">
            <ProspectLogo height={26} />
          </Link>
          {isDrawer && onClose && (
            <button
              type="button"
              onClick={onClose}
              className="w-8 h-8 rounded-lg inline-flex items-center justify-center text-ink-muted hover:text-ink hover:bg-elevated/70 cursor-pointer transition-colors"
              aria-label="Fechar menu"
            >
              <X size={18} strokeWidth={1.5} />
            </button>
          )}
        </div>
        <div className="mt-2 flex items-center justify-between gap-2">
          <p className="text-xs text-ink-muted">16+ Fontes Oficiais · v9.0</p>
          <button
            type="button"
            onClick={handleForceAppUpdate}
            disabled={updatingApp}
            title="Buscar e aplicar a última versão do app"
            className="text-[11px] font-medium text-brand-ink hover:underline cursor-pointer disabled:opacity-50"
          >
            {updatingApp ? "Atualizando..." : "Atualizar"}
          </button>
        </div>
        {trialDaysLeft !== null && (
          <Link
            href="/planos"
            onClick={onNavigate}
            className="mt-2.5 flex items-center justify-between px-2.5 py-1.5 rounded-lg bg-brand/10 border border-brand/25 text-[11px] font-medium text-brand-ink hover:bg-brand/15 transition-colors"
          >
            <span>
              {trialDaysLeft > 0
                ? `Teste grátis: ${trialDaysLeft} dia(s)`
                : "Teste grátis expirado"}
            </span>
            <span className="underline">Planos</span>
          </Link>
        )}
      </div>

      <nav className="flex-1 overflow-y-auto py-4 space-y-6">
        <div>
          <p className="px-3 mb-2 text-xs font-medium text-ink-muted">Operação</p>
          <div className="space-y-1">
            {workspaceItems.map((item) => {
              const Icon = item.icon;
              if (item.locked) {
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={onNavigate}
                    title="Recurso de planos pagos — clique para conhecer"
                    className="flex items-center justify-between gap-2 h-9 px-3 rounded-lg text-[13px] text-ink-muted hover:text-ink hover:bg-elevated/60 transition-colors"
                  >
                    <span className="inline-flex items-center gap-2.5 min-w-0">
                      <Icon size={16} strokeWidth={1.5} className="shrink-0 opacity-70" />
                      <span className="truncate">{item.label}</span>
                    </span>
                    <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-elevated border border-hairline text-[9px] font-semibold uppercase tracking-wide text-amber-600 dark:text-amber-300 shrink-0">
                      <Lock size={9} />
                      Plano Pago
                    </span>
                  </Link>
                );
              }
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  onClick={onNavigate}
                  className={navLinkClass(item.active)}
                >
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
                <Link
                  key={item.href}
                  href={item.href}
                  onClick={onNavigate}
                  className={navLinkClass(item.active)}
                >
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
      </nav>

      {/* Rodapé padrão: avatar circular + e-mail cadastrado + ícone de sair da conta */}
      {currentUser && (
        <div className="pt-3 border-t border-hairline flex items-center justify-between gap-2">
          <Link
            href="/minha-conta"
            onClick={onNavigate}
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

export default function Sidebar(props: SidebarProps = {}) {
  const isDrawer = props.variant === "drawer";
  return (
    <Suspense
      fallback={
        <aside
          className={
            isDrawer
              ? "flex w-72 max-w-[85vw] h-full bg-surface border-r border-hairline"
              : "hidden lg:flex w-64 h-screen bg-surface border-r border-hairline fixed left-0 top-0 z-50"
          }
        />
      }
    >
      <SidebarNavContent {...props} />
    </Suspense>
  );
}
