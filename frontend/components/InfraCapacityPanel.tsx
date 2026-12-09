"use client";

import React from "react";
import {
  Cloud,
  Server,
  Database,
  Users,
  CheckCircle2,
  AlertTriangle,
  ArrowUpCircle,
  RefreshCw,
} from "lucide-react";

export interface InfraTelemetryData {
  collected_at?: string;
  capacity: {
    active_users: number;
    total_users: number;
    overall_usage_pct: number;
    overall_headroom_pct: number;
    primary_bottleneck: string;
    tiers: Array<{
      target_users: number;
      estimated_usage_pct: number;
      headroom_pct: number;
      status: "folga" | "atencao" | "upgrade";
      note: string;
    }>;
  };
  services: {
    turso: {
      configured: boolean;
      status: string;
      org: string;
      database: string;
      storage_mb: number;
      rows_read: number;
      rows_written: number;
      limits: { storage_mb: number; rows_read_mo: number; rows_written_mo: number };
      usage_pct: number;
      error?: string | null;
    };
    render: {
      configured: boolean;
      status: string;
      service_id: string;
      service_name: string;
      service_url?: string | null;
      plan: string;
      suspended: string;
      last_deploy_status?: string | null;
      last_deploy_commit?: string | null;
      last_deploy_at?: string | null;
      ram_used_mb: number;
      ram_limit_mb: number;
      hours_elapsed_month: number;
      hours_limit_mo: number;
      usage_pct: number;
      error?: string | null;
    };
    cloudflare: {
      configured: boolean;
      status: string;
      account_id: string;
      zone_id: string;
      pages_project: string;
      pages_url?: string | null;
      zone_status?: string | null;
      requests_30d: number;
      bandwidth_mb_30d: number;
      cached_requests_30d: number;
      limits: { functions_requests_day: number; bandwidth: string };
      usage_pct: number;
      error?: string | null;
    };
  };
  apis_health?: Array<{
    id: string;
    name: string;
    category: string;
    configured: boolean;
    status: "online" | "degraded" | "offline" | "unconfigured";
    latency_ms: number;
    detail: string;
  }>;
}

function CircularGauge({
  pct,
  label,
  sublabel,
  size = 156,
  strokeWidth = 12,
  colorClass = "stroke-emerald-500",
}: {
  pct: number;
  label: string;
  sublabel: string;
  size?: number;
  strokeWidth?: number;
  colorClass?: string;
}) {
  const clamped = Math.max(0, Math.min(100, pct));
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (clamped / 100) * circumference;

  return (
    <div className="relative inline-flex items-center justify-center" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          strokeWidth={strokeWidth}
          className="stroke-hairline opacity-60"
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          strokeWidth={strokeWidth}
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          strokeLinecap="round"
          className={`${colorClass} transition-all duration-700`}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center text-center px-2">
        <span className="text-2xl font-bold text-ink tabular-nums">{clamped.toFixed(1)}%</span>
        <span className="text-[11px] font-medium text-ink-secondary">{label}</span>
        <span className="text-[10px] text-ink-muted">{sublabel}</span>
      </div>
    </div>
  );
}

function UsageBar({ pct, colorClass }: { pct: number; colorClass: string }) {
  const clamped = Math.max(0, Math.min(100, pct));
  return (
    <div className="w-full h-1.5 rounded-full bg-surface border border-hairline overflow-hidden">
      <div
        className={`h-full rounded-full transition-all duration-500 ${colorClass}`}
        style={{ width: `${Math.max(clamped, clamped > 0 ? 3 : 0)}%` }}
      />
    </div>
  );
}

function statusBadge(status: string) {
  if (status === "ok" || status === "active" || status === "live" || status === "folga" || status === "online") {
    return (
      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-medium bg-[var(--status-success-bg)] text-[var(--status-success)]">
        <CheckCircle2 size={12} />
        {status === "folga" ? "Com folga" : "Online"}
      </span>
    );
  }
  if (status === "atencao" || status === "degraded") {
    return (
      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-medium bg-amber-500/15 text-amber-500">
        <AlertTriangle size={12} />
        {status === "degraded" ? "Instável" : "Atenção"}
      </span>
    );
  }
  if (status === "offline") {
    return (
      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-medium bg-rose-500/15 text-rose-500">
        <AlertTriangle size={12} />
        Offline
      </span>
    );
  }
  if (status === "upgrade") {
    return (
      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-medium bg-rose-500/15 text-rose-500">
        <ArrowUpCircle size={12} />
        Upgrade recomendado
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-medium bg-surface text-ink-muted border border-hairline">
      {status}
    </span>
  );
}

export default function InfraCapacityPanel({
  telemetry,
  loading,
  onRefresh,
}: {
  telemetry: InfraTelemetryData | null;
  loading?: boolean;
  onRefresh?: () => void;
}) {
  if (loading && !telemetry) {
    return (
      <div className="bg-elevated border border-hairline rounded-xl p-8 text-center text-xs text-ink-muted">
        Consultando métricas em tempo real de Turso, Render e Cloudflare...
      </div>
    );
  }

  if (!telemetry) {
    return (
      <div className="bg-elevated border border-hairline rounded-xl p-6 text-center text-xs text-ink-muted">
        Telemetria de infraestrutura indisponível no momento.
      </div>
    );
  }

  const { capacity, services } = telemetry;
  const mainGaugeColor =
    capacity.overall_usage_pct >= 75
      ? "stroke-rose-500"
      : capacity.overall_usage_pct >= 50
      ? "stroke-amber-500"
      : "stroke-emerald-500";

  const collectedLabel = telemetry.collected_at
    ? new Date(telemetry.collected_at).toLocaleString("pt-BR")
    : null;

  const cfCacheHitPct =
    services.cloudflare.requests_30d > 0
      ? (services.cloudflare.cached_requests_30d / services.cloudflare.requests_30d) * 100
      : 0;

  return (
    <div className="space-y-6">
      {/* Cabeçalho Consolidado + Círculo de Capacidade */}
      <div className="bg-elevated border border-hairline rounded-2xl p-6">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-6">
          <div>
            <h2 className="text-base font-semibold text-ink">
              Controle Geral de Infraestrutura Gratuita (Cloudflare + Render + Turso)
            </h2>
            <p className="text-xs text-ink-muted mt-0.5">
              Monitoramento de consumo real e projeção de folga operacional antes de exigir assinaturas pagas.
              {collectedLabel ? ` · Atualizado em ${collectedLabel}` : ""}
            </p>
          </div>
          {onRefresh && (
            <button
              type="button"
              onClick={onRefresh}
              disabled={loading}
              className="h-8 px-3 rounded-lg bg-surface hover:bg-surface/80 border border-hairline text-xs font-medium text-ink inline-flex items-center gap-1.5 cursor-pointer"
            >
              <RefreshCw size={13} className={loading ? "animate-spin" : ""} />
              <span>Atualizar métricas</span>
            </button>
          )}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
          {/* Círculo Principal */}
          <div className="lg:col-span-4 flex flex-col items-center justify-center p-4 rounded-xl bg-surface border border-hairline">
            <CircularGauge
              pct={capacity.overall_usage_pct}
              label="Uso Global Free-Tier"
              sublabel={`${capacity.overall_headroom_pct.toFixed(1)}% de folga`}
              colorClass={mainGaugeColor}
            />
            <div className="mt-4 w-full grid grid-cols-2 gap-2 text-center">
              <div className="p-2.5 rounded-lg bg-elevated border border-hairline">
                <p className="text-[11px] text-ink-muted flex items-center justify-center gap-1">
                  <Users size={12} /> Usuários Ativos
                </p>
                <p className="text-lg font-bold text-ink tabular-nums mt-0.5">
                  {capacity.active_users}
                </p>
              </div>
              <div className="p-2.5 rounded-lg bg-elevated border border-hairline">
                <p className="text-[11px] text-ink-muted">Primeiro Gargalo</p>
                <p className="text-xs font-semibold text-brand-ink mt-1 truncate" title={capacity.primary_bottleneck}>
                  {capacity.primary_bottleneck}
                </p>
              </div>
            </div>
          </div>

          {/* Círculos / Faixas de 1.000, 2.000 e 10.000 Usuários */}
          <div className="lg:col-span-8 grid grid-cols-1 sm:grid-cols-3 gap-4">
            {capacity.tiers.map((tier) => {
              const tierColor =
                tier.status === "upgrade"
                  ? "stroke-rose-500"
                  : tier.status === "atencao"
                  ? "stroke-amber-500"
                  : "stroke-emerald-500";
              return (
                <div
                  key={tier.target_users}
                  className="p-4 rounded-xl bg-surface border border-hairline flex flex-col items-center text-center"
                >
                  <div className="w-full flex items-center justify-between mb-3">
                    <span className="text-xs font-semibold text-ink">
                      Até {tier.target_users.toLocaleString("pt-BR")} usuários
                    </span>
                    {statusBadge(tier.status)}
                  </div>
                  <CircularGauge
                    pct={tier.estimated_usage_pct}
                    label="Uso estimado"
                    sublabel={`${tier.headroom_pct.toFixed(0)}% livre`}
                    size={112}
                    strokeWidth={9}
                    colorClass={tierColor}
                  />
                  <p className="text-[11px] text-ink-muted mt-3 leading-relaxed">{tier.note}</p>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Cards Individuais dos 3 Serviços */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-stretch">
        {/* TURSO */}
        <div className="bg-elevated border border-hairline rounded-xl p-5 flex flex-col justify-between gap-4">
          <div className="space-y-3">
            <div className="flex items-center justify-between gap-2">
              <div className="flex items-center gap-2 min-w-0">
                <Database size={18} className="text-emerald-500 shrink-0" />
                <div className="min-w-0">
                  <h3 className="text-sm font-semibold text-ink truncate">Turso (LibSQL Cloud)</h3>
                  <p className="text-[11px] text-ink-muted truncate">
                    {services.turso.org}/{services.turso.database}
                  </p>
                </div>
              </div>
              {statusBadge(services.turso.status)}
            </div>
            <div className="space-y-2 text-xs">
              <div className="flex justify-between">
                <span className="text-ink-muted">Armazenamento</span>
                <span className="font-medium text-ink tabular-nums">
                  {services.turso.storage_mb.toFixed(2)} MB / {(services.turso.limits.storage_mb / 1024).toFixed(0)} GB
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-ink-muted">Linhas lidas (mês)</span>
                <span className="font-medium text-ink tabular-nums">
                  {services.turso.rows_read.toLocaleString("pt-BR")} / 500M
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-ink-muted">Linhas escritas (mês)</span>
                <span className="font-medium text-ink tabular-nums">
                  {services.turso.rows_written.toLocaleString("pt-BR")} / 10M
                </span>
              </div>
            </div>
          </div>
          <div className="space-y-1.5 pt-2 border-t border-hairline">
            <div className="flex justify-between text-[11px]">
              <span className="text-ink-muted">Uso da cota gratuita</span>
              <span className="font-semibold text-ink tabular-nums">{services.turso.usage_pct.toFixed(1)}%</span>
            </div>
            <UsageBar pct={services.turso.usage_pct} colorClass="bg-emerald-500" />
            {services.turso.error && (
              <p className="text-[11px] text-[var(--status-danger)] pt-1">{services.turso.error}</p>
            )}
          </div>
        </div>

        {/* RENDER */}
        <div className="bg-elevated border border-hairline rounded-xl p-5 flex flex-col justify-between gap-4">
          <div className="space-y-3">
            <div className="flex items-center justify-between gap-2">
              <div className="flex items-center gap-2 min-w-0">
                <Server size={18} className="text-indigo-400 shrink-0" />
                <div className="min-w-0">
                  <h3 className="text-sm font-semibold text-ink truncate">Render (Backend API)</h3>
                  <p className="text-[11px] text-ink-muted truncate">
                    Plano {services.render.plan} • {services.render.last_deploy_commit || "—"}
                  </p>
                </div>
              </div>
              {statusBadge(services.render.last_deploy_status || services.render.status)}
            </div>
            <div className="space-y-2 text-xs">
              <div className="flex justify-between">
                <span className="text-ink-muted">Memória RAM</span>
                <span className="font-medium text-ink tabular-nums">
                  {services.render.ram_used_mb.toFixed(1)} MB / {services.render.ram_limit_mb.toFixed(0)} MB
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-ink-muted">Horas no mês</span>
                <span className="font-medium text-ink tabular-nums">
                  {services.render.hours_elapsed_month}h / {services.render.hours_limit_mo.toFixed(0)}h
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-ink-muted">Endpoint</span>
                <span className="font-medium text-brand-ink truncate max-w-[170px]" title={services.render.service_url || ""}>
                  {services.render.service_url?.replace("https://", "") || services.render.service_id}
                </span>
              </div>
            </div>
          </div>
          <div className="space-y-1.5 pt-2 border-t border-hairline">
            <div className="flex justify-between text-[11px]">
              <span className="text-ink-muted">Uso de RAM (512 MB)</span>
              <span className="font-semibold text-ink tabular-nums">{services.render.usage_pct.toFixed(1)}%</span>
            </div>
            <UsageBar
              pct={services.render.usage_pct}
              colorClass={services.render.usage_pct >= 75 ? "bg-rose-500" : services.render.usage_pct >= 50 ? "bg-amber-500" : "bg-indigo-400"}
            />
            {services.render.error && (
              <p className="text-[11px] text-[var(--status-danger)] pt-1">{services.render.error}</p>
            )}
          </div>
        </div>

        {/* CLOUDFLARE */}
        <div className="bg-elevated border border-hairline rounded-xl p-5 flex flex-col justify-between gap-4">
          <div className="space-y-3">
            <div className="flex items-center justify-between gap-2">
              <div className="flex items-center gap-2 min-w-0">
                <Cloud size={18} className="text-amber-500 shrink-0" />
                <div className="min-w-0">
                  <h3 className="text-sm font-semibold text-ink truncate">Cloudflare (Workers & DNS)</h3>
                  <p className="text-[11px] text-ink-muted truncate">
                    Zona {services.cloudflare.zone_status || services.cloudflare.status}
                  </p>
                </div>
              </div>
              {statusBadge(services.cloudflare.zone_status || services.cloudflare.status)}
            </div>
            <div className="space-y-2 text-xs">
              <div className="flex justify-between">
                <span className="text-ink-muted">Requests (30d)</span>
                <span className="font-medium text-ink tabular-nums">
                  {services.cloudflare.requests_30d.toLocaleString("pt-BR")}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-ink-muted">Tráfego (30d)</span>
                <span className="font-medium text-ink tabular-nums">
                  {services.cloudflare.bandwidth_mb_30d.toFixed(2)} MB ({services.cloudflare.limits.bandwidth})
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-ink-muted">Cache na borda (30d)</span>
                <span className="font-medium text-ink tabular-nums">
                  {services.cloudflare.cached_requests_30d.toLocaleString("pt-BR")} ({cfCacheHitPct.toFixed(0)}%)
                </span>
              </div>
            </div>
          </div>
          <div className="space-y-1.5 pt-2 border-t border-hairline">
            <div className="flex justify-between text-[11px]">
              <span className="text-ink-muted">Uso diário (100k req/dia)</span>
              <span className="font-semibold text-ink tabular-nums">{services.cloudflare.usage_pct.toFixed(1)}%</span>
            </div>
            <UsageBar pct={services.cloudflare.usage_pct} colorClass="bg-amber-500" />
            {services.cloudflare.error && (
              <p className="text-[11px] text-[var(--status-danger)] pt-1">{services.cloudflare.error}</p>
            )}
          </div>
        </div>
      </div>

      {/* Sinal de Vida das APIs Essenciais do Sistema */}
      {telemetry.apis_health && telemetry.apis_health.length > 0 && (
        <div className="bg-elevated border border-hairline rounded-2xl p-5 sm:p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 className="text-sm font-semibold text-ink">
                Sinal de Vida das APIs Essenciais (DeepSeek, PNCP, Portal de Compras, Asaas &amp; Resend)
              </h3>
              <p className="text-xs text-ink-muted mt-0.5">
                Verificação em tempo real de conectividade, latência e credenciais de produção.
              </p>
            </div>
            <span className="text-[11px] font-mono text-ink-secondary tabular-nums">
              {telemetry.apis_health.filter((a) => a.status === "online").length}/{telemetry.apis_health.length} online
            </span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {telemetry.apis_health.map((item) => (
              <div
                key={item.id}
                className="rounded-xl bg-surface border border-hairline p-4 flex flex-col justify-between gap-2.5 min-w-0"
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <p className="text-xs font-semibold text-ink truncate">{item.name}</p>
                    <p className="text-[10px] text-ink-muted truncate">{item.category}</p>
                  </div>
                  {statusBadge(item.status)}
                </div>
                <div className="flex items-center justify-between gap-2 text-[11px] pt-2 border-t border-hairline">
                  <span className="text-ink-secondary truncate" title={item.detail}>
                    {item.detail}
                  </span>
                  {item.latency_ms > 0 && (
                    <span className="font-mono text-[10px] text-ink-muted shrink-0 tabular-nums">
                      {item.latency_ms} ms
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
