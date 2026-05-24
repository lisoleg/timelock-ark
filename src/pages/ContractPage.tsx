import { useEffect, useState } from 'react';
import { Box, Typography, Card, CardContent, Button, Snackbar, Alert, Dialog, DialogTitle, DialogContent, DialogActions, TextField } from '@mui/material';
import { useAppStore } from '../stores/appStore';
import { contractApi } from '../services/api';
import ExchangeFlow from '../components/contract/ExchangeFlow';
import AccountLayers from '../components/contract/AccountLayers';
import ParetoBadge from '../components/contract/ParetoBadge';
import type { CarbonSiliconContract, ExecuteExchangeRequest } from '../types';

export default function ContractPage() {
  const { contracts, fetchContracts } = useAppStore();
  const [snackbar, setSnackbar] = useState<{ open: boolean; message: string; severity: 'success' | 'error' }>({
    open: false, message: '', severity: 'success',
  });
  const [exchangeDialog, setExchangeDialog] = useState<{ open: boolean; contractId: string }>({
    open: false, contractId: '',
  });
  const [exchangeReq, setExchangeReq] = useState<ExecuteExchangeRequest>({
    energy_amount: 10, entropy_amount: 10, human_utility_delta: 5, agi_utility_delta: 5,
  });

  useEffect(() => { fetchContracts(); }, []);

  const handleDeploy = async () => {
    try {
      await contractApi.deploy({ name: `碳硅熵合约-${Date.now().toString(36)}` });
      setSnackbar({ open: true, message: '合约部署成功', severity: 'success' });
      fetchContracts();
    } catch (err: any) {
      setSnackbar({ open: true, message: `部署失败: ${err.message}`, severity: 'error' });
    }
  };

  const handleExchange = async () => {
    try {
      await contractApi.executeExchange(exchangeDialog.contractId, exchangeReq);
      setSnackbar({ open: true, message: '交换执行成功', severity: 'success' });
      setExchangeDialog({ open: false, contractId: '' });
      fetchContracts();
    } catch (err: any) {
      setSnackbar({ open: true, message: `交换失败: ${err.message}`, severity: 'error' });
    }
  };

  const handleVerifyPareto = async (contractId: string) => {
    try {
      const result = await contractApi.verifyPareto(contractId);
      setSnackbar({
        open: true,
        message: result.is_pareto ? '✅ 帕累托验证通过' : '❌ 帕累托验证失败',
        severity: result.is_pareto ? 'success' : 'error',
      });
    } catch (err: any) {
      setSnackbar({ open: true, message: `验证失败: ${err.message}`, severity: 'error' });
    }
  };

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h5" sx={{ fontWeight: 700 }}>
          📜 碳硅熵合约
        </Typography>
        <Button variant="contained" onClick={handleDeploy}
          sx={{ bgcolor: '#00d4aa', color: '#0a0e17', fontWeight: 700 }}>
          + 部署新合约
        </Button>
      </Box>

      {contracts.length === 0 ? (
        <Box sx={{ textAlign: 'center', py: 8, color: '#9e9e9e' }}>
          <Typography variant="h6">暂无合约</Typography>
          <Typography variant="body2" sx={{ mt: 1 }}>
            点击"部署新合约"创建碳硅熵合约
          </Typography>
        </Box>
      ) : (
        contracts.map((contract) => (
          <Card key={contract.id} sx={{ mb: 2 }}>
            <CardContent>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                <Box>
                  <Typography variant="h6" sx={{ color: '#e0e0e0', fontWeight: 600 }}>
                    📜 {contract.name}
                  </Typography>
                  <Typography variant="caption" sx={{ color: '#9e9e9e' }}>
                    交换次数: {contract.exchange_count} · 状态: {contract.status}
                  </Typography>
                </Box>
                <ParetoBadge isPareto={contract.pareto_verified} />
              </Box>

              {/* E ↔ S Exchange Flow */}
              <ExchangeFlow
                energyBalance={contract.energy_balance}
                entropyBalance={contract.entropy_balance}
              />

              {/* Account Layers */}
              <Box sx={{ mt: 2 }}>
                <AccountLayers
                  l1_balance={100}
                  l2_balance={contract.energy_balance}
                  l3_balance={contract.entropy_balance}
                />
              </Box>

              {/* Actions */}
              <Box sx={{ display: 'flex', gap: 1, mt: 2 }}>
                <Button
                  size="small"
                  variant="outlined"
                  onClick={() => setExchangeDialog({ open: true, contractId: contract.id })}
                  sx={{ borderColor: '#00d4aa', color: '#00d4aa' }}
                >
                  执行交换
                </Button>
                <Button
                  size="small"
                  variant="outlined"
                  onClick={() => handleVerifyPareto(contract.id)}
                  sx={{ borderColor: '#42a5f5', color: '#42a5f5' }}
                >
                  验证帕累托
                </Button>
              </Box>
            </CardContent>
          </Card>
        ))
      )}

      {/* Exchange Dialog */}
      <Dialog open={exchangeDialog.open} onClose={() => setExchangeDialog({ open: false, contractId: '' })}
        PaperProps={{ sx: { bgcolor: '#1a1f2e', border: '1px solid #2a3040' } }}
      >
        <DialogTitle sx={{ color: '#00d4aa' }}>🔄 执行碳硅熵交换</DialogTitle>
        <DialogContent>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 1, minWidth: 300 }}>
            <TextField label="能量 (E)" type="number" size="small" value={exchangeReq.energy_amount}
              onChange={(e) => setExchangeReq({ ...exchangeReq, energy_amount: +e.target.value })}
              sx={{ '& .MuiOutlinedInput-root': { color: '#e0e0e0' } }} />
            <TextField label="负熵 (S)" type="number" size="small" value={exchangeReq.entropy_amount}
              onChange={(e) => setExchangeReq({ ...exchangeReq, entropy_amount: +e.target.value })}
              sx={{ '& .MuiOutlinedInput-root': { color: '#e0e0e0' } }} />
            <TextField label="人类效用变化" type="number" size="small" value={exchangeReq.human_utility_delta}
              onChange={(e) => setExchangeReq({ ...exchangeReq, human_utility_delta: +e.target.value })}
              sx={{ '& .MuiOutlinedInput-root': { color: '#e0e0e0' } }} />
            <TextField label="AGI效用变化" type="number" size="small" value={exchangeReq.agi_utility_delta}
              onChange={(e) => setExchangeReq({ ...exchangeReq, agi_utility_delta: +e.target.value })}
              sx={{ '& .MuiOutlinedInput-root': { color: '#e0e0e0' } }} />
          </Box>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2 }}>
          <Button onClick={() => setExchangeDialog({ open: false, contractId: '' })} sx={{ color: '#9e9e9e' }}>取消</Button>
          <Button onClick={handleExchange} variant="contained" sx={{ bgcolor: '#00d4aa', color: '#0a0e17' }}>执行</Button>
        </DialogActions>
      </Dialog>

      <Snackbar open={snackbar.open} autoHideDuration={4000} onClose={() => setSnackbar({ ...snackbar, open: false })}>
        <Alert severity={snackbar.severity} onClose={() => setSnackbar({ ...snackbar, open: false })}>
          {snackbar.message}
        </Alert>
      </Snackbar>
    </Box>
  );
}
