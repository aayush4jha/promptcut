import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: {
          DEFAULT: "#0A0A0C",
          elev: "#111114",
          sunk: "#060608",
          border: "#1C1C21",
        },
        ink: {
          DEFAULT: "#F5F5F7",
          mute: "#9999A3",
          dim: "#5C5C66",
        },
        accent: {
          DEFAULT: "#FF6B35",
          glow: "#FF8C5A",
          soft: "#FFD4C2",
        },
        lime: {
          DEFAULT: "#C5F82A",
          glow: "#D8FF4F",
        },
      },
      fontFamily: {
        sans: ["var(--font-geist-sans)", "ui-sans-serif", "system-ui"],
        mono: ["var(--font-geist-mono)", "ui-monospace"],
        display: ["var(--font-display)", "ui-sans-serif"],
      },
      keyframes: {
        shimmer: {
          "0%": { backgroundPosition: "-200% 0" },
          "100%": { backgroundPosition: "200% 0" },
        },
        fadeInUp: {
          "0%": { opacity: "0", transform: "translateY(12px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        glow: {
          "0%, 100%": { boxShadow: "0 0 32px rgba(255,107,53,0.15)" },
          "50%": { boxShadow: "0 0 48px rgba(255,107,53,0.35)" },
        },
      },
      animation: {
        shimmer: "shimmer 2.4s linear infinite",
        "fade-in-up": "fadeInUp 0.5s ease-out both",
        glow: "glow 3s ease-in-out infinite",
      },
      backgroundImage: {
        "grid": "linear-gradient(to right, #1C1C2140 1px, transparent 1px), linear-gradient(to bottom, #1C1C2140 1px, transparent 1px)",
        "radial-fade": "radial-gradient(ellipse at top, #1C1C21 0%, #0A0A0C 60%)",
      },
    },
  },
  plugins: [],
};

export default config;
