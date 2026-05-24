import { Box, Typography, Chip } from '@mui/material';

interface EventFeedProps {
  events: {
    id: string;
    event_type: string;
    description: string;
    timestamp: number;
  }[];
  maxItems?: number;
}

const TYPE_ICONS: Record<string, string> = {
  exchange: '🔄',
  veto: '🚫',
  phi_evaluation: '🧠',
  metacognitive: '🔬',
  lock_upgrade: '⬆️',
  sandbox: '🏖️',
  account: '💰',
};

export default function EventFeed({ events, maxItems = 10 }: EventFeedProps) {
  const displayEvents = events.slice(0, maxItems);

  return (
    <Box>
      {displayEvents.length === 0 && (
        <Typography variant="body2" sx={{ color: '#9e9e9e', py: 2, textAlign: 'center' }}>
          暂无事件
        </Typography>
      )}
      {displayEvents.map((event) => {
        const icon = TYPE_ICONS[event.event_type] || '📌';
        const time = new Date(event.timestamp * 1000).toLocaleString('zh-CN');

        return (
          <Box
            key={event.id}
            sx={{
              display: 'flex', alignItems: 'center', gap: 1.5,
              py: 1, px: 1.5, borderRadius: 1,
              '&:hover': { bgcolor: 'rgba(255,255,255,0.03)' },
              borderBottom: '1px solid #1a1f2e',
            }}
          >
            <Box sx={{ fontSize: '1.1rem' }}>{icon}</Box>
            <Box sx={{ flexGrow: 1 }}>
              <Typography variant="body2" sx={{ color: '#e0e0e0' }}>
                {event.description}
              </Typography>
            </Box>
            <Typography variant="caption" sx={{ color: '#666', whiteSpace: 'nowrap', fontFamily: 'monospace' }}>
              {time}
            </Typography>
          </Box>
        );
      })}
    </Box>
  );
}
