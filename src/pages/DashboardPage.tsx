import { useEffect } from 'react';
import { Box, Typography, Grid, Card, CardContent, Alert } from '@mui/material';
import { useAppStore } from '../stores/appStore';
import StatCard from '../components/common/StatCard';
import Timeline from '../components/common/Timeline';
import EventFeed from '../components/common/EventFeed';

export default function DashboardPage() {
  const { stats, events, alerts, chains, fetchStats, fetchEvents, fetchAlerts, fetchChains } = useAppStore();

  useEffect(() => {
    fetchStats();
    fetchEvents();
    fetchAlerts();
    fetchChains();
  }, []);

  // Build timeline from chains
  const timelineItems = chains.slice(0, 5).flatMap(chain =>
    chain.layers?.slice(0, 4).map(layer => ({
      label: `L${layer.layer_index + 1}`,
      time: new Date(layer.unlock_time * 1000).toLocaleDateString('zh-CN'),
      status: layer.is_decrypted ? 'completed' as const : Date.now() / 1000 >= layer.unlock_time ? 'in_progress' as const : 'pending' as const,
    })) || []
  );

  return (
    <Box>
      <Typography variant="h5" sx={{ mb: 3, fontWeight: 700 }}>
        📊 治理面板总览
      </Typography>

      {/* Alerts */}
      {alerts.filter(a => a.level === 'critical' || a.level === 'error').map(alert => (
        <Alert key={alert.id} severity="error" sx={{ mb: 2 }}>
          {alert.message}
        </Alert>
      ))}

      {/* Stat Cards */}
      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            icon="⛓️"
            value={stats ? `${stats.unlocked_layers}/${stats.total_layers}` : '0/0'}
            label="时间锁状态"
            color="#00d4aa"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            icon="📜"
            value={stats?.active_contracts ?? 0}
            label="活跃合约"
            color="#42a5f5"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            icon="🏖️"
            value={stats?.active_sandboxes ?? 0}
            label="沙盒实例"
            color="#ffa726"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            icon="🚫"
            value={stats?.pending_io_requests ?? 0}
            label="待审核 I/O"
            color="#ef5350"
          />
        </Grid>
      </Grid>

      {/* Timeline */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="subtitle1" sx={{ mb: 1, fontWeight: 600 }}>
            时间锁进度
          </Typography>
          {timelineItems.length > 0 ? (
            <Timeline items={timelineItems} />
          ) : (
            <Typography variant="body2" sx={{ color: '#9e9e9e', py: 2, textAlign: 'center' }}>
              暂无时间锁链 — 前往"时间锁"页面创建
            </Typography>
          )}
        </CardContent>
      </Card>

      {/* Recent Events */}
      <Card>
        <CardContent>
          <Typography variant="subtitle1" sx={{ mb: 1, fontWeight: 600 }}>
            最近治理事件
          </Typography>
          <EventFeed events={events} maxItems={8} />
        </CardContent>
      </Card>
    </Box>
  );
}
