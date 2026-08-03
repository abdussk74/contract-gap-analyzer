/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        // Monokai palette — used in SystemConsole
        monokai: {
          bg:      '#272822',
          surface: '#3e3d32',
          text:    '#f8f8f2',
          green:   '#a6e22e',
          yellow:  '#e6db74',
          red:     '#f92672',
          blue:    '#66d9ef',
          purple:  '#ae81ff',
          orange:  '#fd971f',
        },
        // Risk severity palette
        severity: {
          critical: '#ef4444',
          high:     '#f97316',
          medium:   '#eab308',
          low:      '#22c55e',
        },
      },
      fontFamily: {
        mono: ['"JetBrains Mono"', '"Fira Code"', 'ui-monospace', 'monospace'],
      },
      animation: {
        'pulse-fast': 'pulse 0.8s cubic-bezier(0.4, 0, 0.6, 1) infinite',
      },
    },
  },
  plugins: [],
}
