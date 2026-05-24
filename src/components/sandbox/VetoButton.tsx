import { Button, Dialog, DialogTitle, DialogContent, DialogActions, TextField, Typography } from '@mui/material';
import { useState } from 'react';

interface VetoButtonProps {
  targetId: string;
  targetName: string;
  onVeto: (targetId: string, reason: string) => void;
}

export default function VetoButton({ targetId, targetName, onVeto }: VetoButtonProps) {
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [reason, setReason] = useState('');

  const handleVeto = () => {
    onVeto(targetId, reason || '紧急否决 — 人类守护者行使M102否决权');
    setConfirmOpen(false);
    setReason('');
  };

  return (
    <>
      <Button
        variant="contained"
        size="small"
        onClick={() => setConfirmOpen(true)}
        sx={{
          bgcolor: '#ef5350',
          color: '#fff',
          fontWeight: 700,
          '&:hover': { bgcolor: '#d32f2f' },
          animation: 'pulse 2s ease-in-out infinite',
          '@keyframes pulse': {
            '0%, 100%': { boxShadow: '0 0 0 0 rgba(239, 83, 80, 0.4)' },
            '50%': { boxShadow: '0 0 0 8px rgba(239, 83, 80, 0)' },
          },
        }}
      >
        🚫 紧急否决
      </Button>

      <Dialog open={confirmOpen} onClose={() => setConfirmOpen(false)}
        PaperProps={{ sx: { bgcolor: '#1a1f2e', border: '1px solid #ef5350' } }}
      >
        <DialogTitle sx={{ color: '#ef5350' }}>⚠️ 紧急否决确认</DialogTitle>
        <DialogContent>
          <Typography variant="body2" sx={{ color: '#e0e0e0', mb: 2 }}>
            你正在行使 M102 人类否决权，否决目标：<strong>{targetName}</strong>
          </Typography>
          <Typography variant="caption" sx={{ color: '#9e9e9e', mb: 2, display: 'block' }}>
            此操作将立即阻止该AGI实例的所有输出，需谨慎使用。
          </Typography>
          <TextField
            label="否决原因"
            value={reason}
            onChange={(e) => setReason(e.target.value)}
            fullWidth
            multiline
            rows={2}
            placeholder="说明否决原因..."
            sx={{ '& .MuiOutlinedInput-root': { color: '#e0e0e0' } }}
          />
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2 }}>
          <Button onClick={() => setConfirmOpen(false)} sx={{ color: '#9e9e9e' }}>取消</Button>
          <Button onClick={handleVeto} variant="contained" sx={{ bgcolor: '#ef5350', color: '#fff' }}>
            确认否决
          </Button>
        </DialogActions>
      </Dialog>
    </>
  );
}
