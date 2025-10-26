import React, { useState, useEffect, useRef } from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  Button,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  TextField,
  Chip,
  List,
  ListItem,
  ListItemText,
  LinearProgress,
  Alert,
  IconButton,
  Tooltip,
  Switch,
  FormControlLabel,
} from '@mui/material';
import {
  PlayArrow,
  Stop,
  Refresh,
  Download,
  Traffic,
  Speed,
  Security,
} from '@mui/icons-material';
import { trafficAPI, createWebSocketConnection } from '../services/api';

function TrafficSimulator() {
  const [config, setConfig] = useState({
    complexity: 'medium',
    event_count: 50,
    duration: 60,
    event_types: ['login_attempt', 'data_access', 'file_download'],
  });
  const [isRunning, setIsRunning] = useState(false);
  const [logs, setLogs] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [liveMode, setLiveMode] = useState(false);
  const wsRef = useRef(null);

  const eventTypes = [
    'login_attempt',
    'data_access',
    'file_download',
    'network_scan',
    'privilege_escalation',
    'malware_detection',
    'suspicious_activity',
  ];

  const fetchLogs = async () => {
    try {
      const logsData = await trafficAPI.getLogs(100);
      setLogs(logsData);
    } catch (err) {
      console.error('Failed to fetch logs:', err);
    }
  };

  const fetchStats = async () => {
    try {
      const statsData = await trafficAPI.getStats();
      setStats(statsData);
    } catch (err) {
      console.error('Failed to fetch stats:', err);
    }
  };

  useEffect(() => {
    fetchLogs();
    fetchStats();
  }, []);

  useEffect(() => {
    if (liveMode && !wsRef.current) {
      wsRef.current = createWebSocketConnection('/traffic/logs/live');
      
      wsRef.current.onmessage = (event) => {
        const newLog = JSON.parse(event.data);
        setLogs(prev => [newLog, ...prev.slice(0, 99)]);
      };

      wsRef.current.onerror = (error) => {
        console.error('WebSocket error:', error);
        setLiveMode(false);
      };
    } else if (!liveMode && wsRef.current) {
      wsRef.current.close();
      wsRef.current = null;
    }

    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [liveMode]);

  const handleConfigChange = (field, value) => {
    setConfig(prev => ({
      ...prev,
      [field]: value,
    }));
  };

  const handleEventTypesChange = (event) => {
    setConfig(prev => ({
      ...prev,
      event_types: event.target.value,
    }));
  };

  const startSimulation = async () => {
    try {
      setLoading(true);
      setError('');
      setIsRunning(true);
      
      await trafficAPI.simulate(config);
      
      // Refresh logs and stats after simulation
      setTimeout(() => {
        fetchLogs();
        fetchStats();
        setIsRunning(false);
      }, config.duration * 1000);
      
    } catch (err) {
      setError('Failed to start simulation');
      setIsRunning(false);
    } finally {
      setLoading(false);
    }
  };

  const stopSimulation = () => {
    setIsRunning(false);
    setLoading(false);
  };

  const getSeverityColor = (severity) => {
    switch (severity?.toLowerCase()) {
      case 'critical': return 'error';
      case 'high': return 'warning';
      case 'medium': return 'info';
      case 'low': return 'success';
      default: return 'default';
    }
  };

  const downloadLogs = () => {
    const dataStr = JSON.stringify(logs, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `traffic_logs_${new Date().toISOString().split('T')[0]}.json`;
    link.click();
    URL.revokeObjectURL(url);
  };

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4" component="h1">
          Traffic Simulator
        </Typography>
        <Box sx={{ display: 'flex', gap: 1 }}>
          <FormControlLabel
            control={
              <Switch
                checked={liveMode}
                onChange={(e) => setLiveMode(e.target.checked)}
                disabled={isRunning}
              />
            }
            label="Live Mode"
          />
          <Tooltip title="Refresh Data">
            <IconButton onClick={() => { fetchLogs(); fetchStats(); }}>
              <Refresh />
            </IconButton>
          </Tooltip>
        </Box>
      </Box>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      <Grid container spacing={3}>
        {/* Configuration Panel */}
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Simulation Configuration
              </Typography>
              
              <FormControl fullWidth sx={{ mb: 2 }}>
                <InputLabel>Complexity</InputLabel>
                <Select
                  value={config.complexity}
                  label="Complexity"
                  onChange={(e) => handleConfigChange('complexity', e.target.value)}
                  disabled={isRunning}
                >
                  <MenuItem value="low">Low</MenuItem>
                  <MenuItem value="medium">Medium</MenuItem>
                  <MenuItem value="high">High</MenuItem>
                  <MenuItem value="extreme">Extreme</MenuItem>
                </Select>
              </FormControl>

              <TextField
                fullWidth
                label="Event Count"
                type="number"
                value={config.event_count}
                onChange={(e) => handleConfigChange('event_count', parseInt(e.target.value))}
                disabled={isRunning}
                sx={{ mb: 2 }}
                inputProps={{ min: 1, max: 1000 }}
              />

              <TextField
                fullWidth
                label="Duration (seconds)"
                type="number"
                value={config.duration}
                onChange={(e) => handleConfigChange('duration', parseInt(e.target.value))}
                disabled={isRunning}
                sx={{ mb: 2 }}
                inputProps={{ min: 10, max: 3600 }}
              />

              <FormControl fullWidth sx={{ mb: 3 }}>
                <InputLabel>Event Types</InputLabel>
                <Select
                  multiple
                  value={config.event_types}
                  onChange={handleEventTypesChange}
                  disabled={isRunning}
                  renderValue={(selected) => (
                    <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                      {selected.map((value) => (
                        <Chip key={value} label={value} size="small" />
                      ))}
                    </Box>
                  )}
                >
                  {eventTypes.map((type) => (
                    <MenuItem key={type} value={type}>
                      {type.replace('_', ' ').toUpperCase()}
                    </MenuItem>
                  ))}
                </Select>
              </FormControl>

              <Box sx={{ display: 'flex', gap: 1 }}>
                <Button
                  variant="contained"
                  startIcon={isRunning ? <Stop /> : <PlayArrow />}
                  onClick={isRunning ? stopSimulation : startSimulation}
                  disabled={loading}
                  fullWidth
                  color={isRunning ? 'error' : 'primary'}
                >
                  {isRunning ? 'Stop' : 'Start'} Simulation
                </Button>
              </Box>

              {loading && (
                <Box sx={{ mt: 2 }}>
                  <LinearProgress />
                  <Typography variant="body2" sx={{ mt: 1, textAlign: 'center' }}>
                    Generating traffic...
                  </Typography>
                </Box>
              )}
            </CardContent>
          </Card>

          {/* Statistics */}
          {stats && (
            <Card sx={{ mt: 2 }}>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Statistics
                </Typography>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                  <Traffic sx={{ mr: 1, color: 'primary.main' }} />
                  <Typography variant="body2">
                    Total Events: {stats.total_events || 0}
                  </Typography>
                </Box>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                  <Speed sx={{ mr: 1, color: 'info.main' }} />
                  <Typography variant="body2">
                    Events/Hour: {stats.events_per_hour || 0}
                  </Typography>
                </Box>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                  <Security sx={{ mr: 1, color: 'warning.main' }} />
                  <Typography variant="body2">
                    Risk Events: {stats.risk_events || 0}
                  </Typography>
                </Box>
              </CardContent>
            </Card>
          )}
        </Grid>

        {/* Live Logs */}
        <Grid item xs={12} md={8}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                <Typography variant="h6">
                  Live Traffic Logs {liveMode && <Chip label="LIVE" color="success" size="small" sx={{ ml: 1 }} />}
                </Typography>
                <Button
                  startIcon={<Download />}
                  onClick={downloadLogs}
                  disabled={logs.length === 0}
                  size="small"
                >
                  Export
                </Button>
              </Box>
              
              <Box sx={{ height: 500, overflow: 'auto' }}>
                {logs.length > 0 ? (
                  <List dense>
                    {logs.map((log, index) => (
                      <ListItem key={index} divider>
                        <ListItemText
                          primary={
                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                              <Typography variant="subtitle2">
                                {log.event_type?.replace('_', ' ').toUpperCase() || 'EVENT'}
                              </Typography>
                              <Chip
                                label={log.severity || 'Medium'}
                                color={getSeverityColor(log.severity)}
                                size="small"
                              />
                              <Typography variant="caption" color="text.secondary">
                                {new Date(log.timestamp).toLocaleTimeString()}
                              </Typography>
                            </Box>
                          }
                          secondary={
                            <Box>
                              <Typography variant="body2">
                                User: {log.user || 'Unknown'} | IP: {log.ip_address || 'N/A'}
                              </Typography>
                              <Typography variant="body2" color="text.secondary">
                                {log.message || 'Security event detected'}
                              </Typography>
                            </Box>
                          }
                        />
                      </ListItem>
                    ))}
                  </List>
                ) : (
                  <Box sx={{ textAlign: 'center', py: 4 }}>
                    <Traffic sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
                    <Typography color="text.secondary">
                      No traffic logs available. Start a simulation to generate events.
                    </Typography>
                  </Box>
                )}
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
}

export default TrafficSimulator;