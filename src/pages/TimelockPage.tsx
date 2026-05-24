import { useEffect, useState } from 'react';
import { Box, Typography, Button, Snackbar, Alert } from '@mui/material';
import { useAppStore } from '../stores/appStore';
import { timelockApi, contractApi } from '../services/api';
import ChainCard from '../components/timelock/ChainCard';
import CreateChainDialog from '../components/timelock/CreateChainDialog';
import type { CreateChainRequest } from '../types';

export default function TimelockPage() {
  const { chains, fetchChains } = useAppStore();
  const [dialogOpen, setDialogOpen] = useState(false);
  const [snackbar, setSnackbar] = useState<{ open: boolean; message: string; severity: 'success' | 'error' }>({
    open: false, message: '', severity: 'success',
  });

  useEffect(() => { fetchChains(); }, []);

  const handleCreate = async (req: CreateChainRequest) => {
    try {
      await timelockApi.createChain(req);
      setSnackbar({ open: true, message: '时间锁链创建成功', severity: 'success' });
      fetchChains();
    } catch (err: any) {
      setSnackbar({ open: true, message: `创建失败: ${err.message}`, severity: 'error' });
    }
  };

  const handleVerify = async (chainId: string) => {
    try {
      const result = await timelockApi.verifyIntegrity(chainId);
      setSnackbar({
        open: true,
        message: result.valid ? '✅ 完整性验证通过' : '❌ 完整性验证失败',
        severity: result.valid ? 'success' : 'error',
      });
    } catch (err: any) {
      setSnackbar({ open: true, message: `验证失败: ${err.message}`, severity: 'error' });
    }
  };

  const handleDecrypt = async (chainId: string, layer: number) => {
    try {
      await timelockApi.decryptLayer(chainId, layer);
      setSnackbar({ open: true, message: `L${layer + 1} 解密成功`, severity: 'success' });
      fetchChains();
    } catch (err: any) {
      setSnackbar({ open: true, message: `解密失败: ${err.message}`, severity: 'error' });
    }
  };

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h5" sx={{ fontWeight: 700 }}>
          ⛓️ 时间锁链管理
        </Typography>
        <Button
          variant="contained"
          onClick={() => setDialogOpen(true)}
          sx={{ bgcolor: '#00d4aa', color: '#0a0e17', fontWeight: 700 }}
        >
          + 创建新锁链
        </Button>
      </Box>

      {chains.length === 0 ? (
        <Box sx={{ textAlign: 'center', py: 8, color: '#9e9e9e' }}>
          <Typography variant="h6">暂无时间锁链</Typography>
          <Typography variant="body2" sx={{ mt: 1 }}>
            点击"创建新锁链"开始构建基于计算难度的时间共识
          </Typography>
        </Box>
      ) : (
        chains.map((chain) => (
          <ChainCard
            key={chain.id}
            chain={chain}
            onVerify={handleVerify}
            onDecrypt={handleDecrypt}
          />
        ))
      )}

      <CreateChainDialog
        open={dialogOpen}
        onClose={() => setDialogOpen(false)}
        onSubmit={handleCreate}
      />

      <Snackbar
        open={snackbar.open}
        autoHideDuration={4000}
        onClose={() => setSnackbar({ ...snackbar, open: false })}
      >
        <Alert severity={snackbar.severity} onClose={() => setSnackbar({ ...snackbar, open: false })}>
          {snackbar.message}
        </Alert>
      </Snackbar>
    </Box>
  );
}
