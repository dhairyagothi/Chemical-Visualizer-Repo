import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { dataAPI } from '../services/api';
import FileUploader from '../components/FileUploader';
import KPICard from '../components/KPICard';
import DataTable from '../components/DataTable';
import { TypeDistributionChart, ParameterBarChart, CountByTypeChart } from '../components/charts';
import { Card, CardHeader, CardBody } from '../components/ui/Card';
import Button from '../components/ui/Button';
import {
  Activity,
  Gauge,
  Thermometer,
  Box,
  Download,
  RefreshCw,
} from 'lucide-react';
import toast from 'react-hot-toast';

const Dashboard = () => {
  const { user } = useAuth();
  const [data, setData] = useState(null);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(false);
  const [downloadingReport, setDownloadingReport] = useState(false);
  const [currentDatasetId, setCurrentDatasetId] = useState(null);

  // Load last uploaded dataset on mount
  useEffect(() => {
    loadLatestDataset();
  }, []);

  const loadLatestDataset = async () => {
    try {
      setLoading(true);
      const response = await dataAPI.getHistory();
      if (response.data && response.data.length > 0) {
        const latestDataset = response.data[0];
        await loadDataset(latestDataset.id);
      }
    } catch (error) {
      console.log('No previous data available');
    } finally {
      setLoading(false);
    }
  };

  const loadDataset = async (id) => {
    try {
      const response = await dataAPI.getDataset(id);
      setData(response.data.data);
      setSummary(response.data.summary);
      setCurrentDatasetId(id);
    } catch (error) {
      toast.error('Failed to load dataset');
    }
  };

  const handleUploadSuccess = (uploadData) => {
    setData(uploadData.data);
    setSummary(uploadData.summary);
    setCurrentDatasetId(uploadData.id);
  };

  const handleDownloadReport = async () => {
    if (!currentDatasetId) {
      toast.error('No dataset selected');
      return;
    }

    try {
      setDownloadingReport(true);
      const response = await dataAPI.downloadReport(currentDatasetId);
      
      // Create download link
      const blob = new Blob([response.data], { type: 'application/pdf' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `equipment_report_${currentDatasetId}.pdf`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
      
      toast.success('Report downloaded successfully!');
    } catch (error) {
      toast.error('Failed to download report');
    } finally {
      setDownloadingReport(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-800">Dashboard</h1>
          <p className="text-gray-500">
            Welcome back, {user?.username}! Analyze your chemical equipment data.
          </p>
        </div>
        <div className="flex gap-3">
          <Button
            variant="secondary"
            onClick={loadLatestDataset}
            disabled={loading}
          >
            <RefreshCw className={`w-4 h-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
            Refresh
          </Button>
          {currentDatasetId && (
            <Button
              onClick={handleDownloadReport}
              loading={downloadingReport}
            >
              <Download className="w-4 h-4 mr-2" />
              Download Report
            </Button>
          )}
        </div>
      </div>

      {/* Upload Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-1">
          <FileUploader onUploadSuccess={handleUploadSuccess} />
        </div>

        {/* Quick Stats */}
        <div className="lg:col-span-2">
          {summary ? (
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <KPICard
                title="Total Equipment"
                value={summary.total_equipment || 0}
                icon={Box}
                color="blue"
              />
              <KPICard
                title="Avg Flowrate"
                value={summary.avg_flowrate || 0}
                unit="units"
                icon={Activity}
                color="green"
              />
              <KPICard
                title="Avg Pressure"
                value={summary.avg_pressure || 0}
                unit="bar"
                icon={Gauge}
                color="orange"
              />
              <KPICard
                title="Avg Temperature"
                value={summary.avg_temperature || 0}
                unit="°C"
                icon={Thermometer}
                color="purple"
              />
            </div>
          ) : (
            <Card className="h-full flex items-center justify-center">
              <CardBody className="text-center py-12">
                <Box className="w-16 h-16 text-gray-300 mx-auto mb-4" />
                <h3 className="text-lg font-medium text-gray-800 mb-2">
                  No Data Available
                </h3>
                <p className="text-gray-500">
                  Upload a CSV file to see your equipment analytics
                </p>
              </CardBody>
            </Card>
          )}
        </div>
      </div>

      {/* Charts Section */}
      {summary && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <TypeDistributionChart
            data={summary.type_distribution}
            title="Equipment Type Distribution"
          />
          <CountByTypeChart
            data={summary.type_distribution}
            title="Equipment Count by Type"
          />
        </div>
      )}

      {/* Parameter Analysis */}
      {summary?.equipment_stats_by_type && (
        <ParameterBarChart
          data={summary.equipment_stats_by_type}
          title="Average Parameters by Equipment Type"
        />
      )}

      {/* Data Table */}
      <DataTable data={data} />
    </div>
  );
};

export default Dashboard;
