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
          className="px-1.5 py-0.5 rounded bg-surface border border-hairline font-mono text-[12px] text-ink"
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
    <div className="space-y-1.5 text-[14px] leading-relaxed text-ink">
      {lines.map((line, idx) => {
        const trimmed = line.trim();
        if (!trimmed) return <div key={idx} className="h-1" />;

        const isBullet = trimmed.startsWith("- ") || trimmed.startsWith("• ");
        if (isBullet) {
          const content = trimmed.replace(/^[-•]\s+/, "");
          return (
            <div key={idx} className="flex items-start gap-2 pl-1">
              <span className="mt-2 w-1 h-1 rounded-full bg-ink-muted shrink-0" />
              <span className="min-w-0 text-ink-secondary">{renderInline(content)}</span>
            </div>
          );
        }

        return (
          <p key={idx} className="text-ink">
            {renderInline(trimmed)}
          </p>
        );
      })}
    </div>
  );
}
