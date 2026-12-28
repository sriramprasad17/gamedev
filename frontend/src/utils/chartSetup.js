import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  ArcElement,
  RadialLinearScale,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  ArcElement,
  RadialLinearScale,
  Tooltip,
  Legend,
  Filler
);

// Distinct monochrome grayscale shades for clean black & white charts
export const MONO_SERIES = ['#ffffff', '#d4d4d8', '#a1a1aa', '#71717a'];

export const BASE_CHART_OPTIONS = {
  responsive: true,
  maintainAspectRatio: false,
  animation: {
    duration: 750,
    easing: 'easeOutQuart',
  },
  plugins: {
    legend: {
      position: 'bottom',
      labels: {
        color: '#d4d4d8',
        usePointStyle: true,
        pointStyle: 'rectRounded',
        padding: 16,
        font: {
          family: 'Inter, sans-serif',
          size: 12,
        },
      },
    },
    tooltip: {
      backgroundColor: '#0a0a0a',
      borderColor: 'rgba(255, 255, 255, 0.28)',
      borderWidth: 1,
      titleColor: '#ffffff',
      bodyColor: '#d4d4d8',
      padding: 10,
      cornerRadius: 8,
    },
  },
  scales: {
    x: {
      ticks: { color: '#a1a1aa', font: { family: 'Inter, sans-serif', size: 12 } },
      grid: { color: 'rgba(255, 255, 255, 0.06)' },
    },
    y: {
      beginAtZero: true,
      ticks: { color: '#a1a1aa', font: { family: 'Inter, sans-serif', size: 12 } },
      grid: { color: 'rgba(255, 255, 255, 0.06)' },
    },
  },
};
