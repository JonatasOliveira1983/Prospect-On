import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "-apple-system", "BlinkMacSystemFont", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "SFMono-Regular", "monospace"],
      },
      colors: {
        background: "var(--bg-canvas)",
        foreground: "var(--text-primary)",
        card: "var(--bg-elevated)",
        canvas: "var(--bg-canvas)",
        surface: "var(--bg-surface)",
        elevated: "var(--bg-elevated)",
        ink: {
          DEFAULT: "var(--text-primary)",
          secondary: "var(--text-secondary)",
          muted: "var(--text-muted)",
        },
        hairline: "var(--border-hairline)",
        "hairline-strong": "var(--border-strong)",
        brand: {
          DEFAULT: "var(--accent)",
          hover: "var(--accent-hover)",
          subtle: "var(--accent-subtle)",
          ink: "var(--accent-ink)",
        },
        primary: "var(--accent)",
        accent: "var(--accent)",
        otto: {
          blue: "var(--bg-canvas)",
          yellow: "var(--accent)",
          white: "var(--text-primary)",
          gray: "var(--bg-surface)",
        },
      },
    },
  },
  plugins: [],
};
export default config;
