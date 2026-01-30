import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
  PointElement,
  LineElement,
} from 'chart.js';
import { Bar, Doughnut, Line } from 'react-chartjs-2';
import { Card, CardHeader, CardBody } from '../ui/Card';

// Register Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
  PointElement,
  LineElement
);

// Color palette
const colors = {
  primary: 'rgba(59, 130, 246, 0.8)',
  secondary: 'rgba(16, 185, 129, 0.8)',
  tertiary: 'rgba(249, 115, 22, 0.8)',
  quaternary: 'rgba(139, 92, 246, 0.8)',
  quinary: 'rgba(236, 72, 153, 0.8)',
  senary: 'rgba(14, 165, 233, 0.8)',
};

const colorPalette = [
  colors.primary,
  colors.secondary,
  colors.tertiary,
  colors.quaternary,
  colors.quinary,
  colors.senary,
];

export const TypeDistributionChart = ({ data, title = 'Equipment Type Distribution' }) => {
  if (!data || Object.keys(data).length === 0) {
    return (
      <Card>
        <CardBody className="text-center py-8">
          <p className="text-gray-500">No distribution data available</p>
        </CardBody>
      </Card>
    );
  }

  const chartData = {
    labels: Object.keys(data),
    datasets: [
      {
        data: Object.values(data),
        backgroundColor: colorPalette.slice(0, Object.keys(data).length),
        borderColor: colorPalette.slice(0, Object.keys(data).length).map(c => c.replace('0.8', '1')),
        borderWidth: 2,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'right',
        labels: {
          padding: 20,
          usePointStyle: true,
          font: {
            size: 12,
          },
        },
      },
      tooltip: {
        backgroundColor: 'rgba(17, 24, 39, 0.9)',
        padding: 12,
        titleFont: { size: 14 },
        bodyFont: { size: 13 },
      },
    },
  };

  return (
    <Card>
      <CardHeader>
        <h3 className="font-semibold text-gray-800">{title}</h3>
      </CardHeader>
      <CardBody>
        <div className="h-64">
          <Doughnut data={chartData} options={options} />
        </div>
      </CardBody>
    </Card>
  );
};

export const ParameterBarChart = ({ data, title = 'Average Parameters by Type' }) => {
  if (!data || Object.keys(data).length === 0) {
    return (
      <Card>
        <CardBody className="text-center py-8">
          <p className="text-gray-500">No parameter data available</p>
        </CardBody>
      </Card>
    );
  }

  const labels = Object.keys(data);
  
  const chartData = {
    labels,
    datasets: [
      {
        label: 'Avg Flowrate',
        data: labels.map(type => data[type]?.avg_flowrate || 0),
        backgroundColor: colors.primary,
        borderRadius: 6,
      },
      {
        label: 'Avg Pressure',
        data: labels.map(type => data[type]?.avg_pressure || 0),
        backgroundColor: colors.secondary,
        borderRadius: 6,
      },
      {
        label: 'Avg Temperature',
        data: labels.map(type => data[type]?.avg_temperature || 0),
        backgroundColor: colors.tertiary,
        borderRadius: 6,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top',
        labels: {
          padding: 20,
          usePointStyle: true,
          font: { size: 12 },
        },
      },
      tooltip: {
        backgroundColor: 'rgba(17, 24, 39, 0.9)',
        padding: 12,
      },
    },
    scales: {
      x: {
        grid: { display: false },
        ticks: { font: { size: 11 } },
      },
      y: {
        grid: { color: 'rgba(0, 0, 0, 0.05)' },
        ticks: { font: { size: 11 } },
      },
    },
  };

  return (
    <Card>
      <CardHeader>
        <h3 className="font-semibold text-gray-800">{title}</h3>
      </CardHeader>
      <CardBody>
        <div className="h-64">
          <Bar data={chartData} options={options} />
        </div>
      </CardBody>
    </Card>
  );
};

export const CountByTypeChart = ({ data, title = 'Equipment Count by Type' }) => {
  if (!data || Object.keys(data).length === 0) {
    return (
      <Card>
        <CardBody className="text-center py-8">
          <p className="text-gray-500">No count data available</p>
        </CardBody>
      </Card>
    );
  }

  const chartData = {
    labels: Object.keys(data),
    datasets: [
      {
        label: 'Count',
        data: Object.values(data),
        backgroundColor: colorPalette.slice(0, Object.keys(data).length),
        borderRadius: 8,
        barThickness: 40,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false },
      tooltip: {
        backgroundColor: 'rgba(17, 24, 39, 0.9)',
        padding: 12,
      },
    },
    scales: {
      x: {
        grid: { display: false },
        ticks: { font: { size: 11 } },
      },
      y: {
        grid: { color: 'rgba(0, 0, 0, 0.05)' },
        ticks: { 
          font: { size: 11 },
          stepSize: 1,
        },
        beginAtZero: true,
      },
    },
  };

  return (
    <Card>
      <CardHeader>
        <h3 className="font-semibold text-gray-800">{title}</h3>
      </CardHeader>
      <CardBody>
        <div className="h-64">
          <Bar data={chartData} options={options} />
        </div>
      </CardBody>
    </Card>
  );
};
