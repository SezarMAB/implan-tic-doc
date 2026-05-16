/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        // Research-only banner palette — high contrast.
        warn: {
          50: "#fffaf0",
          600: "#c2410c",
          700: "#9a3412",
        },
      },
    },
  },
  plugins: [],
};
