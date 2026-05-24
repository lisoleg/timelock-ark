import { Card, CardContent, Typography, Box, Button, Chip } from '@mui/material';
import type { TimeLockChain } from '../../types';
import LayerProgress from './LayerProgress';

interface ChainCardProps {
  chain: TimeLockChain;
  onVerify: (id: string) => void;
  onDecrypt: (id: string, layer: number) => void;
}

const STATUS_COLORS: Record<string, string> = {
  creating: '#42a5f5',
  active: '#00d4aa',
  partially_decrypted: '#ffa726',
  fully_decrypted: '#00d4aa',
};

const STATUS_LABELS: Record<string, string> = {
  creating: '创建中',
  active: '活跃',
  partially_decrypted: '部分解密',
  fully_decrypted: '完全解密',
};

export default function ChainCard({ chain, onVerify, onDecrypt }: ChainCardProps) {
  const statusColor = STATUS_COLORS[chain.status] || '#9e9e9e';

  return (
    <Card sx={{ mb: 2 }}>
      <CardContent>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
          <Box>
            <Typography variant="h6" sx={{ color: '#e0e0e0', fontWeight: 600 }}>
              ⛓️ {chain.name}
            </Typography>
            <Typography variant="caption" sx={{ color: '#9e9e9e' }}>
              {chain.total_layers} 层 · 创建于 {new Date(chain.created_at * 1000).toLocaleDateString('zh-CN')}
            </Typography>
          </Box>
          <Chip
            label={STATUS_LABELS[chain.status] || chain.status}
            size="small"
            sx={{ bgcolor: `${statusColor}22`, color: statusColor, fontWeight: 600 }}
          />
        </Box>

        {/* Layer progress */}
        <Box sx={{ mb: 2 }}>
          {chain.layers?.map((layer) => (
            <LayerProgress
              key={layer.id}
              layerIndex={layer.layer_index}
              unlockTime={layer.unlock_time}
              isDecrypted={layer.is_decrypted}
              onDecrypt={() => onDecrypt(chain.id, layer.layer_index)}
            />
          ))}
        </Box>

        {/* Actions */}
        <Box sx={{ display: 'flex', gap: 1 }}>
          <Button
            size="small"
            variant="outlined"
            onClick={() => onVerify(chain.id)}
            sx={{ borderColor: '#00d4aa', color: '#00d4aa' }}
          >
            验证完整性
          </Button>
        </Box>

        {/* Hash info */}
        <Box sx={{ mt: 2, pt: 1, borderTop: '1px solid #2a3040' }}>
          <Typography variant="caption" sx={{ color: '#666', fontFamily: 'monospace' }}>
            Seed: {chain.seed_hash?.slice(0, 16)}... | End: {chain.end_hash?.slice(0, 16)}...
          </Typography>
        </Box>
      </CardContent>
    </Card>
  );
}
