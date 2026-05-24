import { Box, Typography, Chip } from '@mui/material';
import ProgressBar from '../common/ProgressBar';

interface IOGatewayProps {
  pending: number;
  approved: number;
  rejected: number;
}

export default function IOGateway({ pending, approved, rejected }: IOGatewayProps) {
  const total = pending + approved + rejected || 1;

  return (
    <Box sx={{ p: 2, bgcolor: '#111827', borderRadius: 2, border: '1px solid #2a3040' }}>
      <Typography variant="subtitle2" sx={{ color: '#e0e0e0', mb: 1.5, fontWeight: 600 }}>
        🚪 I/O 审核网关
      </Typography>

      <Box sx={{ display: 'flex', gap: 1, mb: 2 }}>
        <Chip label={`待审核 ${pending}`} size="small" sx={{ bgcolor: '#ffa72622', color: '#ffa726', fontWeight: 600 }} />
        <Chip label={`已通过 ${approved}`} size="small" sx={{ bgcolor: '#00d4aa22', color: '#00d4aa', fontWeight: 600 }} />
        <Chip label={`已否决 ${rejected}`} size="small" sx={{ bgcolor: '#ef535022', color: '#ef5350', fontWeight: 600 }} />
      </Box>

      <Box sx={{ display: 'flex', gap: 1 }}>
        <Box sx={{ flex: approved }}>
          <ProgressBar value={100} color="#00d4aa" height={10} showPercent={false} />
        </Box>
        <Box sx={{ flex: pending }}>
          <ProgressBar value={100} color="#ffa726" height={10} showPercent={false} />
        </Box>
        <Box sx={{ flex: rejected || 0.5 }}>
          <ProgressBar value={100} color="#ef5350" height={10} showPercent={false} />
        </Box>
      </Box>
    </Box>
  );
}
