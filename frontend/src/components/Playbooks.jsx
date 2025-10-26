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
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Chip,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  LinearProgress,
  Alert,
  IconButton,
  Tooltip,
  Accordion,
  AccordionSummary,
  AccordionDetails,
} from '@mui/material';
import {
  PlayArrow,
  CheckCircle,
  Error,
  Schedule,
  Refresh,
  ExpandMore,
  Security,
  Computer,
  NetworkCheck,
  Block,
  Assessment,
} from '@mui/icons-material';
import { playbooksAPI, alertsAPI } from '../services/api';

const playbookIcons = {
  1: <Security />,
  2: <Block />,
  3: <NetworkCheck />,
  4: <Computer />,
  5: <Assessment />,
};

function Playbooks() {
  const [playbooks, setPlaybooks] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [logs, setLogs] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [runDialog, setRunDialog] = useState(false);
  const [selectedPlaybook, setSelectedPlaybook] = useState(null);
  const [selectedAlert, setSelectedAlert] = useState('');
  const [executing, setExecuting] = useState(false);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [playbooksData, alertsData, logsData, statsData] = await Promise.all([
        playbooksAPI.getAll(),
        alertsAPI.getAll({ limit: 20 }),
        playbooksAPI.getLogs(),
        playbooksAPI.getStats(),
      ]);

      setPlaybooks(playbooksData);
      setAlerts(alertsData);
      setLogs(logsData);
      setStats(statsData);
    } catch (err) {
      setError('Failed to load playbooks data');
      console.error('Playbooks error:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleRunPlaybook = (playbook) => {
    setSelectedPlaybook(playbook);
    setRunDialog(true);
  };

  const executePlaybook = async () => {
    if (!selectedPlaybook || !selectedAlert) return;

    try {
      setExecuting(true);
      await playbooksAPI.run(selectedPlaybook.id, selectedAlert);
      
      // Refresh logs and stats
      const [logsData, statsData] = await Promise.all([
        playbooksAPI.getLogs(),
        playbooksAPI.getStats(),
      ]);
      
      setLogs(logsData);
      setStats(statsData);
      setRunDialog(false);
      setSelectedAlert('');
    } catch (err) {
      setError('Failed to execute playbook');
    } finally {
      setExecuting(false);
    }
  };

  const getStatusColor = (status) => {
    switch (status?.toLowerCase()) {
      case 'success': return 'success';
      case 'failed': return 'error';
      case 'running': return 'warning';
      default: return 'default';
    }
  };

  const getStatusIcon = (status) => {
    switch (status?.toLowerCase()) {
      case 'success': return <CheckCircle color="success" />;
      case 'failed': return <Error color="error" />;
      case 'running': return <Schedule color="warning" />;
      default: return <Schedule />;
    }
  };

  if (loading) {
    return (
      <Box sx={{ width: '100%' }}>
        <LinearProgress />
        <Typography sx={{ mt: 2, textAlign: 'center' }}>
          Loading playbooks...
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
          Security Playbooks
        </Typography>
        <Tooltip title="Refresh Data">
          <IconButton onClick={fetchData}>
            <Refresh />
          </IconButton>
        </Tooltip>
      </Box>

      <Grid container spacing={3}>
        {/* Statistics Cards */}
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                <PlayArrow color="primary" sx={{ mr: 1 }} />
                <Typography variant="h6">Total Executions</Typography>
              </Box>
              <Typography variant="h3" color="primary">
                {stats?.total_executions || 0}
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
                <CheckCircle color="success" sx={{ mr: 1 }} />
                <Typography variant="h6">Success Rate</Typography>
              </Box>
              <Typography variant="h3" color="success">
                {stats?.success_rate || 95}%
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Last 30 days
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                <Schedule color="info" sx={{ mr: 1 }} />
                <Typography variant="h6">Avg Duration</Typography>
              </Box>
              <Typography variant="h3" color="info">
                {stats?.avg_duration || 2.5}m
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Average execution time
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                <Security color="warning" sx={{ mr: 1 }} />
                <Typography variant="h6">Active Playbooks</Typography>
              </Box>
              <Typography variant="h3" color="warning">
                {playbooks?.length || 0}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Available for execution
              </Typography>
            </CardContent>
          </Card>
        </Grid>

        {/* Available Playbooks */}
        <Grid item xs={12} md={8}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Available Playbooks
              </Typography>
              <Grid container spacing={2}>
                {playbooks?.map((playbook) => (
                  <Grid item xs={12} sm={6} key={playbook.id}>
                    <Card variant="outlined">
                      <CardContent>
                        <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                          {playbookIcons[playbook.id] || <Security />}
                          <Typography variant="h6" sx={{ ml: 1 }}>
                            {playbook.name}
                          </Typography>
                        </Box>
                        <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                          {playbook.description}
                        </Typography>
                        <Box sx={{ display: 'flex', gap: 1, mb: 2 }}>
                          <Chip
                            label={`${playbook.steps?.length || 0} steps`}
                            size="small"
                            color="info"
                          />
                          <Chip
                            label={`${playbook.estimated_duration || 5}min`}
                            size="small"
                            color="default"
                          />
                        </Box>
                        <Button
                          variant="contained"
                          startIcon={<PlayArrow />}
                          onClick={() => handleRunPlaybook(playbook)}
                          fullWidth
                          size="small"
                        >
                          Execute
                        </Button>
                      </CardContent>
                    </Card>
                  </Grid>
                ))}
              </Grid>
            </CardContent>
          </Card>
        </Grid>

        {/* Execution Logs */}
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Recent Executions
              </Typography>
              <List dense>
                {logs?.slice(0, 10).map((log, index) => (
                  <ListItem key={index} divider>
                    <ListItemIcon>
                      {getStatusIcon(log.status)}
                    </ListItemIcon>
                    <ListItemText
                      primary={
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                          <Typography variant="subtitle2">
                            {log.playbook_name}
                          </Typography>
                          <Chip
                            label={log.status || 'Unknown'}
                            color={getStatusColor(log.status)}
                            size="small"
                          />
                        </Box>
                      }
                      secondary={
                        <Box>
                          <Typography variant="body2" color="text.secondary">
                            Duration: {log.duration || 'N/A'}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            {new Date(log.timestamp).toLocaleString()}
                          </Typography>
                        </Box>
                      }
                    />
                  </ListItem>
                ))}
              </List>
            </CardContent>
          </Card>
        </Grid>

        {/* Playbook Details */}
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Playbook Details
              </Typography>
              {playbooks?.map((playbook) => (
                <Accordion key={playbook.id}>
                  <AccordionSummary expandIcon={<ExpandMore />}>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                      {playbookIcons[playbook.id] || <Security />}
                      <Typography variant="subtitle1">
                        {playbook.name}
                      </Typography>
                      <Chip
                        label={`${playbook.steps?.length || 0} steps`}
                        size="small"
                      />
                    </Box>
                  </AccordionSummary>
                  <AccordionDetails>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                      {playbook.description}
                    </Typography>
                    <Typography variant="subtitle2" gutterBottom>
                      Execution Steps:
                    </Typography>
                    <List dense>
                      {playbook.steps?.map((step, index) => (
                        <ListItem key={index}>
                          <ListItemText
                            primary={`${index + 1}. ${step.name || step}`}
                            secondary={step.description}
                          />
                        </ListItem>
                      ))}
                    </List>
                  </AccordionDetails>
                </Accordion>
              ))}
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Run Playbook Dialog */}
      <Dialog open={runDialog} onClose={() => setRunDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Execute Playbook</DialogTitle>
        <DialogContent>
          <Typography variant="body1" sx={{ mb: 2 }}>
            Execute "{selectedPlaybook?.name}" playbook for a specific alert.
          </Typography>
          <FormControl fullWidth>
            <InputLabel>Select Alert</InputLabel>
            <Select
              value={selectedAlert}
              onChange={(e) => setSelectedAlert(e.target.value)}
              label="Select Alert"
            >
              {alerts?.map((alert) => (
                <MenuItem key={alert.id} value={alert.id}>
                  {alert.type} - {alert.user} ({alert.severity})
                </MenuItem>
              ))}
            </Select>
          </FormControl>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setRunDialog(false)}>Cancel</Button>
          <Button
            onClick={executePlaybook}
            variant="contained"
            disabled={!selectedAlert || executing}
            startIcon={executing ? <Schedule /> : <PlayArrow />}
          >
            {executing ? 'Executing...' : 'Execute'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}

export default Playbooks;