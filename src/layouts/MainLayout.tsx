import { Box, Drawer, List, ListItemButton, ListItemIcon, ListItemText, AppBar, Toolbar, Typography, Avatar } from '@mui/material';
import { Outlet, useNavigate, useLocation } from 'react-router-dom';

const NAV_ITEMS = [
  { label: '总览', path: '/', icon: '📊' },
  { label: '时间锁', path: '/timelock', icon: '⛓️' },
  { label: '合约', path: '/contract', icon: '📜' },
  { label: '沙盒', path: '/sandbox', icon: '🏖️' },
];

const DRAWER_WIDTH = 240;

export default function MainLayout() {
  const navigate = useNavigate();
  const location = useLocation();

  return (
    <Box sx={{ display: 'flex', minHeight: '100vh', bgcolor: '#0a0e17' }}>
      {/* Sidebar */}
      <Drawer
        variant="permanent"
        sx={{
          width: DRAWER_WIDTH,
          flexShrink: 0,
          '& .MuiDrawer-paper': {
            width: DRAWER_WIDTH,
            boxSizing: 'border-box',
            bgcolor: '#111827',
            borderRight: '1px solid #2a3040',
          },
        }}
      >
        {/* Logo / Title */}
        <Box sx={{ p: 2, borderBottom: '1px solid #2a3040' }}>
          <Typography variant="h6" sx={{ color: '#00d4aa', fontWeight: 700, fontFamily: 'monospace' }}>
            ⛓️ Timelock Ark
          </Typography>
          <Typography variant="caption" sx={{ color: '#9e9e9e' }}>
            碳硅共生智能合约
          </Typography>
        </Box>

        {/* Navigation */}
        <List sx={{ mt: 1 }}>
          {NAV_ITEMS.map((item) => (
            <ListItemButton
              key={item.path}
              selected={location.pathname === item.path}
              onClick={() => navigate(item.path)}
              sx={{
                mx: 1,
                borderRadius: 2,
                mb: 0.5,
                '&.Mui-selected': {
                  bgcolor: 'rgba(0, 212, 170, 0.12)',
                  color: '#00d4aa',
                  '&:hover': { bgcolor: 'rgba(0, 212, 170, 0.18)' },
                },
              }}
            >
              <ListItemIcon sx={{ minWidth: 36, fontSize: '1.2rem' }}>{item.icon}</ListItemIcon>
              <ListItemText primary={item.label} />
            </ListItemButton>
          ))}
        </List>
      </Drawer>

      {/* Main content area */}
      <Box sx={{ flexGrow: 1, display: 'flex', flexDirection: 'column' }}>
        {/* Top bar */}
        <AppBar
          position="sticky"
          elevation={0}
          sx={{ bgcolor: '#111827', borderBottom: '1px solid #2a3040' }}
        >
          <Toolbar variant="dense">
            <Typography variant="body2" sx={{ flexGrow: 1, color: '#9e9e9e' }}>
              Timelock Ark — 基于计算难度的时间共识与渐进式信息披露
            </Typography>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <Typography variant="body2" sx={{ color: '#9e9e9e' }}>碳基守护者</Typography>
              <Avatar sx={{ width: 28, height: 28, bgcolor: '#00d4aa', fontSize: '0.8rem' }}>H</Avatar>
            </Box>
          </Toolbar>
        </AppBar>

        {/* Page content */}
        <Box sx={{ flexGrow: 1, p: 3, overflow: 'auto' }}>
          <Outlet />
        </Box>
      </Box>
    </Box>
  );
}
