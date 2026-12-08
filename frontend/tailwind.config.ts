import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        base: {
          bg: "#0B0E14",
          surface: "#11151D",
          raised: "#171C26",
          border: "#232A38",
          muted: "#8A93A6",
          text: "#E7E9EE",
        },
        accent: {
          teal: "#2DD4BF",
          tealDark: "#0F9C8C",
          amber: "#F5A524",
          rose: "#F16A6A",
        },
      },
      fontFamily: {
        sans: ["var(--font-inter)", "system-ui", "sans-serif"],
        mono: ["var(--font-jbmono)", "ui-monospace", "monospace"],
      },
      borderRadius: {
        xl: "0.875rem",
      },
      boxShadow: {
        soft: "0 1px 0 rgba(255,255,255,0.03), 0 8px 24px rgba(0,0,0,0.35)",
      },
    },
  },
  plugins: [],
};

export default config;
