import { create } from 'zustand';
import type {
  TimeLockChain,
  CarbonSiliconContract,
  SandboxInstance,
  GovernanceEvent,
  DashboardStats,
  DashboardAlert,
} from '../types';
import { timelockApi, contractApi, sandboxApi, dashboardApi } from '../services/api';

interface AppState {
  // Data
  chains: TimeLockChain[];
  contracts: CarbonSiliconContract[];
  sandboxes: SandboxInstance[];
  events: GovernanceEvent[];
  stats: DashboardStats | null;
  alerts: DashboardAlert[];

  // Loading states
  chainsLoading: boolean;
  contractsLoading: boolean;
  sandboxesLoading: boolean;
  eventsLoading: boolean;

  // Fetch methods
  fetchChains: () => Promise<void>;
  fetchContracts: () => Promise<void>;
  fetchSandboxes: () => Promise<void>;
  fetchEvents: () => Promise<void>;
  fetchStats: () => Promise<void>;
  fetchAlerts: () => Promise<void>;
  fetchAll: () => Promise<void>;
}

export const useAppStore = create<AppState>((set) => ({
  // Initial data
  chains: [],
  contracts: [],
  sandboxes: [],
  events: [],
  stats: null,
  alerts: [],

  // Initial loading states
  chainsLoading: false,
  contractsLoading: false,
  sandboxesLoading: false,
  eventsLoading: false,

  fetchChains: async () => {
    set({ chainsLoading: true });
    try {
      const chains = await timelockApi.getChains();
      set({ chains });
    } catch (err) {
      console.error('Failed to fetch chains:', err);
    } finally {
      set({ chainsLoading: false });
    }
  },

  fetchContracts: async () => {
    set({ contractsLoading: true });
    try {
      const contracts = await contractApi.getContracts();
      set({ contracts });
    } catch (err) {
      console.error('Failed to fetch contracts:', err);
    } finally {
      set({ contractsLoading: false });
    }
  },

  fetchSandboxes: async () => {
    set({ sandboxesLoading: true });
    try {
      const sandboxes = await sandboxApi.getInstances();
      set({ sandboxes });
    } catch (err) {
      console.error('Failed to fetch sandboxes:', err);
    } finally {
      set({ sandboxesLoading: false });
    }
  },

  fetchEvents: async () => {
    set({ eventsLoading: true });
    try {
      const events = await dashboardApi.getEvents();
      set({ events });
    } catch (err) {
      console.error('Failed to fetch events:', err);
    } finally {
      set({ eventsLoading: false });
    }
  },

  fetchStats: async () => {
    try {
      const stats = await dashboardApi.getStats();
      set({ stats });
    } catch (err) {
      console.error('Failed to fetch stats:', err);
    }
  },

  fetchAlerts: async () => {
    try {
      const alerts = await dashboardApi.getAlerts();
      set({ alerts });
    } catch (err) {
      console.error('Failed to fetch alerts:', err);
    }
  },

  fetchAll: async () => {
    await Promise.allSettled([
      (async () => { set({ chainsLoading: true }); try { set({ chains: await timelockApi.getChains() }); } finally { set({ chainsLoading: false }); } })(),
      (async () => { set({ contractsLoading: true }); try { set({ contracts: await contractApi.getContracts() }); } finally { set({ contractsLoading: false }); } })(),
      (async () => { set({ sandboxesLoading: true }); try { set({ sandboxes: await sandboxApi.getInstances() }); } finally { set({ sandboxesLoading: false }); } })(),
      (async () => { set({ eventsLoading: true }); try { set({ events: await dashboardApi.getEvents() }); } finally { set({ eventsLoading: false }); } })(),
      (async () => { try { set({ stats: await dashboardApi.getStats() }); } catch { /* ignore */ } })(),
      (async () => { try { set({ alerts: await dashboardApi.getAlerts() }); } catch { /* ignore */ } })(),
    ]);
  },
}));
