import { Box, Typography, Tooltip } from '@mui/material';

interface TimelineProps {
  items: {
    label: string;
    time: string;
    status: 'completed' | 'in_progress' | 'pending';
  }[];
}

const STATUS_CONFIG = {
  completed: { color: '#00d4aa', icon: '✅' },
  in_progress: { color: '#ffa726', icon: '⏳' },
  pending: { color: '#42a5f5', icon: '🔒' },
};

export default function Timeline({ items }: TimelineProps) {
  return (
    <Box sx={{ display: 'flex', alignItems: 'center', overflowX: 'auto', py: 2, gap: 0 }}>
      {items.map((item, i) => {
        const cfg = STATUS_CONFIG[item.status];
        return (
          <Box key={i} sx={{ display: 'flex', alignItems: 'center' }}>
            <Tooltip title={`${item.label} — ${item.time}`}>
              <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', minWidth: 80 }}>
                <Box sx={{
                  width: 36, height: 36, borderRadius: '50%',
                  bgcolor: `${cfg.color}22`, border: `2px solid ${cfg.color}`,
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  fontSize: '0.9rem',
                }}>
                  {cfg.icon}
                </Box>
                <Typography variant="caption" sx={{ mt: 0.5, color: cfg.color, fontWeight: 600, textAlign: 'center' }}>
                  {item.label}
                </Typography>
                <Typography variant="caption" sx={{ color: '#9e9e9e', fontSize: '0.65rem' }}>
                  {item.time}
                </Typography>
              </Box>
            </Tooltip>
            {i < items.length - 1 && (
              <Box sx={{
                width: 40, height: 2, mx: 0.5,
                bgcolor: item.status === 'completed' ? '#00d4aa' : '#2a3040',
                borderRadius: 1,
              }} />
            )}
          </Box>
        );
      })}
    </Box>
  );
}
