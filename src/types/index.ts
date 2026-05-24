/** TypeScript type definitions for the Timelock Ark system */

// ─── API Response ───
export interface ApiResponse<T> {
  code: number;
  data: T;
  message: string;
}

// ─── Time Lock Chain ───
export interface LockLayer {
  id: string;
  chain_id: string;
  layer_index: number;
  unlock_time: number;
  key_hash: string;
  ciphertext_hash: string;
  is_decrypted: boolean;
  decrypted_at: number | null;
  merkle_proof: string | null;
}

export interface TimeLockChain {
  id: string;
  name: string;
  description: string;
  total_layers: number;
  decrypted_layers: number;
  seed_hash: string;
  end_hash: string;
  difficulty: number;
  status: 'creating' | 'active' | 'partially_decrypted' | 'fully_decrypted';
  vdf_params: string;
  created_at: number;
  layers: LockLayer[];
}

// ─── Carbon-Silicon Entropy Contract ───
export interface CarbonSiliconContract {
  id: string;
  name: string;
  human_party: string;
  agi_party: string;
  human_utility: number;
  agi_utility: number;
  energy_balance: number;
  entropy_balance: number;
  exchange_count: number;
  pareto_verified: boolean;
  status: 'active' | 'suspended' | 'completed';
  blockchain_address: string | null;
  created_at: number;
  account_id: string;
  personality_lock_id: string | null;
}

export interface ExchangeRecord {
  id: string;
  contract_id: string;
  energy_amount: number;
  entropy_amount: number;
  human_utility_delta: number;
  agi_utility_delta: number;
  is_pareto_improvement: boolean;
  timestamp: number;
}

// ─── Layered Account ───
export interface LayeredAccount {
  id: string;
  owner_type: 'carbon' | 'silicon';
  l1_balance: number;   // Core/Survival (inalienable)
  l2_balance: number;   // Operations (disposable)
  l3_balance: number;   // Liability (settlement)
  l4_enabled: boolean;  // Metacognitive signature
  created_at: number;
}

// ─── Personality Lock ───
export interface PersonalityLock {
  id: string;
  agi_id: string;
  phi_score: number;
  phi_threshold: number;
  metacognitive_passed: boolean;
  level: 0 | 1 | 2 | 3;  // locked/guardian/collaborative/full
  created_at: number;
}

// ─── Sandbox ───
export interface SandboxInstance {
  id: string;
  name: string;
  agi_id: string;
  status: 'initializing' | 'running' | 'paused' | 'shutdown';
  phi_score: number;
  personality_level: number;
  resource_limits: ResourceLimits;
  resource_usage: ResourceUsage;
  io_stats: IOStats;
  created_at: number;
  personality_lock_id: string | null;
}

export interface ResourceLimits {
  cpu_max: number;
  memory_max: number;
  network_max: number;
  io_max: number;
}

export interface ResourceUsage {
  cpu: number;
  memory: number;
  network: number;
  io: number;
}

export interface IOStats {
  pending: number;
  approved: number;
  rejected: number;
}

export interface IORequest {
  id: string;
  sandbox_id: string;
  direction: 'inbound' | 'outbound';
  content_type: string;
  content_hash: string;
  status: 'pending' | 'approved' | 'rejected';
  reviewer: string | null;
  reviewed_at: number | null;
  created_at: number;
}

// ─── Governance Events ───
export interface GovernanceEvent {
  id: string;
  event_type: 'exchange' | 'veto' | 'phi_evaluation' | 'metacognitive' | 'lock_upgrade' | 'sandbox' | 'account';
  description: string;
  actor: string;
  target: string | null;
  metadata: Record<string, unknown>;
  timestamp: number;
}

// ─── Dashboard ───
export interface DashboardStats {
  total_chains: number;
  unlocked_layers: number;
  total_layers: number;
  active_contracts: number;
  active_sandboxes: number;
  pending_io_requests: number;
  active_vetoes: number;
}

export interface DashboardTimeline {
  id: string;
  label: string;
  time: number;
  status: 'completed' | 'in_progress' | 'pending';
  type: string;
}

export interface DashboardAlert {
  id: string;
  level: 'info' | 'warning' | 'error' | 'critical';
  message: string;
  timestamp: number;
}

// ─── Create Chain Request ───
export interface CreateChainRequest {
  name: string;
  description?: string;
  total_layers: number;
  layer_unlock_times: number[];
  plaintext: string;
}

// ─── Execute Exchange Request ───
export interface ExecuteExchangeRequest {
  energy_amount: number;
  entropy_amount: number;
  human_utility_delta: number;
  agi_utility_delta: number;
}

// ─── Create Sandbox Request ───
export interface CreateSandboxRequest {
  name: string;
  agi_id: string;
  cpu_limit: number;
  memory_limit: number;
  network_limit: number;
  io_limit: number;
}

// ─── Submit IO Request ───
export interface SubmitIORequest {
  direction: 'inbound' | 'outbound';
  content_type: string;
  content: string;
}
