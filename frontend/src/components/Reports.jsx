import React, { useState, useEffect } from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  IconButton,
  Tooltip,
  LinearProgress,
  Alert,
} from '@mui/material';
import {
  Add,
  Download,
  Delete,
  Visibility,
  Refresh,
  Assessment,
  PictureAsPdf,
  Schedule,
} from '@mui/icons-material';
// Date picker imports removed for compatibility
import { reportsAPI, clientsAPI } from '../services/api';

function Reports() {
  const [reports, setReports] = useState([]);
  const [clients, setClients] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [generateDialog, setGenerateDialog] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [config, setConfig] = useState({
    title: '',
    client_id: '',
    report_type: 'security_summary',
    time_range: '7d',
    start_date: null,
    end_date: null,
  });

  const reportTypes = [
    { value: 'security_summary', label: 'Security Summary' },
    { value: 'threat_analysis', label: 'Threat Analysis' },
    { value: 'compliance_report', label: 'Compliance Report' },
    { value: 'incident_report', label: 'Incident Report' },
    { value: 'risk_assessment', label: 'Risk Assessment' },
  ];

  const timeRanges = [
    { value: '24h', label: 'Last 24 Hours' },
    { value: '7d', label: 'Last 7 Days' },
    { value: '30d', label: 'Last 30 Days' },
    { value: '90d', label: 'Last 90 Days' },
    { value: 'custom', label: 'Custom Range' },
  ];

  const fetchData = async () => {
    try {
      setLoading(true);
      const [reportsData, clientsData] = await Promise.all([
        reportsAPI.getAll(),
        clientsAPI.getAll(),
      ]);

      setReports(reportsData);
      setClients(clientsData);
    } catch (err) {
      setError('Failed to load reports data');
      console.error('Reports error:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleConfigChange = (field, value) => {
    setConfig(prev => ({
      ...prev,
      [field]: value,
    }));
  };

  const generateReport = async () => {
    try {
      setGenerating(true);
      await reportsAPI.generate(config);
      
      // Refresh reports list
      const reportsData = await reportsAPI.getAll();
      setReports(reportsData);
      
      setGenerateDialog(false);
      setConfig({
        title: '',
        client_id: '',
        report_type: 'security_summary',
        time_range: '7d',
        start_date: null,
        end_date: null,
      });
    } catch (err) {
      setError('Failed to generate report');
    } finally {
      setGenerating(false);
    }
  };

  const downloadReport = async (reportId, filename) => {
    try {
      const blob = await reportsAPI.download(reportId);
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = filename || `report_${reportId}.pdf`;
      link.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError('Failed to download report');
    }
  };

  const deleteReport = async (reportId) => {
    if (!window.confirm('Are you sure you want to delete this report?')) return;

    try {
      await reportsAPI.delete(reportId);
      const reportsData = await reportsAPI.getAll();
      setReports(reportsData);
    } catch (err) {
      setError('Failed to delete report');
    }
  };

  const getStatusColor = (status) => {
    switch (status?.toLowerCase()) {
      case 'completed': return 'success';
      case 'failed': return 'error';
      case 'generating': return 'warning';
      case 'pending': return 'info';
      default: return 'default';
    }
  };

  const getTypeIcon = (type) => {
    switch (type) {
      case 'security_summary': return <Assessment />;
      case 'threat_analysis': return <Assessment />;
      case 'compliance_report': return <PictureAsPdf />;
      case 'incident_report': return <Assessment />;
      case 'risk_assessment': return <Assessment />;
      default: return <Assessment />;
    }
  };

  if (loading) {
    return (
      <Box sx={{ width: '100%' }}>
        <LinearProgress />
        <Typography sx={{ mt: 2, textAlign: 'center' }}>
          Loading reports...
        </Typography>
      </Box>
    );
  }

  if (error) {
    return (
      <Alert severity="error" sx={{ mb: 2 }}>
        {error}
        <IconButton onClick={fetchData} size="small" sx={{ ml: 1 }}>
          <Refresh />
        </IconButton>
      </Alert>
    );
  }

  return (
    <Box>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
          <Typography variant="h4" component="h1">
            Security Reports
          </Typography>
          <Box sx={{ display: 'flex', gap: 1 }}>
            <Button
              variant="contained"
              startIcon={<Add />}
              onClick={() => setGenerateDialog(true)}
            >
              Generate Report
            </Button>
            <Tooltip title="Refresh Data">
              <IconButton onClick={fetchData}>
                <Refresh />
              </IconButton>
            </Tooltip>
          </Box>
        </Box>

        <Grid container spacing={3}>
          {/* Summary Cards */}
          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <Assessment color="primary" sx={{ mr: 1 }} />
                  <Typography variant="h6">Total Reports</Typography>
                </Box>
                <Typography variant="h3" color="primary">
                  {reports?.length || 0}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  All time
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <Schedule color="success" sx={{ mr: 1 }} />
                  <Typography variant="h6">This Month</Typography>
                </Box>
                <Typography variant="h3" color="success">
                  {reports?.filter(r => {
                    const reportDate = new Date(r.created_at);
                    const now = new Date();
                    return reportDate.getMonth() === now.getMonth() && 
                           reportDate.getFullYear() === now.getFullYear();
                  }).length || 0}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Generated this month
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <PictureAsPdf color="info" sx={{ mr: 1 }} />
                  <Typography variant="h6">Completed</Typography>
                </Box>
                <Typography variant="h3" color="info">
                  {reports?.filter(r => r.status === 'completed').length || 0}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Ready for download
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} sm={6} md={3}>
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <Schedule color="warning" sx={{ mr: 1 }} />
                  <Typography variant="h6">Pending</Typography>
                </Box>
                <Typography variant="h3" color="warning">
                  {reports?.filter(r => r.status === 'generating' || r.status === 'pending').length || 0}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Currently processing
                </Typography>
              </CardContent>
            </Card>
          </Grid>

          {/* Reports Table */}
          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Generated Reports
                </Typography>
                <TableContainer component={Paper} variant="outlined">
                  <Table>
                    <TableHead>
                      <TableRow>
                        <TableCell>Report</TableCell>
                        <TableCell>Type</TableCell>
                        <TableCell>Client</TableCell>
                        <TableCell>Status</TableCell>
                        <TableCell>Created</TableCell>
                        <TableCell>Actions</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {reports?.map((report) => (
                        <TableRow key={report.id}>
                          <TableCell>
                            <Box sx={{ display: 'flex', alignItems: 'center' }}>
                              {getTypeIcon(report.type)}
                              <Typography variant="subtitle2" sx={{ ml: 1 }}>
                                {report.title || `Report ${report.id}`}
                              </Typography>
                            </Box>
                          </TableCell>
                          <TableCell>
                            <Typography variant="body2">
                              {reportTypes.find(t => t.value === report.type)?.label || report.type}
                            </Typography>
                          </TableCell>
                          <TableCell>
                            <Typography variant="body2">
                              {clients?.find(c => c.id === report.client_id)?.name || 'All Clients'}
                            </Typography>
                          </TableCell>
                          <TableCell>
                            <Chip
                              label={report.status || 'Unknown'}
                              color={getStatusColor(report.status)}
                              size="small"
                            />
                          </TableCell>
                          <TableCell>
                            <Typography variant="body2">
                              {new Date(report.created_at).toLocaleDateString()}
                            </Typography>
                          </TableCell>
                          <TableCell>
                            <Box sx={{ display: 'flex', gap: 1 }}>
                              {report.status === 'completed' && (
                                <Tooltip title="Download">
                                  <IconButton
                                    size="small"
                                    onClick={() => downloadReport(report.id, report.filename)}
                                  >
                                    <Download />
                                  </IconButton>
                                </Tooltip>
                              )}
                              <Tooltip title="View Details">
                                <IconButton size="small">
                                  <Visibility />
                                </IconButton>
                              </Tooltip>
                              <Tooltip title="Delete">
                                <IconButton
                                  size="small"
                                  onClick={() => deleteReport(report.id)}
                                  color="error"
                                >
                                  <Delete />
                                </IconButton>
                              </Tooltip>
                            </Box>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              </CardContent>
            </Card>
          </Grid>
        </Grid>

        {/* Generate Report Dialog */}
        <Dialog open={generateDialog} onClose={() => setGenerateDialog(false)} maxWidth="sm" fullWidth>
          <DialogTitle>Generate New Report</DialogTitle>
          <DialogContent>
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 1 }}>
              <TextField
                fullWidth
                label="Report Title"
                value={config.title}
                onChange={(e) => handleConfigChange('title', e.target.value)}
              />

              <FormControl fullWidth>
                <InputLabel>Report Type</InputLabel>
                <Select
                  value={config.report_type}
                  onChange={(e) => handleConfigChange('report_type', e.target.value)}
                  label="Report Type"
                >
                  {reportTypes.map((type) => (
                    <MenuItem key={type.value} value={type.value}>
                      {type.label}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>

              <FormControl fullWidth>
                <InputLabel>Client</InputLabel>
                <Select
                  value={config.client_id}
                  onChange={(e) => handleConfigChange('client_id', e.target.value)}
                  label="Client"
                >
                  <MenuItem value="">All Clients</MenuItem>
                  {clients?.map((client) => (
                    <MenuItem key={client.id} value={client.id}>
                      {client.name}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>

              <FormControl fullWidth>
                <InputLabel>Time Range</InputLabel>
                <Select
                  value={config.time_range}
                  onChange={(e) => handleConfigChange('time_range', e.target.value)}
                  label="Time Range"
                >
                  {timeRanges.map((range) => (
                    <MenuItem key={range.value} value={range.value}>
                      {range.label}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>

              {config.time_range === 'custom' && (
                <Box sx={{ display: 'flex', gap: 2 }}>
                  <TextField
                    fullWidth
                    label="Start Date"
                    type="date"
                    value={config.start_date || ''}
                    onChange={(e) => handleConfigChange('start_date', e.target.value)}
                    InputLabelProps={{ shrink: true }}
                  />
                  <TextField
                    fullWidth
                    label="End Date"
                    type="date"
                    value={config.end_date || ''}
                    onChange={(e) => handleConfigChange('end_date', e.target.value)}
                    InputLabelProps={{ shrink: true }}
                  />
                </Box>
              )}
            </Box>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setGenerateDialog(false)}>Cancel</Button>
            <Button
              onClick={generateReport}
              variant="contained"
              disabled={!config.title || generating}
              startIcon={generating ? <Schedule /> : <Add />}
            >
              {generating ? 'Generating...' : 'Generate Report'}
            </Button>
          </DialogActions>
        </Dialog>
      </Box>
  );
}

export default Reports;