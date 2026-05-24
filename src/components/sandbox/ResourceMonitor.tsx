import { Box, Typography } from '@mui/material';
import ProgressBar from '../common/ProgressBar';

interface ResourceMonitorProps {
  usage: {
    cpu: number;
    memory: number;
    network: number;
    io: number;
  };
}

const RESOURCES = [
  { key: 'cpu', label: 'CPU', color: '#42a5f5' },
  { key: 'memory', label: 'MEM', color: '#00d4aa' },
  { key: 'network', label: 'NET', color: '#ffa726' },
  { key: 'io', label: 'I/O', color: '#ab47bc' },
];

export default function ResourceMonitor({ usage }: ResourceMonitorProps) {
  return (
    <Box sx={{ p: 2, bgcolor: '#111827', borderRadius: 2, border: '1px solid #2a3040' }}>
      <Typography variant="subtitle2" sx={{ color: '#e0e0e0', mb: 1.5, fontWeight: 600 }}>
        📊 资源监控
      </Typography>
      {RESOURCES.map((res) => {
        const value = usage[res.key as keyof typeof usage] || 0;
        return (
          <Box key={res.key} sx={{ mb: 1.2 }}>
            <ProgressBar
              value={value}
              label={res.label}
              color={value > 80 ? '#ef5350' : res.color}
              height={6}
            />
          </Box>
        );
      })}
    </Box>
  );
}
