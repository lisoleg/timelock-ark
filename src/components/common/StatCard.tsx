import { Card, CardContent, Typography, Box } from '@mui/material';

interface StatCardProps {
  icon: string;
  value: string | number;
  label: string;
  trend?: string;
  color?: string;
}

export default function StatCard({ icon, value, label, trend, color = '#00d4aa' }: StatCardProps) {
  return (
    <Card sx={{ height: '100%' }}>
      <CardContent sx={{ p: 2.5, '&:last-child': { pb: 2.5 } }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
          <Box>
            <Typography variant="h4" sx={{ color, fontWeight: 700, fontFamily: 'monospace' }}>
              {value}
            </Typography>
            <Typography variant="body2" sx={{ color: '#9e9e9e', mt: 0.5 }}>
              {label}
            </Typography>
          </Box>
          <Box sx={{ fontSize: '2rem', opacity: 0.8 }}>{icon}</Box>
        </Box>
        {trend && (
          <Typography variant="caption" sx={{ color: '#9e9e9e', mt: 1, display: 'block' }}>
            {trend}
          </Typography>
        )}
      </CardContent>
    </Card>
  );
}
