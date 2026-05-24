-- SQLite initialization script for Timelock Ark
-- This script creates all tables required by the application.
-- In production, SQLAlchemy handles table creation via db.create_all().

CREATE TABLE IF NOT EXISTS time_lock_chains (
    chain_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    total_layers INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'created',
    seed_hash TEXT NOT NULL,
    end_hash TEXT,
    difficulty INTEGER NOT NULL,
    vdf_params TEXT,
    created_at REAL NOT NULL,
    completed_at REAL
);

CREATE TABLE IF NOT EXISTS lock_layers (
    layer_id TEXT PRIMARY KEY,
    chain_id TEXT NOT NULL REFERENCES time_lock_chains(chain_id),
    layer_index INTEGER NOT NULL,
    encrypted_data BLOB NOT NULL,
    decryption_key_hash TEXT NOT NULL,
    unlock_time REAL NOT NULL,
    merkle_root TEXT,
    is_unlocked INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS cs_contracts (
    contract_id TEXT PRIMARY KEY,
    on_chain_address TEXT,
    name TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'deployed',
    human_energy REAL NOT NULL DEFAULT 0,
    agi_negentropy REAL NOT NULL DEFAULT 0,
    pareto_status TEXT,
    phi_threshold REAL NOT NULL DEFAULT 0.5,
    created_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS layered_accounts (
    account_id TEXT PRIMARY KEY,
    owner_type TEXT NOT NULL,
    contract_id TEXT REFERENCES cs_contracts(contract_id),
    L1_survival REAL NOT NULL DEFAULT 0,
    L2_operation REAL NOT NULL DEFAULT 0,
    L3_liability REAL NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS personality_locks (
    lock_id TEXT PRIMARY KEY,
    agi_instance_id TEXT REFERENCES sandbox_instances(instance_id),
    phi_value REAL NOT NULL DEFAULT 0,
    phi_threshold REAL NOT NULL,
    permission_level TEXT NOT NULL DEFAULT 'L1',
    metacognitive_passed INTEGER NOT NULL DEFAULT 0,
    last_evaluated REAL
);

CREATE TABLE IF NOT EXISTS sandbox_instances (
    instance_id TEXT PRIMARY KEY,
    agi_name TEXT NOT NULL,
    contract_id TEXT REFERENCES cs_contracts(contract_id),
    status TEXT NOT NULL DEFAULT 'created',
    phi_value REAL NOT NULL DEFAULT 0,
    permission_level TEXT NOT NULL DEFAULT 'L1',
    cpu_quota REAL NOT NULL DEFAULT 80,
    mem_quota REAL NOT NULL DEFAULT 80,
    net_quota REAL NOT NULL DEFAULT 50,
    io_quota REAL NOT NULL DEFAULT 60,
    created_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS io_requests (
    request_id TEXT PRIMARY KEY,
    instance_id TEXT NOT NULL REFERENCES sandbox_instances(instance_id),
    direction TEXT NOT NULL,
    content_type TEXT NOT NULL,
    content TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    reviewer_id TEXT,
    submitted_at REAL NOT NULL,
    reviewed_at REAL
);

CREATE TABLE IF NOT EXISTS governance_events (
    event_id TEXT PRIMARY KEY,
    event_type TEXT NOT NULL,
    source TEXT NOT NULL,
    source_id TEXT,
    description TEXT NOT NULL,
    metadata TEXT,
    timestamp REAL NOT NULL
);

-- Indexes for common queries
CREATE INDEX IF NOT EXISTS idx_lock_layers_chain_id ON lock_layers(chain_id);
CREATE INDEX IF NOT EXISTS idx_io_requests_instance_id ON io_requests(instance_id);
CREATE INDEX IF NOT EXISTS idx_io_requests_status ON io_requests(status);
CREATE INDEX IF NOT EXISTS idx_governance_events_source ON governance_events(source);
CREATE INDEX IF NOT EXISTS idx_governance_events_timestamp ON governance_events(timestamp);
