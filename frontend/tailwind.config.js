/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        bg: '#0a0f1a',
        surface: '#111827',
        'surface-2': '#151f31',
        'surface-3': '#1b2740',
        border: 'rgba(148, 163, 184, 0.18)',
        text: '#f5f6fa',
        muted: '#a7b0c0',
        accent: {
          DEFAULT: '#7c5cff',
          soft: 'rgba(124, 92, 255, 0.16)',
          hover: '#8b6dff',
        },
      },
      fontFamily: {
        sans: [
          'Inter',
          'ui-sans-serif',
          'system-ui',
          '-apple-system',
          'BlinkMacSystemFont',
          'Segoe UI',
          'sans-serif',
        ],
      },
      boxShadow: {
        card: '0 22px 60px rgba(0, 0, 0, 0.26)',
        glow: '0 18px 36px rgba(124, 92, 255, 0.28)',
      },
      borderRadius: {
        card: '14px',
      },
    },
  },
  plugins: [],
};
