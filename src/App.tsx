import { Routes, Route, Navigate } from 'react-router-dom';
import MainLayout from './layouts/MainLayout';
import DashboardPage from './pages/DashboardPage';
import TimelockPage from './pages/TimelockPage';
import ContractPage from './pages/ContractPage';
import SandboxPage from './pages/SandboxPage';

/** Root component with route configuration */
function App(): React.ReactElement {
  return (
    <Routes>
      <Route path="/" element={<MainLayout />}>
        <Route index element={<DashboardPage />} />
        <Route path="timelock" element={<TimelockPage />} />
        <Route path="contract" element={<ContractPage />} />
        <Route path="sandbox" element={<SandboxPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}

export default App;
