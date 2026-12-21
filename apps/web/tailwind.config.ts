import type { Config } from 'tailwindcss';

const config: Config = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        forest: {
          DEFAULT: '#183D32',
          hover: '#122F26',
          light: '#E8EFEA',
          muted: '#255244',
        },
        sage: {
          DEFAULT: '#789681',
          light: '#EDF2EE',
        },
        ivory: {
          DEFAULT: '#F7F5EF',
          muted: '#F1EFE8',
        },
        terracotta: {
          DEFAULT: '#B7794C',
          light: '#F7EFE8',
        },
        ink: {
          DEFAULT: '#16201B',
          secondary: '#4B5750',
        },
        line: '#D4DCD1',
        status: {
          success: '#287A50',
          warning: '#A86A20',
          error: '#B42318',
        },
      },
      fontFamily: {
        serif: ['var(--font-newsreader)', 'Georgia', 'serif'],
        sans: ['var(--font-inter)', 'var(--font-devanagari)', 'system-ui', 'sans-serif'],
      },
      borderRadius: {
        sm: '6px',
        md: '8px',
        lg: '12px',
      },
      maxWidth: {
        editorial: '1440px',
      },
    },
  },
  plugins: [],
};

export default config;
