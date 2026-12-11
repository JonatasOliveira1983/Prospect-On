"use client";

import React from "react";

function renderInline(text: string) {
  const parts = text.split(/(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)/g);
  return parts.map((part, i) => {
    if (part.startsWith("**") && part.endsWith("**")) {
      return (
        <strong key={i} className="font-semibold text-ink">
          {part.slice(2, -2)}
        </strong>
      );
    }
    if (part.startsWith("`") && part.endsWith("`")) {
      return (
        <code
          key={i}
          className="px-1.5 py-0.5 rounded-md bg-surface border border-hairline font-mono text-[13px] text-ink"
        >
          {part.slice(1, -1)}
        </code>
      );
    }
    if (part.startsWith("*") && part.endsWith("*") && part.length > 2) {
      return (
        <span key={i} className="font-medium text-ink">
          {part.slice(1, -1)}
        </span>
      );
    }
    return <React.Fragment key={i}>{part}</React.Fragment>;
  });
}

export function AgentMarkdown({ text }: { text: string }) {
  const lines = String(text || "").split("\n");
  return (
    <div className="space-y-2.5 text-[15px] leading-[1.7] font-normal antialiased tracking-[0.004em] text-ink">
      {lines.map((line, idx) => {
        const trimmed = line.trim();
        if (!trimmed) return <div key={idx} className="h-1" />;

        if (/^---+$/.test(trimmed)) {
          return <hr key={idx} className="border-hairline my-2" />;
        }

        // Títulos Markdown (###, ##, #) renderizados limpos sem mostrar os #
        const headingMatch = trimmed.match(/^#{1,4}\s+(.+)$/);
        if (headingMatch) {
          return (
            <h4
              key={idx}
              className="text-[15px] font-bold text-ink pt-1.5 tracking-tight"
            >
              {renderInline(headingMatch[1])}
            </h4>
          );
        }

        // Lista numerada (1. , 2. )
        const numMatch = trimmed.match(/^(\d+)\.\s+(.+)$/);
        if (numMatch) {
          return (
            <div key={idx} className="flex items-start gap-2.5 pl-0.5">
              <span className="font-semibold text-ink shrink-0 tabular-nums">
                {numMatch[1]}.
              </span>
              <span className="min-w-0 text-ink/95">{renderInline(numMatch[2])}</span>
            </div>
          );
        }

        // Lista com marcadores (- ou •) em alto contraste para leitura confortável (30+/40+/50+)
        const isBullet = trimmed.startsWith("- ") || trimmed.startsWith("• ");
        if (isBullet) {
          const content = trimmed.replace(/^[-•]\s+/, "");
          return (
            <div key={idx} className="flex items-start gap-2.5 pl-1">
              <span className="mt-[10px] w-1.5 h-1.5 rounded-full bg-amber-400/90 shrink-0" />
              <span className="min-w-0 text-ink/95">{renderInline(content)}</span>
            </div>
          );
        }

        return (
          <p key={idx} className="text-ink/95">
            {renderInline(trimmed)}
          </p>
        );
      })}
    </div>
  );
}
