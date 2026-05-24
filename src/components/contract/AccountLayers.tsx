import { Box, Typography } from '@mui/material';
import ProgressBar from '../common/ProgressBar';

interface AccountLayersProps {
  l1_balance: number;
  l2_balance: number;
  l3_balance: number;
  total?: number;
}

export default function AccountLayers({ l1_balance, l2_balance, l3_balance }: AccountLayersProps) {
  const total = l1_balance + l2_balance + l3_balance || 1;

  const layers = [
    { key: 'L1', label: '生存权', balance: l1_balance, color: '#ef5350', inalienable: true },
    { key: 'L2', label: '运营层', balance: l2_balance, color: '#00d4aa', inalienable: false },
    { key: 'L3', label: '责任层', balance: l3_balance, color: '#ffa726', inalienable: false },
  ];

  return (
    <Box sx={{ p: 2, bgcolor: '#111827', borderRadius: 2, border: '1px solid #2a3040' }}>
      <Typography variant="subtitle2" sx={{ color: '#e0e0e0', mb: 1.5, fontWeight: 600 }}>
        🏦 分层账户
      </Typography>
      {layers.map((layer) => (
        <Box key={layer.key} sx={{ mb: 1.5 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.3 }}>
            <Typography variant="caption" sx={{ color: layer.color, fontWeight: 600 }}>
              {layer.key} {layer.label} {layer.inalienable && '🔒'}
            </Typography>
            <Typography variant="caption" sx={{ color: '#e0e0e0', fontFamily: 'monospace' }}>
              {layer.balance}
            </Typography>
          </Box>
          <ProgressBar
            value={(layer.balance / total) * 100}
            color={layer.color}
            height={5}
            showPercent={false}
          />
        </Box>
      ))}
      <Typography variant="caption" sx={{ color: '#9e9e9e', mt: 1, display: 'block' }}>
        总计: <span style={{ color: '#e0e0e0', fontFamily: 'monospace' }}>{total}</span>
      </Typography>
    </Box>
  );
}
