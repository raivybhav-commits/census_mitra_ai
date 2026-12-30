/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        navy: {
          DEFAULT: "#142B4A",
          light: "#1E3C66",
          dark: "#0E1F36",
        },
        brand: {
          blue: "#2878E5",
          teal: "#18B6A4",
          violet: "#8067E8",
          yellow: "#FFC857",
          pale: "#F2F7FD",
          soft: "#EBF3FC",
        },
      },
      fontFamily: {
        sans: [
          "'Plus Jakarta Sans'",
          "'Noto Sans Malayalam'",
          "'Noto Sans Kannada'",
          "system-ui",
          "-apple-system",
          "sans-serif",
        ],
        dyslexic: [
          "'Atkinson Hyperlegible'",
          "'Comic Sans MS'",
          "'Verdana'",
          "sans-serif",
        ],
      },
      boxShadow: {
        card: "0 10px 30px -12px rgba(20, 43, 74, 0.10)",
        "card-hover": "0 18px 42px -16px rgba(40, 120, 229, 0.20)",
        soft: "0 4px 16px -4px rgba(20, 43, 74, 0.08)",
      },
      borderRadius: {
        "2xl": "1.25rem",
        "3xl": "1.5rem",
      },
      animation: {
        "pulse-slow": "pulse 3.5s cubic-bezier(0.4, 0, 0.6, 1) infinite",
        float: "float 6s ease-in-out infinite",
      },
      keyframes: {
        float: {
          "0%, 100%": { transform: "translateY(0px)" },
          "50%": { transform: "translateY(-8px)" },
        },
      },
    },
  },
  plugins: [],
};
