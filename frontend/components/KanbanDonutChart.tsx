"use client";

import React, { useState } from "react";

export interface DonutSegment {
  key: string;
  label: string;
  value: number;
  color: string;
}

interface KanbanDonutChartProps {
  segments: DonutSegment[];
  totalLabel?: string;
}

export default function KanbanDonutChart({
  segments,
  totalLabel = "Licitações",
}: KanbanDonutChartProps) {
  const [hoveredKey, setHoveredKey] = useState<string | null>(null);
  const total = segments.reduce((acc, s) => acc + s.value, 0);

  const size = 188;
  const strokeWidth = 22;
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;

  const activeSegments = segments.filter((s) => s.value > 0);
  let cumulative = 0;

  const hoveredSeg = hoveredKey
    ? segments.find((s) => s.key === hoveredKey) || null
    : null;

  return (
    <div className="flex flex-col items-center justify-between h-full gap-4">
      <div className="relative flex items-center justify-center my-auto">
        <svg
          width={size}
          height={size}
          viewBox={`0 0 ${size} ${size}`}
          className="-rotate-90"
          role="img"
          aria-label="Distribuição das licitações no funil"
        >
          {/* Trilha de fundo */}
          <circle
            cx={size / 2}
            cy={size / 2}
            r={radius}
            fill="none"
            stroke="currentColor"
            className="text-hairline opacity-60"
            strokeWidth={strokeWidth}
          />

          {total === 0 ? (
            <circle
              cx={size / 2}
              cy={size / 2}
              r={radius}
              fill="none"
              stroke="#8B5CF6"
              strokeOpacity="0.25"
              strokeWidth={strokeWidth}
            />
          ) : (
            activeSegments.map((seg) => {
              const frac = seg.value / total;
              const dashLen = Math.max(2, frac * circumference - (activeSegments.length > 1 ? 2 : 0));
              const dashOffset = -cumulative * circumference;
              cumulative += frac;
              const isHover = hoveredKey === seg.key;

              return (
                <circle
                  key={seg.key}
                  cx={size / 2}
                  cy={size / 2}
                  r={radius}
                  fill="none"
                  stroke={seg.color}
                  strokeWidth={isHover ? strokeWidth + 4 : strokeWidth}
                  strokeDasharray={`${dashLen} ${circumference}`}
                  strokeDashoffset={dashOffset}
                  strokeLinecap="butt"
                  onMouseEnter={() => setHoveredKey(seg.key)}
                  onMouseLeave={() => setHoveredKey(null)}
                  className="cursor-pointer transition-all duration-200"
                />
              );
            })
          )}
        </svg>

        <div className="absolute inset-0 flex flex-col items-center justify-center text-center pointer-events-none px-4">
          <span className="text-3xl font-bold text-ink tabular-nums leading-none">
            {hoveredSeg ? hoveredSeg.value : total}
          </span>
          <span className="text-[11px] font-medium text-ink-muted mt-1 leading-tight">
            {hoveredSeg ? hoveredSeg.label : totalLabel}
          </span>
        </div>
      </div>

      {/* Legenda */}
      <div className="w-full flex flex-wrap items-center justify-center gap-x-3.5 gap-y-1.5 text-[11px]">
        {segments.map((seg) => (
          <div
            key={seg.key}
            onMouseEnter={() => setHoveredKey(seg.key)}
            onMouseLeave={() => setHoveredKey(null)}
            className={`inline-flex items-center gap-1.5 cursor-pointer transition-opacity ${
              hoveredKey && hoveredKey !== seg.key ? "opacity-50" : "opacity-100"
            }`}
          >
            <span
              className="w-2.5 h-2.5 rounded-sm shrink-0"
              style={{ backgroundColor: seg.color }}
            />
            <span className="text-ink-secondary font-medium">{seg.label}</span>
            <span className="font-mono text-ink-muted tabular-nums">({seg.value})</span>
          </div>
        ))}
      </div>
    </div>
  );
}
