import { Box, Typography, Button } from '@mui/material';
import ProgressBar from '../common/ProgressBar';

interface LayerProgressProps {
  layerIndex: number;
  unlockTime: number;
  isDecrypted: boolean;
  onDecrypt: () => void;
}

export default function LayerProgress({ layerIndex, unlockTime, isDecrypted, onDecrypt }: LayerProgressProps) {
  const now = Date.now() / 1000;
  const unlockDate = new Date(unlockTime * 1000);
  const isUnlockable = now >= unlockTime;

  const getProgress = () => {
    if (isDecrypted) return 100;
    if (isUnlockable) return 90; // Ready but not yet decrypted
    const total = unlockTime;
    const elapsed = now;
    return Math.max(0, Math.min(90, (elapsed / total) * 90));
  };

  const formatTimeLeft = (seconds: number) => {
    if (seconds < 3600) return `${Math.floor(seconds / 60)}分钟`;
    if (seconds < 86400) return `${Math.floor(seconds / 3600)}小时`;
    return `${Math.floor(seconds / 86400)}天`;
  };

  const timeLeft = unlockTime - now;

  return (
    <Box sx={{ mb: 1.5 }}>
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 0.5 }}>
        <Typography variant="body2" sx={{ color: isDecrypted ? '#00d4aa' : isUnlockable ? '#ffa726' : '#42a5f5', fontWeight: 600, minWidth: 32 }}>
          L{layerIndex + 1}
        </Typography>
        {isDecrypted ? (
          <Typography variant="caption" sx={{ color: '#00d4aa' }}>✅ 已解密</Typography>
        ) : isUnlockable ? (
          <Typography variant="caption" sx={{ color: '#ffa726' }}>🔓 可解密</Typography>
        ) : (
          <Typography variant="caption" sx={{ color: '#9e9e9e' }}>
            🔒 {unlockDate.toLocaleDateString('zh-CN')} (还需 {formatTimeLeft(timeLeft)})
          </Typography>
        )}
        {isUnlockable && !isDecrypted && (
          <Button size="small" variant="text" onClick={onDecrypt} sx={{ color: '#00d4aa', ml: 'auto', fontSize: '0.7rem' }}>
            解密
          </Button>
        )}
      </Box>
      <ProgressBar
        value={getProgress()}
        color={isDecrypted ? '#00d4aa' : isUnlockable ? '#ffa726' : '#42a5f5'}
        height={6}
        showPercent={false}
      />
    </Box>
  );
}
