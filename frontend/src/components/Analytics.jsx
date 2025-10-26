import React, { useState, useEffect } from 'react';
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  LinearProgress,
  Alert,
  IconButton,
  Tooltip,
} from '@mui/material';
import { alpha } from '@mui/material/styles';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip as RechartsTooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
  AreaChart,
  Area,
} from 'recharts';
import { Refresh, TrendingUp, Security, Warning, Speed, Shield } from '@mui/icons-material';
import { analyticsAPI } from '../services/api';

const COLORS = ['#f44336', '#ff9800', '#2196f3', '#4caf50'];

function Analytics() {
  const [timeRange, setTimeRange] = useState('24h');
  const [trends, setTrends] = useState([]);
  const [severityData, setSeverityData] = useState([]);
  const [topUsers, setTopUsers] = useState([]);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchAnalyticsData = async () => {
    try {
      setLoading(true);
      const [trendsData, severityDistribution, topUsersData, summaryData] = await Promise.all([
        analyticsAPI.getTrends(timeRange),
        analyticsAPI.getSeverityDistribution(),
        analyticsAPI.getTopUsers(),
        analyticsAPI.getSummary(),
      ]);

      setTrends(trendsData);
      setSeverityData(severityDistribution);
      setTopUsers(topUsersData);
      setSummary(summaryData);
    } catch (err) {
      setError('Failed to load analytics data');
      console.error('Analytics error:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAnalyticsData();
  }, [timeRange]);

  const handleTimeRangeChange = (event) => {
    setTimeRange(event.target.value);
  };

  if (loading) {
    return (
      <Box sx={{ width: '100%' }}>
        <LinearProgress />
        <Typography sx={{ mt: 2, textAlign: 'center' }}>
          Loading analytics...
        </Typography>
      </Box>
    );
  }

  if (error) {
    return (
      <Alert severity="error" sx={{ mb: 2 }}>
        {error}
        <IconButton onClick={fetchAnalyticsData} size="small" sx={{ ml: 1 }}>
          <Refresh />
        </IconButton>
      </Alert>
    );
  }

  const MetricCard = ({ icon, title, value, subtitle, color, trend }) => {
    const hexToRgba = (hex, alpha) => {
      const r = parseInt(hex.slice(1, 3), 16);
      const g = parseInt(hex.slice(3, 5), 16);
      const b = parseInt(hex.slice(5, 7), 16);
      return `rgba(${r}, ${g}, ${b}, ${alpha})`;
    };

    return (
      <Card 
        sx={{ 
          height: '100%',
          background: `linear-gradient(135deg, ${hexToRgba(color, 0.1)} 0%, ${hexToRgba(color, 0.05)} 100%)`,
          border: `1px solid ${hexToRgba(color, 0.2)}`,
          transition: 'transform 0.2s, box-shadow 0.2s',
          '&:hover': {
            transform: 'translateY(-4px)',
            boxShadow: 4,
          }
        }}
      >
        <CardContent>
          <Box sx={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
            <Box sx={{ flex: 1 }}>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                {title}
              </Typography>
              <Typography variant="h3" sx={{ fontWeight: 600, color, mb: 1 }}>
                {value}
              </Typography>
              <Typography variant="caption" color="text.secondary">
                {subtitle}
              </Typography>
            </Box>
            <Box 
              sx={{ 
                bgcolor: hexToRgba(color, 0.1), 
                p: 1.5, 
                borderRadius: 2,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center'
              }}
            >
              {icon}
            </Box>
          </Box>
          {trend && (
            <Box sx={{ display: 'flex', alignItems: 'center', mt: 2 }}>
              <TrendingUp sx={{ fontSize: 16, mr: 0.5, color: trend > 0 ? 'success.main' : 'error.main' }} />
              <Typography variant="caption" color={trend > 0 ? 'success.main' : 'error.main'}>
                {trend > 0 ? '+' : ''}{trend}% from last period
              </Typography>
            </Box>
          )}
        </CardContent>
      </Card>
    );
  };

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Box>
          <Typography variant="h4" component="h1" sx={{ fontWeight: 600 }}>
            Security Analytics
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
            Real-time insights and threat intelligence
          </Typography>
        </Box>
        <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
          <FormControl size="small" sx={{ minWidth: 150 }}>
            <InputLabel>Time Range</InputLabel>
            <Select
              value={timeRange}
              label="Time Range"
              onChange={handleTimeRangeChange}
            >
              <MenuItem value="1h">Last Hour</MenuItem>
              <MenuItem value="24h">Last 24 Hours</MenuItem>
              <MenuItem value="7d">Last 7 Days</MenuItem>
              <MenuItem value="30d">Last 30 Days</MenuItem>
            </Select>
          </FormControl>
          <Tooltip title="Refresh Data">
            <IconButton onClick={fetchAnalyticsData} sx={{ bgcolor: 'action.hover' }}>
              <Refresh />
            </IconButton>
          </Tooltip>
        </Box>
      </Box>

      <Grid container spacing={3}>
        {/* Metric Cards */}
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            icon={<Security sx={{ fontSize: 32, color: '#2196f3' }} />}
            title="Total Events"
            value={summary?.total_events || 0}
            subtitle={timeRange === '1h' ? 'Last hour' : 
                     timeRange === '24h' ? 'Last 24 hours' :
                     timeRange === '7d' ? 'Last 7 days' : 'Last 30 days'}
            color="#2196f3"
            trend={12}
          />
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            icon={<Warning sx={{ fontSize: 32, color: '#f44336' }} />}
            title="Critical Events"
            value={summary?.critical_events || 0}
            subtitle="High priority incidents"
            color="#f44336"
            trend={-8}
          />
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            icon={<Speed sx={{ fontSize: 32, color: '#4caf50' }} />}
            title="Avg Response"
            value={`${summary?.avg_response_time || '2.5'}m`}
            subtitle="Average response time"
            color="#4caf50"
            trend={-15}
          />
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <MetricCard
            icon={<Shield sx={{ fontSize: 32, color: '#ff9800' }} />}
            title="Detection Rate"
            value="94.2%"
            subtitle="AI accuracy score"
            color="#ff9800"
            trend={5}
          />
        </Grid>

        {/* Alert Trends Chart */}
        <Grid item xs={12} lg={8}>
          <Card sx={{ height: '100%' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
                Alert Trends Over Time
              </Typography>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                Monitor security event patterns and anomalies
              </Typography>
              <Box sx={{ width: '100%', height: 350, mt: 2 }}>
                <ResponsiveContainer>
                  <AreaChart data={trends}>
                    <defs>
                      <linearGradient id="colorCount" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#2196f3" stopOpacity={0.3}/>
                        <stop offset="95%" stopColor="#2196f3" stopOpacity={0}/>
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e0e0e0" />
                    <XAxis 
                      dataKey="timestamp" 
                      tick={{ fontSize: 12 }}
                      stroke="#666"
                    />
                    <YAxis 
                      tick={{ fontSize: 12 }}
                      stroke="#666"
                    />
                    <RechartsTooltip 
                      contentStyle={{ 
                        borderRadius: 8, 
                        border: 'none',
                        boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
                      }}
                    />
                    <Area 
                      type="monotone" 
                      dataKey="count" 
                      stroke="#2196f3" 
                      strokeWidth={3}
                      fill="url(#colorCount)"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Severity Distribution */}
        <Grid item xs={12} lg={4}>
          <Card sx={{ height: '100%' }}>
            <CardContent>
              <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
                Severity Distribution
              </Typography>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                Breakdown by threat level
              </Typography>
              <Box sx={{ width: '100%', height: 350, mt: 2 }}>
                <ResponsiveContainer>
                  <PieChart>
                    <Pie
                      data={severityData}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                      outerRadius={100}
                      fill="#8884d8"
                      dataKey="value"
                    >
                      {severityData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <RechartsTooltip />
                  </PieChart>
                </ResponsiveContainer>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Top Users by Alert Count */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
                Top Users by Alert Count
              </Typography>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                Users with most security events
              </Typography>
              <Box sx={{ width: '100%', height: 300, mt: 2 }}>
                <ResponsiveContainer>
                  <BarChart data={topUsers} layout="horizontal">
                    <CartesianGrid strokeDasharray="3 3" stroke="#e0e0e0" />
                    <XAxis type="number" tick={{ fontSize: 12 }} stroke="#666" />
                    <YAxis dataKey="user" type="category" width={100} tick={{ fontSize: 12 }} stroke="#666" />
                    <RechartsTooltip 
                      contentStyle={{ 
                        borderRadius: 8, 
                        border: 'none',
                        boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
                      }}
                    />
                    <Bar dataKey="count" fill="#2196f3" radius={[0, 8, 8, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        {/* Alert Types Distribution */}
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom sx={{ fontWeight: 600 }}>
                Alert Types Distribution
              </Typography>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                Most common threat categories
              </Typography>
              <Box sx={{ width: '100%', height: 300, mt: 2 }}>
                <ResponsiveContainer>
                  <BarChart data={summary?.alert_types || []}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e0e0e0" />
                    <XAxis dataKey="type" tick={{ fontSize: 12 }} stroke="#666" />
                    <YAxis tick={{ fontSize: 12 }} stroke="#666" />
                    <RechartsTooltip 
                      contentStyle={{ 
                        borderRadius: 8, 
                        border: 'none',
                        boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
                      }}
                    />
                    <Bar dataKey="count" fill="#ff9800" radius={[8, 8, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
}

export default Analytics;
