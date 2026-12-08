"use client";

import React from "react";

export function SpiralLoader({ size = 16 }: { size?: number }) {
  const dots = [
    { cx: 8, cy: 2.2, delay: "0s" },
    { cx: 12.1, cy: 3.9, delay: "0.15s" },
    { cx: 13.8, cy: 8, delay: "0.3s" },
    { cx: 12.1, cy: 12.1, delay: "0.45s" },
    { cx: 8, cy: 13.8, delay: "0.6s" },
    { cx: 3.9, cy: 12.1, delay: "0.75s" },
    { cx: 2.2, cy: 8, delay: "0.9s" },
    { cx: 3.9, cy: 3.9, delay: "1.05s" },
  ];

  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 16 16"
      className="shrink-0 text-brand"
      aria-hidden="true"
    >
      {dots.map((d, idx) => (
        <circle
          key={idx}
          cx={d.cx}
          cy={d.cy}
          r="1.35"
          fill="currentColor"
          className="agent-spiral-dot"
          style={{ animationDelay: d.delay }}
        />
      ))}
    </svg>
  );
}

export function TextShimmer({
  children,
  className = "",
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <span className={`agent-text-shimmer text-xs font-medium ${className}`}>
      {children}
    </span>
  );
}
