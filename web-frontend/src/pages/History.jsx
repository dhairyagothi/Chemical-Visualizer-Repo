import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { dataAPI } from '../services/api';
import { Card, CardHeader, CardBody } from '../components/ui/Card';
import Button from '../components/ui/Button';
import { FileText, Calendar, Trash2, Eye, Download } from 'lucide-react';
import toast from 'react-hot-toast';

const History = () => {
  const navigate = useNavigate();
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [deletingId, setDeletingId] = useState(null);

  useEffect(() => {
    loadHistory();
  }, []);

  const loadHistory = async () => {
    try {
      setLoading(true);
      const response = await dataAPI.getHistory();
      setHistory(response.data);
    } catch (error) {
      toast.error('Failed to load history');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Are you sure you want to delete this dataset?')) {
      return;
    }

    try {
      setDeletingId(id);
      await dataAPI.deleteDataset(id);
      toast.success('Dataset deleted successfully');
      setHistory((prev) => prev.filter((item) => item.id !== id));
    } catch (error) {
      toast.error('Failed to delete dataset');
    } finally {
      setDeletingId(null);
    }
  };

  const handleDownloadReport = async (id) => {
    try {
      const response = await dataAPI.downloadReport(id);
      
      const blob = new Blob([response.data], { type: 'application/pdf' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `equipment_report_${id}.pdf`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
      
      toast.success('Report downloaded!');
    } catch (error) {
      toast.error('Failed to download report');
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-800">Upload History</h1>
        <p className="text-gray-500">View and manage your last 5 uploaded datasets</p>
      </div>

      {/* History List */}
      {history.length === 0 ? (
        <Card>
          <CardBody className="text-center py-16">
            <FileText className="w-16 h-16 text-gray-300 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-800 mb-2">
              No Upload History
            </h3>
            <p className="text-gray-500 mb-6">
              You haven't uploaded any CSV files yet.
            </p>
            <Button onClick={() => navigate('/')}>
              Go to Dashboard
            </Button>
          </CardBody>
        </Card>
      ) : (
        <div className="space-y-4">
          {history.map((item) => (
            <Card key={item.id} className="card-hover">
              <CardBody className="p-6">
                <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                  {/* File Info */}
                  <div className="flex items-start gap-4">
                    <div className="p-3 bg-blue-100 rounded-xl">
                      <FileText className="w-6 h-6 text-blue-600" />
                    </div>
                    <div>
                      <h3 className="font-semibold text-gray-800">
                        {item.file_name}
                      </h3>
                      <div className="flex items-center gap-2 text-sm text-gray-500 mt-1">
                        <Calendar className="w-4 h-4" />
                        <span>{formatDate(item.uploaded_at)}</span>
                      </div>
                      {/* Summary Stats */}
                      {item.summary && (
                        <div className="flex flex-wrap gap-4 mt-3">
                          <span className="text-sm text-gray-600">
                            <span className="font-medium">{item.summary.total_equipment}</span> equipment
                          </span>
                          {item.summary.avg_flowrate && (
                            <span className="text-sm text-gray-600">
                              Avg Flow: <span className="font-medium">{item.summary.avg_flowrate}</span>
                            </span>
                          )}
                          {item.summary.avg_pressure && (
                            <span className="text-sm text-gray-600">
                              Avg Pressure: <span className="font-medium">{item.summary.avg_pressure}</span>
                            </span>
                          )}
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="flex items-center gap-2 ml-auto">
                    <Button
                      variant="secondary"
                      size="sm"
                      onClick={() => handleDownloadReport(item.id)}
                    >
                      <Download className="w-4 h-4 mr-1" />
                      Report
                    </Button>
                    <Button
                      variant="danger"
                      size="sm"
                      onClick={() => handleDelete(item.id)}
                      loading={deletingId === item.id}
                    >
                      <Trash2 className="w-4 h-4 mr-1" />
                      Delete
                    </Button>
                  </div>
                </div>
              </CardBody>
            </Card>
          ))}
        </div>
      )}

      {/* Info Card */}
      <Card className="bg-blue-50 border-blue-200">
        <CardBody className="p-4">
          <p className="text-sm text-blue-800">
            <span className="font-medium">Note:</span> The system automatically keeps only your last 5 uploaded datasets. Older datasets are removed when new ones are uploaded.
          </p>
        </CardBody>
      </Card>
    </div>
  );
};

export default History;
