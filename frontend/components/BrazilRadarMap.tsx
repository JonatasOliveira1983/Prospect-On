"use client";

import React, { useMemo, useState } from "react";
import { useRouter } from "next/navigation";

interface BrazilStateMeta {
  uf: string;
  name: string;
  cx: number;
  cy: number;
  d: string;
}

// Mapa vetorial estilizado e preciso dos 27 estados brasileiros (viewBox 0 0 600 580)
const BRAZIL_STATES: BrazilStateMeta[] = [
  { uf: "RR", name: "Roraima", cx: 215, cy: 52, d: "M192,26 L222,18 L244,34 L240,68 L220,84 L196,76 L186,52 Z" },
  { uf: "AP", name: "Amapá", cx: 344, cy: 64, d: "M326,38 L354,32 L368,62 L352,92 L328,82 L322,58 Z" },
  { uf: "AM", name: "Amazonas", cx: 145, cy: 145, d: "M48,118 L112,78 L186,52 L196,76 L220,84 L246,96 L248,176 L188,202 L114,202 L58,184 L38,154 Z" },
  { uf: "PA", name: "Pará", cx: 312, cy: 148, d: "M246,96 L328,82 L352,92 L386,104 L382,174 L352,208 L294,212 L248,176 Z" },
  { uf: "AC", name: "Acre", cx: 74, cy: 204, d: "M34,186 L58,184 L114,202 L104,224 L54,218 L28,202 Z" },
  { uf: "RO", name: "Rondônia", cx: 152, cy: 230, d: "M114,202 L188,202 L196,246 L166,262 L126,248 Z" },
  { uf: "TO", name: "Tocantins", cx: 368, cy: 238, d: "M352,208 L382,174 L394,196 L396,268 L368,284 L348,256 Z" },
  { uf: "MA", name: "Maranhão", cx: 416, cy: 158, d: "M386,104 L434,116 L454,150 L432,198 L394,196 L382,174 Z" },
  { uf: "PI", name: "Piauí", cx: 452, cy: 190, d: "M454,150 L476,152 L480,192 L456,232 L426,226 L432,198 Z" },
  { uf: "CE", name: "Ceará", cx: 500, cy: 162, d: "M476,152 L512,134 L530,158 L516,192 L480,192 Z" },
  { uf: "RN", name: "Rio Grande do Norte", cx: 546, cy: 164, d: "M530,158 L564,154 L568,174 L536,178 Z" },
  { uf: "PB", name: "Paraíba", cx: 548, cy: 184, d: "M516,192 L536,178 L568,174 L570,194 L526,198 Z" },
  { uf: "PE", name: "Pernambuco", cx: 536, cy: 204, d: "M480,192 L526,198 L570,194 L566,214 L494,216 Z" },
  { uf: "AL", name: "Alagoas", cx: 552, cy: 222, d: "M534,214 L566,214 L560,230 L530,226 Z" },
  { uf: "SE", name: "Sergipe", cx: 538, cy: 238, d: "M526,226 L552,230 L544,248 L522,242 Z" },
  { uf: "BA", name: "Bahia", cx: 472, cy: 274, d: "M426,226 L456,232 L494,216 L534,214 L522,242 L532,262 L510,326 L468,334 L424,300 L422,254 Z" },
  { uf: "MT", name: "Mato Grosso", cx: 266, cy: 268, d: "M188,202 L248,176 L294,212 L348,256 L334,322 L254,324 L196,282 L196,246 Z" },
  { uf: "GO", name: "Goiás", cx: 368, cy: 324, d: "M348,256 L368,284 L422,254 L424,300 L402,354 L344,360 L334,322 Z" },
  { uf: "DF", name: "Distrito Federal", cx: 394, cy: 312, d: "M386,306 L402,306 L402,318 L386,318 Z" },
  { uf: "MS", name: "Mato Grosso do Sul", cx: 294, cy: 374, d: "M254,324 L334,322 L344,360 L334,412 L286,426 L256,386 Z" },
  { uf: "MG", name: "Minas Gerais", cx: 438, cy: 362, d: "M402,354 L424,300 L468,334 L496,356 L478,408 L412,414 L388,386 Z" },
  { uf: "ES", name: "Espírito Santo", cx: 500, cy: 382, d: "M496,356 L512,366 L504,406 L484,406 Z" },
  { uf: "RJ", name: "Rio de Janeiro", cx: 472, cy: 422, d: "M446,414 L484,406 L496,422 L462,436 L444,428 Z" },
  { uf: "SP", name: "São Paulo", cx: 382, cy: 424, d: "M334,412 L344,360 L388,386 L412,414 L446,414 L444,428 L410,452 L354,444 Z" },
  { uf: "PR", name: "Paraná", cx: 344, cy: 462, d: "M310,432 L354,444 L388,452 L378,484 L314,478 L302,456 Z" },
  { uf: "SC", name: "Santa Catarina", cx: 356, cy: 498, d: "M314,478 L378,484 L384,510 L356,518 L322,502 Z" },
  { uf: "RS", name: "Rio Grande do Sul", cx: 320, cy: 538, d: "M294,502 L322,502 L356,518 L342,566 L296,554 L274,524 Z" },
];

interface BrazilRadarMapProps {
  countsByUf: Record<string, number>;
  activeHighlightUf?: string | null;
  onHoverUf?: (uf: string | null) => void;
}

export default function BrazilRadarMap({
  countsByUf,
  activeHighlightUf,
  onHoverUf,
}: BrazilRadarMapProps) {
  const router = useRouter();
  const [hovered, setHovered] = useState<BrazilStateMeta | null>(null);

  const maxCount = useMemo(() => {
    const vals = Object.values(countsByUf);
    return Math.max(1, ...vals);
  }, [countsByUf]);

  // Beacons animados: prioriza estados com oportunidades reais; se vazio, destaca polos nacionais discretos
  const beaconStates = useMemo(() => {
    const withData = BRAZIL_STATES.filter((s) => (countsByUf[s.uf] || 0) > 0)
      .sort((a, b) => (countsByUf[b.uf] || 0) - (countsByUf[a.uf] || 0))
      .slice(0, 5);
    if (withData.length > 0) return withData;
    return BRAZIL_STATES.filter((s) => ["SP", "MG", "DF", "CE", "PR"].includes(s.uf));
  }, [countsByUf]);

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
        viewBox="0 0 600 580"
        className="w-full max-w-[360px] h-auto drop-shadow-sm"
        role="img"
        aria-label="Mapa interativo do Brasil por estado"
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
            return (
              <path
                key={st.uf}
                d={st.d}
                fill={getStateFill(st.uf, isActive)}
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
