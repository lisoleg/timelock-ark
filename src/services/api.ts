import axios from 'axios';
import type {
  ApiResponse,
  TimeLockChain,
  CarbonSiliconContract,
  SandboxInstance,
  IORequest,
  LayeredAccount,
  GovernanceEvent,
  DashboardStats,
  DashboardTimeline,
  DashboardAlert,
  CreateChainRequest,
  ExecuteExchangeRequest,
  CreateSandboxRequest,
  SubmitIORequest,
} from '../types';

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
});

// Helper to unwrap API response
function unwrap<T>(response: { data: ApiResponse<T> }): T {
  const { code, data, message } = response.data;
  if (code !== 200) throw new Error(message || 'API Error');
  return data;
}

// ─── Time Lock Chain ───
export const timelockApi = {
  createChain: (req: CreateChainRequest) =>
    api.post('/timelock/chains', req).then(unwrap<TimeLockChain>),

  getChains: () =>
    api.get('/timelock/chains').then(unwrap<TimeLockChain[]>),

  getChain: (id: string) =>
    api.get(`/timelock/chains/${id}`).then(unwrap<TimeLockChain>),

  decryptLayer: (chainId: string, layerIndex: number) =>
    api.post(`/timelock/chains/${chainId}/decrypt/${layerIndex}`).then(unwrap<LockLayer>),

  verifyIntegrity: (chainId: string) =>
    api.post(`/timelock/chains/${chainId}/verify`).then(unwrap<{ valid: boolean }>),

  getProof: (chainId: string, layerIndex: number) =>
    api.get(`/timelock/chains/${chainId}/proof/${layerIndex}`).then(unwrap<{ proof: string }>),
};

// ─── Carbon-Silicon Entropy Contract ───
export const contractApi = {
  deploy: (data: { name: string; human_party?: string; agi_party?: string }) =>
    api.post('/contract/deploy', data).then(unwrap<CarbonSiliconContract>),

  getContracts: () =>
    api.get('/contract/contracts').then(unwrap<CarbonSiliconContract[]>),

  getContract: (id: string) =>
    api.get(`/contract/contracts/${id}`).then(unwrap<CarbonSiliconContract>),

  executeExchange: (contractId: string, req: ExecuteExchangeRequest) =>
    api.post(`/contract/contracts/${contractId}/exchange`, req).then(unwrap<CarbonSiliconContract>),

  verifyPareto: (contractId: string) =>
    api.post(`/contract/contracts/${contractId}/verify-pareto`).then(unwrap<{ is_pareto: boolean }]),
};

// ─── Sandbox ───
export const sandboxApi = {
  createInstance: (req: CreateSandboxRequest) =>
    api.post('/sandbox/instances', req).then(unwrap<SandboxInstance>),

  getInstances: () =>
    api.get('/sandbox/instances').then(unwrap<SandboxInstance[]>),

  getInstance: (id: string) =>
    api.get(`/sandbox/instances/${id}`).then(unwrap<SandboxInstance>),

  submitIORequest: (instanceId: string, req: SubmitIORequest) =>
    api.post(`/sandbox/instances/${instanceId}/io-request`, req).then(unwrap<IORequest>),

  getIORequests: (instanceId: string) =>
    api.get(`/sandbox/instances/${instanceId}/io-requests`).then(unwrap<IORequest[]>),

  shutdown: (instanceId: string) =>
    api.post(`/sandbox/instances/${instanceId}/shutdown`).then(unwrap<{ status: string }>),
};

// ─── Governance ───
export const governanceApi = {
  veto: (data: { target: string; reason: string }) =>
    api.post('/governance/veto', data).then(unwrap<{ veto_id: string }>),

  batchVeto: (data: { targets: string[]; reason: string }) =>
    api.post('/governance/batch-veto', data).then(unwrap<{ veto_ids: string[] }>),

  evaluatePhi: (data: { agi_id: string }) =>
    api.post('/governance/evaluate-phi', data).then(unwrap<{ phi_score: number; level: number }>),

  metacognitiveTest: (data: { agi_id: string }) =>
    api.post('/governance/metacognitive-test', data).then(unwrap<{ passed: boolean }>),

  approveIO: (data: { request_id: string; approved: boolean }) =>
    api.post('/governance/approve-io', data).then(unwrap<IORequest>),
};

// ─── Account ───
export const accountApi = {
  getAccount: (id: string) =>
    api.get(`/account/accounts/${id}`).then(unwrap<LayeredAccount>),

  deposit: (id: string, data: { layer: string; amount: number }) =>
    api.post(`/account/accounts/${id}/deposit`, data).then(unwrap<LayeredAccount>),

  withdraw: (id: string, data: { layer: string; amount: number }) =>
    api.post(`/account/accounts/${id}/withdraw`, data).then(unwrap<LayeredAccount>),

  transfer: (id: string, data: { from_layer: string; to_layer: string; amount: number }) =>
    api.post(`/account/accounts/${id}/transfer`, data).then(unwrap<LayeredAccount>),
};

// ─── Dashboard ───
export const dashboardApi = {
  getStats: () =>
    api.get('/dashboard/stats').then(unwrap<DashboardStats>),

  getTimeline: () =>
    api.get('/dashboard/timeline').then(unwrap<DashboardTimeline[]>),

  getEvents: () =>
    api.get('/dashboard/events').then(unwrap<GovernanceEvent[]>),

  getAlerts: () =>
    api.get('/dashboard/alerts').then(unwrap<DashboardAlert[]>),
};

// Fix: import LockLayer type
import type { LockLayer } from '../types';

export default api;
