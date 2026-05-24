import { Chip } from '@mui/material';

interface ParetoBadgeProps {
  isPareto: boolean;
  size?: 'small' | 'medium';
}

export default function ParetoBadge({ isPareto, size = 'small' }: ParetoBadgeProps) {
  return (
    <Chip
      label={isPareto ? '✅ 帕累托有效' : '❌ 帕累托违反'}
      size={size}
      sx={{
        bgcolor: isPareto ? 'rgba(0, 212, 170, 0.12)' : 'rgba(239, 83, 80, 0.12)',
        color: isPareto ? '#00d4aa' : '#ef5350',
        fontWeight: 700,
        fontSize: size === 'small' ? '0.7rem' : '0.85rem',
      }}
    />
  );
}
