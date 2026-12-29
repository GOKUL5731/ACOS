/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'acos-dark': '#0a0a0a',
        'acos-blue': '#4a90e2',
        'acos-purple': '#904ae2',
        'acos-green': '#4ae290',
        'acos-orange': '#e2a04a',
      },
    },
  },
  plugins: [],
}
