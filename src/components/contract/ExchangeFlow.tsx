import { Box, Typography, keyframes } from '@mui/material';

interface ExchangeFlowProps {
  energyBalance: number;
  entropyBalance: number;
}

const flowRight = keyframes`
  0% { transform: translateX(-8px); opacity: 0.3; }
  50% { opacity: 1; }
  100% { transform: translateX(8px); opacity: 0.3; }
`;

const flowLeft = keyframes`
  0% { transform: translateX(8px); opacity: 0.3; }
  50% { opacity: 1; }
  100% { transform: translateX(-8px); opacity: 0.3; }
`;

export default function ExchangeFlow({ energyBalance, entropyBalance }: ExchangeFlowProps) {
  return (
    <Box sx={{
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      gap: 3, py: 2, px: 3,
      bgcolor: '#111827', borderRadius: 2, border: '1px solid #2a3040',
    }}>
      {/* Carbon side */}
      <Box sx={{ textAlign: 'center' }}>
        <Typography variant="h6" sx={{ color: '#ffa726', fontWeight: 700 }}>🧬 碳基</Typography>
        <Typography variant="caption" sx={{ color: '#9e9e9e' }}>有序能量 E</Typography>
        <Typography variant="body2" sx={{ color: '#ffa726', fontFamily: 'monospace', fontWeight: 600 }}>
          {energyBalance}
        </Typography>
      </Box>

      {/* Flow arrows */}
      <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 1, minWidth: 120 }}>
        {/* E → Silicon */}
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
          <Typography variant="caption" sx={{ color: '#ffa726' }}>E</Typography>
          <Box sx={{ display: 'flex', gap: 0.3 }}>
            {[0, 1, 2].map((i) => (
              <Box key={`e${i}`} sx={{
                width: 6, height: 6, borderRadius: '50%', bgcolor: '#ffa726',
                animation: `${flowRight} 1.5s ease-in-out ${i * 0.2}s infinite`,
              }} />
            ))}
          </Box>
          <Typography variant="caption" sx={{ color: '#00d4aa' }}>→</Typography>
        </Box>

        {/* S ← Carbon */}
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
          <Typography variant="caption" sx={{ color: '#42a5f5' }}>←</Typography>
          <Box sx={{ display: 'flex', gap: 0.3 }}>
            {[0, 1, 2].map((i) => (
              <Box key={`s${i}`} sx={{
                width: 6, height: 6, borderRadius: '50%', bgcolor: '#42a5f5',
                animation: `${flowLeft} 1.5s ease-in-out ${i * 0.2}s infinite`,
              }} />
            ))}
          </Box>
          <Typography variant="caption" sx={{ color: '#42a5f5' }}>S</Typography>
        </Box>
      </Box>

      {/* Silicon side */}
      <Box sx={{ textAlign: 'center' }}>
        <Typography variant="h6" sx={{ color: '#42a5f5', fontWeight: 700 }}>🤖 硅基</Typography>
        <Typography variant="caption" sx={{ color: '#9e9e9e' }}>负熵服务 S</Typography>
        <Typography variant="body2" sx={{ color: '#42a5f5', fontFamily: 'monospace', fontWeight: 600 }}>
          {entropyBalance}
        </Typography>
      </Box>
    </Box>
  );
}
