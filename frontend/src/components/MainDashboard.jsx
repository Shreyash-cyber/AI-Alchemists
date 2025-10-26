import React, { useState, useEffect } from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  Chip,
  LinearProgress,
  Alert,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  IconButton,
  Tooltip,
} from '@mui/material';
import {
  Security,
  Warning,
  CheckCircle,
  Error,
  TrendingUp,
  People,
  Computer,
  Refresh,
} from '@mui/icons-material';
import { dashboardAPI, alertsAPI, clientsAPI } from '../services/api';
import AIProgress from './AIProgress';

function MainDashboard() {
  const [overview, setOverview] = useState(null);
  const [recentAlerts, setRecentAlerts] = useState([]);
  const [systemHealth, setSystemHealth] = useState(null);
  const [clients, setClients] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      const [overviewData, alertsData, healthData, clientsData] = await Promise.all([
        dashboardAPI.getOverview(),
        dashboardAPI.getRecentAlerts(5),
        dashboardAPI.getSystemHealth(),
        clientsAPI.getAll(),
      ]);

      setOverview(overviewData);
      setRecentAlerts(alertsData);
      setSystemHealth(healthData);
      setClients(clientsData);
    } catch (err) {
      setError('Failed to load dashboard data');
      console.error('Dashboard error:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const getSeverityColor = (severity) => {
    switch (severity?.toLowerCase()) {
      case 'critical': return 'error';
      case 'high': return 'warning';
      case 'medium': return 'info';
      case 'low': return 'success';
      default: return 'default';
    }
  };

  const getSeverityIcon = (severity) => {
    switch (severity?.toLowerCase()) {
      case 'critical': return <Error color="error" />;
      case 'high': return <Warning color="warning" />;
      case 'medium': return <Security color="info" />;
      case 'low': return <CheckCircle color="success" />;
      default: return <Security />;
    }
  };

  if (loading) {
    return (
      <Box sx={{ width: '100%' }}>
        <LinearProgress />
        <Typography sx={{ mt: 2, textAlign: 'center' }}>
          Loading dashboard...
        </Typography>
      </Box>
    );
  }

  if (error) {
    return (
      <Alert severity="error" sx={{ mb: 2 }}>
        {error}
        <IconButton onClick={fetchDashboardData} size="small" sx={{ ml: 1 }}>
          <Refresh />
        </IconButton>
      </Alert>
    );
  }

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Box>
          <Typography variant="h4" component="h1" sx={{ fontWeight: 700 }}>
            Security Dashboard
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
            Real-time security monitoring and threat intelligence
          </Typography>
        </Box>
        <Tooltip title="Refresh Data">
          <IconButton onClick={fetchDashboardData} sx={{ bgcolor: 'action.hover' }}>
            <Refresh />
          </IconButton>
        </Tooltip>
      </Box>

      <Grid container spacing={3}>
        {/* AI Progress Card */}
        <Grid item xs={12} md={6} lg={4}>
          <AIProgress />
        </Grid>

        {/* Overview Cards */}
        <Grid item xs={12} sm={6} md={3} lg={2}>
          <Card sx={{ 
            background: 'linear-gradient(135deg, rgba(33, 150, 243, 0.1) 0%, rgba(33, 150, 243, 0.05) 100%)',
            border: '1px solid rgba(33, 150, 243, 0.2)',
            transition: 'transform 0.2s',
            '&:hover': { transform: 'translateY(-4px)' }
          }}>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                <Security color="primary" sx={{ mr: 1 }} />
                <Typography variant="h6" sx={{ fontSize: '0.95rem' }}>Total Alerts</Typography>
              </Box>
              <Typography variant="h3" color="primary" sx={{ fontWeight: 700 }}>
                {overview?.total_alerts || 0}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Last 24 hours
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3} lg={2}>
          <Card sx={{ 
            background: 'linear-gradient(135deg, rgba(244, 67, 54, 0.1) 0%, rgba(244, 67, 54, 0.05) 100%)',
            border: '1px solid rgba(244, 67, 54, 0.2)',
            transition: 'transform 0.2s',
            '&:hover': { transform: 'translateY(-4px)' }
          }}>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                <Error color="error" sx={{ mr: 1 }} />
                <Typography variant="h6" sx={{ fontSize: '0.95rem' }}>Critical Alerts</Typography>
              </Box>
              <Typography variant="h3" color="error" sx={{ fontWeight: 700 }}>
                {overview?.critical_alerts || 0}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Requires immediate attention
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3} lg={2}>
          <Card sx={{ 
            background: 'linear-gradient(135deg, rgba(33, 150, 243, 0.1) 0%, rgba(33, 150, 243, 0.05) 100%)',
            border: '1px solid rgba(33, 150, 243, 0.2)',
            transition: 'transform 0.2s',
            '&:hover': { transform: 'translateY(-4px)' }
          }}>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                <People color="info" sx={{ mr: 1 }} />
                <Typography variant="h6" sx={{ fontSize: '0.95rem' }}>Active Clients</Typography>
              </Box>
              <Typography variant="h3" color="info" sx={{ fontWeight: 700 }}>
                {clients?.length || 0}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Monitored organizations
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3} lg={2}>
          <Card sx={{ 
            background: 'linear-gradient(135deg, rgba(76, 175, 80, 0.1) 0%, rgba(76, 175, 80, 0.05) 100%)',
            border: '1px solid rgba(76, 175, 80, 0.2)',
            transition: 'transform 0.2s',
            '&:hover': { transform: 'translateY(-4px)' }
          }}>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                <TrendingUp color="success" sx={{ mr: 1 }} />
                <Typography variant="h6" sx={{ fontSize: '0.95rem' }}>System Health</Typography>
              </Box>
              <Typography variant="h3" color="success" sx={{ fontWeight: 700 }}>
                {systemHealth?.status === 'healthy' ? '100%' : '85%'}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                All systems operational
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* Recent Alerts */}
        <Grid item xs={12} md={8}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
                Recent Security Alerts
              </Typography>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                Latest security events and incidents
              </Typography>
              {recentAlerts?.length > 0 ? (
                <List>
                  {recentAlerts.map((alert, index) => (
                    <ListItem key={alert.id || index} divider>
                      <ListItemIcon>
                        {getSeverityIcon(alert.severity)}
                      </ListItemIcon>
                      <ListItemText
                        primary={
                          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                            <Typography variant="subtitle1">
                              {alert.type || 'Security Alert'}
                            </Typography>
                            <Chip
                              label={alert.severity || 'Medium'}
                              color={getSeverityColor(alert.severity)}
                              size="small"
                            />
                          </Box>
                        }
                        secondary={
                          <Box>
                            <Typography variant="body2" color="text.secondary">
                              User: {alert.user || 'Unknown'} | 
                              Time: {new Date(alert.timestamp).toLocaleString()}
                            </Typography>
                            <Typography variant="body2">
                              {alert.message || 'Security event detected'}
                            </Typography>
                          </Box>
                        }
                      />
                    </ListItem>
                  ))}
                </List>
              ) : (
                <Typography color="text.secondary" sx={{ py: 2 }}>
                  No recent alerts
                </Typography>
              )}
            </CardContent>
          </Card>
        </Grid>

        {/* System Status */}
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                System Status
              </Typography>
              <Box sx={{ mb: 2 }}>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                  <Typography variant="body2">CPU Usage</Typography>
                  <Typography variant="body2">
                    {systemHealth?.cpu_usage || 45}%
                  </Typography>
                </Box>
                <LinearProgress
                  variant="determinate"
                  value={systemHealth?.cpu_usage || 45}
                  color={systemHealth?.cpu_usage > 80 ? 'error' : 'primary'}
                />
              </Box>
              
              <Box sx={{ mb: 2 }}>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                  <Typography variant="body2">Memory Usage</Typography>
                  <Typography variant="body2">
                    {systemHealth?.memory_usage || 62}%
                  </Typography>
                </Box>
                <LinearProgress
                  variant="determinate"
                  value={systemHealth?.memory_usage || 62}
                  color={systemHealth?.memory_usage > 80 ? 'error' : 'primary'}
                />
              </Box>

              <Box sx={{ mb: 2 }}>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                  <Typography variant="body2">Disk Usage</Typography>
                  <Typography variant="body2">
                    {systemHealth?.disk_usage || 38}%
                  </Typography>
                </Box>
                <LinearProgress
                  variant="determinate"
                  value={systemHealth?.disk_usage || 38}
                  color={systemHealth?.disk_usage > 80 ? 'error' : 'primary'}
                />
              </Box>

              <Box sx={{ display: 'flex', alignItems: 'center', mt: 2 }}>
                <Computer sx={{ mr: 1 }} />
                <Typography variant="body2">
                  Uptime: {systemHealth?.uptime || '99.9%'}
                </Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Client Overview */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Client Overview
              </Typography>
              <Grid container spacing={2}>
                {clients?.map((client) => (
                  <Grid item xs={12} sm={6} md={4} key={client.id}>
                    <Card variant="outlined">
                      <CardContent>
                        <Typography variant="subtitle1" gutterBottom>
                          {client.name}
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          Domain: {client.domain}
                        </Typography>
                        <Chip
                          label={client.status || 'Active'}
                          color={client.status === 'active' ? 'success' : 'default'}
                          size="small"
                          sx={{ mt: 1 }}
                        />
                      </CardContent>
                    </Card>
                  </Grid>
                ))}
              </Grid>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
}

export default MainDashboard;