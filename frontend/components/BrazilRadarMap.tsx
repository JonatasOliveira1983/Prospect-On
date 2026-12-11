"use client";

import React, { useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { BRAZIL_IBGE_STATES, BrazilStateMeta } from "./brazilIbgePaths";

const BRAZIL_STATES: BrazilStateMeta[] = BRAZIL_IBGE_STATES;

export type BrazilRegionFilter = "ALL" | "SE" | "S" | "NE" | "NO_CO";

const REGION_UFS: Record<Exclude<BrazilRegionFilter, "ALL">, string[]> = {
  SE: ["SP", "RJ", "MG", "ES"],
  S: ["PR", "SC", "RS"],
  NE: ["BA", "PE", "CE", "MA", "PB", "RN", "AL", "SE", "PI"],
  NO_CO: ["AM", "PA", "AC", "RO", "RR", "AP", "TO", "MT", "MS", "GO", "DF"],
};

interface BrazilRadarMapProps {
  countsByUf: Record<string, number>;
  activeHighlightUf?: string | null;
  regionFilter?: BrazilRegionFilter;
  onHoverUf?: (uf: string | null) => void;
}

export default function BrazilRadarMap({
  countsByUf,
  activeHighlightUf,
  regionFilter = "ALL",
  onHoverUf,
}: BrazilRadarMapProps) {
  const router = useRouter();
  const [hovered, setHovered] = useState<BrazilStateMeta | null>(null);

  const maxCount = useMemo(() => {
    const vals = Object.values(countsByUf);
    return Math.max(1, ...vals);
  }, [countsByUf]);

  const isInRegion = (uf: string) => {
    if (regionFilter === "ALL") return true;
    return REGION_UFS[regionFilter].includes(uf);
  };

  // Beacons animados: prioriza estados com oportunidades reais dentro da região filtrada
  const beaconStates = useMemo(() => {
    const eligible = BRAZIL_STATES.filter((s) =>
      regionFilter === "ALL" ? true : REGION_UFS[regionFilter].includes(s.uf)
    );
    const withData = eligible
      .filter((s) => (countsByUf[s.uf] || 0) > 0)
      .sort((a, b) => (countsByUf[b.uf] || 0) - (countsByUf[a.uf] || 0))
      .slice(0, 5);
    if (withData.length > 0) return withData;
    return eligible.filter((s) => ["SP", "MG", "DF", "CE", "PR", "RS", "BA", "AM"].includes(s.uf)).slice(0, 4);
  }, [countsByUf, regionFilter]);

  const getStateFill = (uf: string, isHovered: boolean) => {
    if (isHovered) return "#E04400";
    const count = countsByUf[uf] || 0;
    if (count <= 0) return "var(--map-idle, #CBD5E1)";
    const ratio = count / maxCount;
    if (ratio >= 0.7) return "#E04400";
    if (ratio >= 0.35) return "#1D4ED8";
    return "#0B2963";
  };

  const handleSelectUf = (uf: string) => {
    router.push(`/captacao-oportunidades?tab=search&uf=${uf}`);
  };

  const currentHoveredUf = hovered?.uf || activeHighlightUf || null;
  const activeMeta = currentHoveredUf
    ? BRAZIL_STATES.find((s) => s.uf === currentHoveredUf) || null
    : null;

  return (
    <div className="relative w-full h-full flex items-center justify-center select-none [--map-idle:#D6E0EC] dark:[--map-idle:#1E293B]">
      <style>{`
        @keyframes poRadarSweep {
          0% { transform: translateX(-120%) skewX(-18deg); opacity: 0; }
          15% { opacity: 0.32; }
          50% { opacity: 0.18; }
          85% { opacity: 0; }
          100% { transform: translateX(220%) skewX(-18deg); opacity: 0; }
        }
        @keyframes poBeaconRing {
          0% { r: 4px; opacity: 0.85; stroke-width: 2px; }
          100% { r: 22px; opacity: 0; stroke-width: 0.5px; }
        }
        @keyframes poBeaconCore {
          0%, 100% { opacity: 1; transform: scale(1); }
          50% { opacity: 0.72; transform: scale(1.18); }
        }
        .po-radar-sweep {
          animation: poRadarSweep 6.8s ease-in-out infinite;
          pointer-events: none;
        }
        .po-beacon-ring {
          animation: poBeaconRing 2.8s cubic-bezier(0.22, 1, 0.36, 1) infinite;
          pointer-events: none;
        }
        .po-beacon-core {
          transform-box: fill-box;
          transform-origin: center;
          animation: poBeaconCore 2.8s ease-in-out infinite;
          pointer-events: none;
        }
      `}</style>

      {/* Tooltip flutuante discreto */}
      {activeMeta && (
        <div className="absolute top-1.5 right-1.5 z-20 px-3 py-1.5 rounded-xl bg-surface/95 backdrop-blur-md border border-hairline-strong shadow-md text-xs pointer-events-none">
          <div className="flex items-center gap-2">
            <span className="inline-block w-2 h-2 rounded-full bg-brand" />
            <span className="font-semibold text-ink">
              {activeMeta.name} ({activeMeta.uf})
            </span>
          </div>
          <p className="text-[11px] text-ink-muted mt-0.5 tabular-nums">
            {countsByUf[activeMeta.uf] || 0} oportunidade(s) · clique para captar
          </p>
        </div>
      )}

      <svg
        viewBox="0 0 600 600"
        width={370}
        height={370}
        style={{ width: "370px", height: "370px", maxWidth: "100%" }}
        className="drop-shadow-sm block shrink-0"
        role="img"
        aria-label="Mapa oficial do Brasil por estado (IBGE)"
      >
        <defs>
          <clipPath id="po-brazil-clip">
            {BRAZIL_STATES.map((st) => (
              <path key={`clip-${st.uf}`} d={st.d} />
            ))}
          </clipPath>
          <linearGradient id="po-radar-grad" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#FF5A1F" stopOpacity="0" />
            <stop offset="50%" stopColor="#FF8A4C" stopOpacity="0.55" />
            <stop offset="100%" stopColor="#FF5A1F" stopOpacity="0" />
          </linearGradient>
        </defs>

        {/* Polígonos dos 27 estados */}
        <g>
          {BRAZIL_STATES.map((st) => {
            const isActive = currentHoveredUf === st.uf;
            const inReg = isInRegion(st.uf);
            return (
              <path
                key={st.uf}
                d={st.d}
                fill={getStateFill(st.uf, isActive)}
                fillOpacity={inReg ? 1 : 0.28}
                stroke="var(--bg-elevated, #ffffff)"
                strokeWidth={isActive ? 2.2 : 1.3}
                strokeLinejoin="round"
                onMouseEnter={() => {
                  setHovered(st);
                  onHoverUf?.(st.uf);
                }}
                onMouseLeave={() => {
                  setHovered(null);
                  onHoverUf?.(null);
                }}
                onClick={() => handleSelectUf(st.uf)}
                className="cursor-pointer transition-all duration-200"
                style={{
                  filter: isActive ? "drop-shadow(0 0 8px rgba(224,68,0,0.45))" : undefined,
                }}
              />
            );
          })}
        </g>

        {/* Varredura luminosa diagonal discreta dentro da silhueta do Brasil */}
        <g clipPath="url(#po-brazil-clip)">
          <rect
            x="0"
            y="0"
            width="180"
            height="600"
            fill="url(#po-radar-grad)"
            className="po-radar-sweep"
          />
        </g>

        {/* Siglas dos estados principais */}
        <g className="pointer-events-none">
          {BRAZIL_STATES.filter((st) => !["DF", "SE", "AL", "RN", "PB", "ES", "RJ"].includes(st.uf)).map(
            (st) => {
              const hasData = (countsByUf[st.uf] || 0) > 0 || currentHoveredUf === st.uf;
              return (
                <text
                  key={`lbl-${st.uf}`}
                  x={st.cx}
                  y={st.cy + 3}
                  textAnchor="middle"
                  fontSize="10"
                  fontWeight="700"
                  fill={hasData ? "#FFFFFF" : "var(--text-secondary, #475569)"}
                  opacity={hasData ? 0.95 : 0.72}
                >
                  {st.uf}
                </text>
              );
            }
          )}
        </g>

        {/* Beacons pulsantes discretos nos estados em destaque */}
        <g>
          {beaconStates.map((st, idx) => (
            <g key={`beacon-${st.uf}`}>
              <circle
                cx={st.cx}
                cy={st.cy}
                r="4"
                fill="none"
                stroke="#FF5A1F"
                className="po-beacon-ring"
                style={{ animationDelay: `${idx * 0.55}s` }}
              />
              <circle
                cx={st.cx}
                cy={st.cy}
                r="3.8"
                fill="#FFFFFF"
                stroke="#E04400"
                strokeWidth="2"
                className="po-beacon-core"
                style={{ animationDelay: `${idx * 0.55}s` }}
              />
            </g>
          ))}
        </g>
      </svg>
    </div>
  );
}
