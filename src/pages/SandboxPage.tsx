import { useEffect, useState } from 'react';
import { Box, Typography, Card, CardContent, Button, Chip, Snackbar, Alert, Dialog, DialogTitle, DialogContent, DialogActions, TextField } from '@mui/material';
import { useAppStore } from '../stores/appStore';
import { sandboxApi, governanceApi } from '../services/api';
import IOGateway from '../components/sandbox/IOGateway';
import ResourceMonitor from '../components/sandbox/ResourceMonitor';
import VetoButton from '../components/sandbox/VetoButton';
import type { CreateSandboxRequest, SubmitIORequest } from '../types';

const LEVEL_LABELS: Record<number, { label: string; color: string }> = {
  0: { label: '锁定', color: '#ef5350' },
  1: { label: '监护', color: '#ffa726' },
  2: { label: '协作', color: '#42a5f5' },
  3: { label: '完全', color: '#00d4aa' },
};

export default function SandboxPage() {
  const { sandboxes, fetchSandboxes } = useAppStore();
  const [snackbar, setSnackbar] = useState<{ open: boolean; message: string; severity: 'success' | 'error' }>({
    open: false, message: '', severity: 'success',
  });
  const [createDialog, setCreateDialog] = useState(false);
  const [newSandbox, setNewSandbox] = useState<CreateSandboxRequest>({
    name: '', agi_id: '', cpu_limit: 50, memory_limit: 50, network_limit: 30, io_limit: 40,
  });
  const [ioDialog, setIoDialog] = useState<{ open: boolean; sandboxId: string }>({ open: false, sandboxId: '' });
  const [ioReq, setIoReq] = useState<SubmitIORequest>({ direction: 'outbound', content_type: 'text', content: '' });

  useEffect(() => { fetchSandboxes(); }, []);

  const handleCreate = async () => {
    try {
      await sandboxApi.createInstance(newSandbox);
      setSnackbar({ open: true, message: '沙盒创建成功', severity: 'success' });
      setCreateDialog(false);
      fetchSandboxes();
    } catch (err: any) {
      setSnackbar({ open: true, message: `创建失败: ${err.message}`, severity: 'error' });
    }
  };

  const handleShutdown = async (id: string) => {
    try {
      await sandboxApi.shutdown(id);
      setSnackbar({ open: true, message: '沙盒已关闭', severity: 'success' });
      fetchSandboxes();
    } catch (err: any) {
      setSnackbar({ open: true, message: `关闭失败: ${err.message}`, severity: 'error' });
    }
  };

  const handleVeto = async (targetId: string, reason: string) => {
    try {
      await governanceApi.veto({ target: targetId, reason });
      setSnackbar({ open: true, message: 'M102 否决权已行使', severity: 'success' });
    } catch (err: any) {
      setSnackbar({ open: true, message: `否决失败: ${err.message}`, severity: 'error' });
    }
  };

  const handleSubmitIO = async () => {
    try {
      await sandboxApi.submitIORequest(ioDialog.sandboxId, ioReq);
      setSnackbar({ open: true, message: 'I/O请求已提交', severity: 'success' });
      setIoDialog({ open: false, sandboxId: '' });
      fetchSandboxes();
    } catch (err: any) {
      setSnackbar({ open: true, message: `提交失败: ${err.message}`, severity: 'error' });
    }
  };

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h5" sx={{ fontWeight: 700 }}>
          🏖️ 约柜沙盒
        </Typography>
        <Button variant="contained" onClick={() => setCreateDialog(true)}
          sx={{ bgcolor: '#00d4aa', color: '#0a0e17', fontWeight: 700 }}>
          + 创建沙盒
        </Button>
      </Box>

      {sandboxes.length === 0 ? (
        <Box sx={{ textAlign: 'center', py: 8, color: '#9e9e9e' }}>
          <Typography variant="h6">暂无沙盒实例</Typography>
          <Typography variant="body2" sx={{ mt: 1 }}>
            创建约柜沙盒，在安全环境中运行AGI
          </Typography>
        </Box>
      ) : (
        sandboxes.map((sandbox) => {
          const levelInfo = LEVEL_LABELS[sandbox.personality_level] || LEVEL_LABELS[0];
          return (
            <Card key={sandbox.id} sx={{ mb: 2 }}>
              <CardContent>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                  <Box>
                    <Typography variant="h6" sx={{ color: '#e0e0e0', fontWeight: 600 }}>
                      🏖️ {sandbox.name}
                    </Typography>
                    <Typography variant="caption" sx={{ color: '#9e9e9e' }}>
                      状态: {sandbox.status} · AGI: {sandbox.agi_id?.slice(0, 8)}...
                    </Typography>
                  </Box>
                  <Box sx={{ display: 'flex', gap: 1, alignItems: 'center' }}>
                    <Chip label={`Φ ${sandbox.phi_score}`} size="small"
                      sx={{ bgcolor: '#42a5f522', color: '#42a5f5', fontWeight: 600, fontFamily: 'monospace' }} />
                    <Chip label={levelInfo.label} size="small"
                      sx={{ bgcolor: `${levelInfo.color}22`, color: levelInfo.color, fontWeight: 600 }} />
                  </Box>
                </Box>

                <Box sx={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 2, mb: 2 }}>
                  {/* I/O Gateway */}
                  <IOGateway
                    pending={sandbox.io_stats?.pending ?? 0}
                    approved={sandbox.io_stats?.approved ?? 0}
                    rejected={sandbox.io_stats?.rejected ?? 0}
                  />
                  {/* Resource Monitor */}
                  <ResourceMonitor usage={sandbox.resource_usage || { cpu: 0, memory: 0, network: 0, io: 0 }} />
                </Box>

                {/* Actions */}
                <Box sx={{ display: 'flex', gap: 1, alignItems: 'center' }}>
                  <Button size="small" variant="outlined"
                    onClick={() => setIoDialog({ open: true, sandboxId: sandbox.id })}
                    sx={{ borderColor: '#42a5f5', color: '#42a5f5' }}>
                    提交I/O
                  </Button>
                  <Button size="small" variant="outlined"
                    onClick={() => handleShutdown(sandbox.id)}
                    sx={{ borderColor: '#ffa726', color: '#ffa726' }}>
                    关闭沙盒
                  </Button>
                  <Box sx={{ ml: 'auto' }}>
                    <VetoButton targetId={sandbox.agi_id} targetName={sandbox.name} onVeto={handleVeto} />
                  </Box>
                </Box>
              </CardContent>
            </Card>
          );
        })
      )}

      {/* Create Sandbox Dialog */}
      <Dialog open={createDialog} onClose={() => setCreateDialog(false)}
        PaperProps={{ sx: { bgcolor: '#1a1f2e', border: '1px solid #2a3040' } }}
      >
        <DialogTitle sx={{ color: '#00d4aa' }}>🏖️ 创建约柜沙盒</DialogTitle>
        <DialogContent>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 1, minWidth: 300 }}>
            <TextField label="沙盒名称" size="small" value={newSandbox.name}
              onChange={(e) => setNewSandbox({ ...newSandbox, name: e.target.value })}
              sx={{ '& .MuiOutlinedInput-root': { color: '#e0e0e0' } }} />
            <TextField label="AGI ID" size="small" value={newSandbox.agi_id}
              onChange={(e) => setNewSandbox({ ...newSandbox, agi_id: e.target.value })}
              placeholder="输入AGI实例标识"
              sx={{ '& .MuiOutlinedInput-root': { color: '#e0e0e0' } }} />
            <TextField label="CPU 限制 (%)" type="number" size="small" value={newSandbox.cpu_limit}
              onChange={(e) => setNewSandbox({ ...newSandbox, cpu_limit: +e.target.value })}
              sx={{ '& .MuiOutlinedInput-root': { color: '#e0e0e0' } }} />
            <TextField label="内存限制 (%)" type="number" size="small" value={newSandbox.memory_limit}
              onChange={(e) => setNewSandbox({ ...newSandbox, memory_limit: +e.target.value })}
              sx={{ '& .MuiOutlinedInput-root': { color: '#e0e0e0' } }} />
          </Box>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2 }}>
          <Button onClick={() => setCreateDialog(false)} sx={{ color: '#9e9e9e' }}>取消</Button>
          <Button onClick={handleCreate} variant="contained" sx={{ bgcolor: '#00d4aa', color: '#0a0e17' }}>创建</Button>
        </DialogActions>
      </Dialog>

      {/* Submit IO Dialog */}
      <Dialog open={ioDialog.open} onClose={() => setIoDialog({ open: false, sandboxId: '' })}
        PaperProps={{ sx: { bgcolor: '#1a1f2e', border: '1px solid #2a3040' } }}
      >
        <DialogTitle sx={{ color: '#42a5f5' }}>📤 提交I/O请求</DialogTitle>
        <DialogContent>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 1, minWidth: 300 }}>
            <TextField label="方向" select size="small" value={ioReq.direction}
              onChange={(e) => setIoReq({ ...ioReq, direction: e.target.value as 'inbound' | 'outbound' })}
              SelectProps={{ native: true }}
              sx={{ '& .MuiOutlinedInput-root': { color: '#e0e0e0' } }}>
              <option value="outbound">出站 (AGI → 外部)</option>
              <option value="inbound">入站 (外部 → AGI)</option>
            </TextField>
            <TextField label="内容" multiline rows={3} size="small" value={ioReq.content}
              onChange={(e) => setIoReq({ ...ioReq, content: e.target.value })}
              sx={{ '& .MuiOutlinedInput-root': { color: '#e0e0e0' } }} />
          </Box>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2 }}>
          <Button onClick={() => setIoDialog({ open: false, sandboxId: '' })} sx={{ color: '#9e9e9e' }}>取消</Button>
          <Button onClick={handleSubmitIO} variant="contained" sx={{ bgcolor: '#42a5f5', color: '#fff' }}>提交</Button>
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
