import type { Config } from 'tailwindcss';

const config: Config = {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        ark: {
          bg: '#0a0e17',
          card: '#1a1f2e',
          border: '#2a3040',
          primary: '#00d4aa',
          warning: '#ffa726',
          danger: '#ef5350',
          info: '#42a5f5',
          text: '#e0e0e0',
          muted: '#8a8f9e',
        },
      },
      fontFamily: {
        mono: ['"JetBrains Mono"', 'Consolas', 'Monaco', 'monospace'],
      },
    },
  },
  plugins: [],
};

export default config;
