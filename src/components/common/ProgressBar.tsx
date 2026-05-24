import { Box, LinearProgress, Typography } from '@mui/material';

interface ProgressBarProps {
  value: number;    // 0-100
  label?: string;
  color?: string;
  height?: number;
  showPercent?: boolean;
}

export default function ProgressBar({
  value,
  label,
  color = '#00d4aa',
  height = 8,
  showPercent = true,
}: ProgressBarProps) {
  const clamped = Math.max(0, Math.min(100, value));

  return (
    <Box sx={{ width: '100%' }}>
      {(label || showPercent) && (
        <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
          {label && <Typography variant="caption" sx={{ color: '#9e9e9e' }}>{label}</Typography>}
          {showPercent && (
            <Typography variant="caption" sx={{ color, fontWeight: 600, fontFamily: 'monospace' }}>
              {clamped.toFixed(1)}%
            </Typography>
          )}
        </Box>
      )}
      <Box sx={{ width: '100%', bgcolor: '#1a1f2e', borderRadius: height / 2, overflow: 'hidden' }}>
        <Box
          sx={{
            width: `${clamped}%`,
            height,
            bgcolor: color,
            borderRadius: height / 2,
            transition: 'width 0.5s ease',
            background: `linear-gradient(90deg, ${color}88, ${color})`,
          }}
        />
      </Box>
    </Box>
  );
}
