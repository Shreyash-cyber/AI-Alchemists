import React, { useState, useEffect } from 'react';
import {
  Card,
  CardContent,
  Typography,
  Box,
  LinearProgress,
  Chip,
  Grid,
} from '@mui/material';
import {
  TrendingUp,
  Psychology,
  Speed,
  Shield,
} from '@mui/icons-material';
import axios from 'axios';

const API_URL = 'http://localhost:8000';

function AIProgress() {
  const [progress, setProgress] = useState(null);

  useEffect(() => {
    const fetchProgress = async () => {
      try {
        const token = localStorage.getItem('token');
        const response = await axios.get(`${API_URL}/api/ai-progress`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        setProgress(response.data);
      } catch (error) {
        console.error('Failed to fetch AI progress:', error);
      }
    };

    fetchProgress();
    const interval = setInterval(fetchProgress, 60000); // Update every minute
    return () => clearInterval(interval);
  }, []);

  if (!progress) return null;

  return (
    <Card sx={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', color: 'white' }}>
      <CardContent>
        <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
          <Psychology sx={{ fontSize: 32, mr: 1 }} />
          <Typography variant="h6">AI Learning Progress</Typography>
          <Chip
            label={`+${progress.daily_improvement}% today`}
            size="small"
            sx={{ ml: 'auto', bgcolor: 'rgba(255,255,255,0.2)', color: 'white' }}
          />
        </Box>

        <Grid container spacing={2}>
          <Grid item xs={6}>
            <Box sx={{ mb: 2 }}>
              <Typography variant="body2" sx={{ opacity: 0.9 }}>
                Days Learning
              </Typography>
              <Typography variant="h4">{progress.days_learning}</Typography>
            </Box>
          </Grid>
          <Grid item xs={6}>
            <Box sx={{ mb: 2 }}>
              <Typography variant="body2" sx={{ opacity: 0.9 }}>
                Model Accuracy
              </Typography>
              <Typography variant="h4">{progress.accuracy}%</Typography>
            </Box>
          </Grid>
          <Grid item xs={6}>
            <Box sx={{ display: 'flex', alignItems: 'center' }}>
              <Shield sx={{ mr: 1, fontSize: 20 }} />
              <Box>
                <Typography variant="caption" sx={{ opacity: 0.9 }}>
                  Threats Blocked
                </Typography>
                <Typography variant="h6">{progress.threats_prevented_today}</Typography>
              </Box>
            </Box>
          </Grid>
          <Grid item xs={6}>
            <Box sx={{ display: 'flex', alignItems: 'center' }}>
              <Speed sx={{ mr: 1, fontSize: 20 }} />
              <Box>
                <Typography variant="caption" sx={{ opacity: 0.9 }}>
                  Response Time
                </Typography>
                <Typography variant="h6">{progress.response_time_seconds}s</Typography>
              </Box>
            </Box>
          </Grid>
        </Grid>

        <Box sx={{ mt: 2 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
            <Typography variant="body2" sx={{ opacity: 0.9 }}>
              Improvement from Day 1
            </Typography>
            <Typography variant="body2">+{progress.improvement}%</Typography>
          </Box>
          <LinearProgress
            variant="determinate"
            value={progress.improvement}
            sx={{
              height: 8,
              borderRadius: 4,
              bgcolor: 'rgba(255,255,255,0.2)',
              '& .MuiLinearProgress-bar': {
                bgcolor: 'white',
              },
            }}
          />
        </Box>

        <Typography variant="caption" sx={{ display: 'block', mt: 2, opacity: 0.8 }}>
          {progress.events_processed.toLocaleString()} events processed • {progress.false_positive_reduction}% fewer false positives
        </Typography>
      </CardContent>
    </Card>
  );
}

export default AIProgress;
