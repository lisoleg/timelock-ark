import { useState } from 'react';
import {
  Dialog, DialogTitle, DialogContent, DialogActions,
  Button, TextField, Typography, Box, IconButton,
} from '@mui/material';
import type { CreateChainRequest } from '../../types';

interface CreateChainDialogProps {
  open: boolean;
  onClose: () => void;
  onSubmit: (req: CreateChainRequest) => void;
}

export default function CreateChainDialog({ open, onClose, onSubmit }: CreateChainDialogProps) {
  const [name, setName] = useState('');
  const [layers, setLayers] = useState(3);
  const [plaintext, setPlaintext] = useState('');
  const [unlockTimes, setUnlockTimes] = useState<number[]>([1, 24, 168]); // hours: 1h, 1d, 7d

  const handleLayersChange = (n: number) => {
    const clamped = Math.max(1, Math.min(10, n));
    setLayers(clamped);
    // Auto-generate unlock times: exponential spacing
    const times = Array.from({ length: clamped }, (_, i) =>
      Math.round(Math.pow(2, i) * 1) // 1h, 2h, 4h, 8h, ...
    );
    setUnlockTimes(times);
  };

  const handleSubmit = () => {
    if (!name.trim()) return;
    onSubmit({
      name: name.trim(),
      total_layers: layers,
      layer_unlock_times: unlockTimes.map(h => h * 3600 + Date.now() / 1000), // Convert to absolute Unix timestamp
      plaintext,
    });
    setName('');
    setLayers(3);
    setPlaintext('');
    setUnlockTimes([1, 24, 168]);
    onClose();
  };

  return (
    <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth
      PaperProps={{ sx: { bgcolor: '#1a1f2e', border: '1px solid #2a3040' } }}
    >
      <DialogTitle sx={{ color: '#00d4aa' }}>⛓️ 创建新时间锁链</DialogTitle>
      <DialogContent>
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 1 }}>
          <TextField
            label="锁链名称"
            value={name}
            onChange={(e) => setName(e.target.value)}
            fullWidth
            size="small"
            sx={{ '& .MuiOutlinedInput-root': { color: '#e0e0e0' } }}
          />
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
            <Typography variant="body2" sx={{ color: '#9e9e9e' }}>加密层数</Typography>
            <IconButton size="small" onClick={() => handleLayersChange(layers - 1)} sx={{ color: '#00d4aa' }}>-</IconButton>
            <Typography sx={{ color: '#e0e0e0', fontFamily: 'monospace', fontWeight: 600 }}>{layers}</Typography>
            <IconButton size="small" onClick={() => handleLayersChange(layers + 1)} sx={{ color: '#00d4aa' }}>+</IconButton>
          </Box>
          <Box>
            <Typography variant="caption" sx={{ color: '#9e9e9e', mb: 1, display: 'block' }}>
              各层解锁时间（小时后）
            </Typography>
            <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
              {unlockTimes.map((t, i) => (
                <Box key={i} sx={{
                  px: 1.5, py: 0.5, borderRadius: 1,
                  bgcolor: '#2a3040', color: '#e0e0e0',
                  fontSize: '0.8rem', fontFamily: 'monospace',
                }}>
                  L{i + 1}: {t}h
                </Box>
              ))}
            </Box>
          </Box>
          <TextField
            label="加密内容"
            value={plaintext}
            onChange={(e) => setPlaintext(e.target.value)}
            fullWidth
            multiline
            rows={3}
            placeholder="输入要时间锁加密的内容..."
            sx={{ '& .MuiOutlinedInput-root': { color: '#e0e0e0' } }}
          />
        </Box>
      </DialogContent>
      <DialogActions sx={{ px: 3, pb: 2 }}>
        <Button onClick={onClose} sx={{ color: '#9e9e9e' }}>取消</Button>
        <Button
          onClick={handleSubmit}
          variant="contained"
          disabled={!name.trim()}
          sx={{ bgcolor: '#00d4aa', color: '#0a0e17', '&:hover': { bgcolor: '#00bb99' } }}
        >
          创建锁链
        </Button>
      </DialogActions>
    </Dialog>
  );
}
