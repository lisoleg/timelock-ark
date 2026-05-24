# 系统架构设计：时间锁链 + 人机约柜（Timelock Ark）

> 架构师：高见远（Gao） | 版本：v1.0 | 日期：2026-05-24

---

## 目录

1. [实现方案与框架选型](#1-实现方案与框架选型)
2. [文件列表及相对路径](#2-文件列表及相对路径)
3. [数据结构与接口（类图）](#3-数据结构与接口类图)
4. [程序调用流程（时序图）](#4-程序调用流程时序图)
5. [依赖包列表](#5-依赖包列表)
6. [任务列表](#6-任务列表)
7. [共享知识（跨文件约定）](#7-共享知识跨文件约定)
8. [待明确事项](#8-待明确事项)

---

## 1. 实现方案与框架选型

### 1.1 核心技术挑战

| 挑战 | 难度 | 应对方案 |
|------|------|----------|
| VDF/哈希链的时间锁实现 | 高 | Wesolowski VDF + 迭代哈希链，Python实现核心算法，提供Merkle证明 |
| 多层AES-256-GCM渐进式加解密 | 高 | L层嵌套加密，每层密钥由VDF时间锁派生，支持逐层解密 |
| 碳硅熵合约的帕累托改进验证 | 中 | MVP用效用函数声明的模拟验证，预留ZKP接口 |
| 约柜沙盒的进程级隔离 | 中 | subprocess受限执行 + 资源配额(rlimit) + I/O审核网关 |
| 人格锁Φ值评估 | 中 | 简化评分函数（元认知测试+行为指标），预留IIT Φ接口 |
| Solidity合约与Flask后端交互 | 中 | Hardhat本地节点 + Web3.py交互，事件监听同步状态 |

### 1.2 后端架构（Flask蓝图划分）

```
Flask App
├── Blueprint: timelock     — 时间锁链引擎API
├── Blueprint: contract     — 碳硅熵合约API
├── Blueprint: sandbox      — 约柜沙盒API
├── Blueprint: governance   — 治理与否决权API
├── Blueprint: account      — 分层账户API
└── Blueprint: dashboard    — 仪表盘聚合API
```

**关键设计决策**：
- 使用Flask蓝图实现模块隔离，每个蓝图对应一个业务域
- SQLite作为主存储，SQLAlchemy ORM管理
- Web3.py连接Hardhat本地节点，与Solidity合约交互
- 密码学引擎作为独立Python模块，不依赖Flask

### 1.3 前端架构（React组件树）

```
App
├── Layout (Sidebar + TopBar + Content)
├── Pages
│   ├── DashboardPage          — 治理面板首页
│   ├── TimelockPage           — 时间锁链管理
│   ├── ContractPage           — 碳硅熵合约
│   └── SandboxPage            — 约柜沙盒
├── Components
│   ├── common/                — 通用组件
│   │   ├── StatCard           — 统计卡片
│   │   ├── Timeline           — 时间轴
│   │   ├── EventFeed          — 事件流
│   │   └── ProgressBar        — 进度条
│   ├── timelock/              — 时间锁专用组件
│   │   ├── ChainCard          — 锁链卡片
│   │   ├── LayerProgress      — 层级进度
│   │   └── CreateChainDialog  — 创建锁链对话框
│   ├── contract/              — 合约专用组件
│   │   ├── ExchangeFlow       — E↔S交换可视化
│   │   ├── AccountLayers      — 分层账户
│   │   └── ParetoBadge        — 帕累托验证标识
│   └── sandbox/               — 沙盒专用组件
│       ├── IOGateway          — I/O审核网关
│       ├── ResourceMonitor    — 资源监控
│       └── VetoButton         — 否决权按钮
└── Services
    ├── api.ts                 — Axios API封装
    └── websocket.ts           — 实时事件推送
```

### 1.4 智能合约架构（Solidity合约关系）

```
TimelockArk (主合约)
├── CarbonSiliconEntropy       — 碳硅熵合约（E↔S交换 + 帕累托验证）
├── LayeredAccount             — 分层账户（L1/L2/L3）
├── PersonalityLock            — 人格锁（Φ阈值 + 元认知状态）
├── HumanVeto                  — 人类否决权（M102）
└── TimeLockOracle             — 时间锁预言机（链上验证时间锁证明）
```

### 1.5 密码学模块架构

```
crypto/
├── vdf/                       — VDF引擎
│   ├── wesolowski.py          — Wesolowski VDF核心算法
│   └── proof.py               — VDF证明生成与验证
├── hashchain/                 — 哈希链引擎
│   ├── chain.py               — 迭代哈希链 H^N(seed)
│   └── merkle.py              — Merkle树证明
├── encryption/                — 多层加密引擎
│   ├── layered.py             — L层AES-256-GCM嵌套加密
│   └── key_derivation.py      — 基于VDF的密钥派生
└── utils/
    ├── hash.py                — 统一哈希接口（SHA-256/SHA-512）
    └── random.py              — 安全随机数生成
```

---

## 2. 文件列表及相对路径

### 2.1 项目根目录配置文件

| 文件路径 | 主要职责 |
|----------|----------|
| `package.json` | 前端依赖声明 + 脚本命令 |
| `vite.config.ts` | Vite构建配置（代理、别名） |
| `tailwind.config.ts` | Tailwind CSS配置 |
| `tsconfig.json` | TypeScript编译配置 |
| `index.html` | 前端入口HTML |
| `requirements.txt` | Python依赖声明 |
| `hardhat.config.ts` | Hardhat开发环境配置 |
| `.env.example` | 环境变量模板 |
| `.gitignore` | Git忽略规则 |

### 2.2 后端 Python

| 文件路径 | 主要职责 |
|----------|----------|
| `backend/app.py` | Flask应用入口，蓝图注册 |
| `backend/config.py` | 配置管理（数据库路径、Hardhat URL等） |
| `backend/extensions.py` | Flask扩展初始化（SQLAlchemy、CORS等） |
| `backend/models/__init__.py` | 模型包初始化 |
| `backend/models/timelock.py` | 时间锁链数据模型 |
| `backend/models/contract.py` | 碳硅熵合约数据模型 |
| `backend/models/sandbox.py` | 约柜沙盒数据模型 |
| `backend/models/account.py` | 分层账户数据模型 |
| `backend/models/event.py` | 治理事件日志模型 |
| `backend/api/__init__.py` | API包初始化 |
| `backend/api/timelock.py` | 时间锁链API蓝图 |
| `backend/api/contract.py` | 碳硅熵合约API蓝图 |
| `backend/api/sandbox.py` | 约柜沙盒API蓝图 |
| `backend/api/governance.py` | 治理与否决权API蓝图 |
| `backend/api/account.py` | 分层账户API蓝图 |
| `backend/api/dashboard.py` | 仪表盘聚合API蓝图 |
| `backend/services/__init__.py` | 服务包初始化 |
| `backend/services/timelock_service.py` | 时间锁链业务逻辑 |
| `backend/services/contract_service.py` | 碳硅熵合约业务逻辑 |
| `backend/services/sandbox_service.py` | 约柜沙盒业务逻辑 |
| `backend/services/veto_service.py` | 人类否决权业务逻辑 |
| `backend/services/blockchain_service.py` | 区块链交互服务（Web3.py） |
| `backend/services/event_service.py` | 事件日志服务 |

### 2.3 密码学引擎

| 文件路径 | 主要职责 |
|----------|----------|
| `crypto/__init__.py` | 密码学包初始化 |
| `crypto/vdf/__init__.py` | VDF包初始化 |
| `crypto/vdf/wesolowski.py` | Wesolowski VDF核心：Setup/Eval/Verify |
| `crypto/vdf/proof.py` | VDF证明生成与验证辅助 |
| `crypto/hashchain/__init__.py` | 哈希链包初始化 |
| `crypto/hashchain/chain.py` | 迭代哈希链生成与验证 |
| `crypto/hashchain/merkle.py` | Merkle树构建与证明 |
| `crypto/encryption/__init__.py` | 加密包初始化 |
| `crypto/encryption/layered.py` | L层AES-256-GCM嵌套加密/解密 |
| `crypto/encryption/key_derivation.py` | VDF密钥派生函数 |
| `crypto/utils/__init__.py` | 工具包初始化 |
| `crypto/utils/hash.py` | 统一哈希接口 |
| `crypto/utils/random.py` | 安全随机数生成 |

### 2.4 智能合约（Solidity）

| 文件路径 | 主要职责 |
|----------|----------|
| `contracts/CarbonSiliconEntropy.sol` | 碳硅熵合约：E↔S交换 + 帕累托验证 + 状态机 |
| `contracts/LayeredAccount.sol` | 分层账户：L1/L2/L3资产管理 |
| `contracts/PersonalityLock.sol` | 人格锁：Φ阈值 + 元认知状态 |
| `contracts/HumanVeto.sol` | 人类否决权：M102紧急否决 + 批量撤回 |
| `contracts/TimeLockOracle.sol` | 时间锁预言机：链上验证时间锁证明 |
| `contracts/TimelockArk.sol` | 主合约：聚合入口，管理子合约 |
| `contracts/mocks/MockVDF.sol` | VDF模拟合约（测试用） |
| `test/CarbonSiliconEntropy.test.ts` | 碳硅熵合约测试 |
| `test/LayeredAccount.test.ts` | 分层账户测试 |
| `test/HumanVeto.test.ts` | 否决权测试 |
| `test/TimelockArk.test.ts` | 集成测试 |
| `scripts/deploy.ts` | 合约部署脚本 |

### 2.5 前端（React + MUI + Tailwind）

| 文件路径 | 主要职责 |
|----------|----------|
| `src/main.tsx` | React应用入口 |
| `src/App.tsx` | 根组件 + 路由配置 |
| `src/theme.ts` | MUI主题配置 |
| `src/types/index.ts` | TypeScript类型定义 |
| `src/services/api.ts` | Axios API封装 |
| `src/services/websocket.ts` | WebSocket实时推送 |
| `src/stores/appStore.ts` | 全局状态管理（Zustand） |
| `src/layouts/MainLayout.tsx` | 主布局：侧边栏 + 顶栏 + 内容区 |
| `src/pages/DashboardPage.tsx` | 治理面板首页 |
| `src/pages/TimelockPage.tsx` | 时间锁链管理页 |
| `src/pages/ContractPage.tsx` | 碳硅熵合约页 |
| `src/pages/SandboxPage.tsx` | 约柜沙盒页 |
| `src/components/common/StatCard.tsx` | 统计卡片组件 |
| `src/components/common/Timeline.tsx` | 时间轴组件 |
| `src/components/common/EventFeed.tsx` | 事件流组件 |
| `src/components/common/ProgressBar.tsx` | 进度条组件 |
| `src/components/timelock/ChainCard.tsx` | 锁链卡片组件 |
| `src/components/timelock/LayerProgress.tsx` | 层级进度组件 |
| `src/components/timelock/CreateChainDialog.tsx` | 创建锁链对话框 |
| `src/components/contract/ExchangeFlow.tsx` | E↔S交换可视化 |
| `src/components/contract/AccountLayers.tsx` | 分层账户组件 |
| `src/components/contract/ParetoBadge.tsx` | 帕累托验证标识 |
| `src/components/sandbox/IOGateway.tsx` | I/O审核网关组件 |
| `src/components/sandbox/ResourceMonitor.tsx` | 资源监控组件 |
| `src/components/sandbox/VetoButton.tsx` | 否决权按钮组件 |

### 2.6 数据库与脚本

| 文件路径 | 主要职责 |
|----------|----------|
| `backend/db/init.sql` | SQLite初始化脚本 |
| `scripts/start.sh` | 一键启动脚本（Hardhat + Flask + Vite） |
| `scripts/setup.sh` | 环境初始化脚本 |

---

## 3. 数据结构与接口（类图）

### 3.1 类图

```mermaid
classDiagram
    direction TB

    class TimeLockChain {
        +str chain_id
        +str name
        +int total_layers
        +str status
        +str seed_hash
        +str end_hash
        +int difficulty
        +float created_at
        +float completed_at
        +create_chain(name, layers, params) TimeLockChain
        +get_layer(layer_index) LockLayer
        +verify_integrity() bool
        +try_decrypt(layer_index) DecryptResult
    }

    class LockLayer {
        +str layer_id
        +str chain_id
        +int layer_index
        +str encrypted_data
        +str decryption_key_hash
        +float unlock_time
        +str merkle_root
        +bool is_unlocked
        +decrypt(vdf_key) str
        +generate_proof() MerkleProof
        +check_unlockable() bool
    }

    class CarbonSiliconContract {
        +str contract_id
        +str on_chain_address
        +str status
        +float human_energy
        +float agi_negentropy
        +str pareto_status
        +float created_at
        +deploy(initial_params) CarbonSiliconContract
        +execute_exchange(E_delta, S_delta) ExchangeResult
        +verify_pareto() ParetoResult
        +get_state() ContractState
    }

    class LayeredAccount {
        +str account_id
        +str owner_type
        +float L1_survival
        +float L2_operation
        +float L3_liability
        +str contract_id
        +deposit(amount, layer) bool
        +withdraw(amount, layer) bool
        +transfer(from_layer, to_layer, amount) bool
        +get_balance() AccountBalance
    }

    class PersonalityLock {
        +str lock_id
        +str agi_instance_id
        +float phi_value
        +float phi_threshold
        +str permission_level
        +bool metacognitive_passed
        +float last_evaluated
        +evaluate_phi() PhiResult
        +run_metacognitive_test() TestResult
        +check_unlock() PermissionLevel
    }

    class SandboxInstance {
        +str instance_id
        +str agi_name
        +str status
        +float phi_value
        +str permission_level
        +dict resource_quota
        +dict resource_usage
        +str contract_id
        +create_instance(config) SandboxInstance
        +submit_io_request(request) IORequest
        +veto_output(request_id) VetoResult
        +batch_veto(request_ids) VetoResult
        +get_resource_usage() ResourceUsage
        +shutdown() bool
    }

    class IORequest {
        +str request_id
        +str instance_id
        +str direction
        +str content_type
        +str content
        +str status
        +float submitted_at
        +str reviewer_id
        +approve() bool
        +reject() bool
        +veto() bool
    }

    class GovernanceEvent {
        +str event_id
        +str event_type
        +str source
        +str description
        +dict metadata
        +float timestamp
        +to_dict() dict
    }

    TimeLockChain "1" --> "*" LockLayer : contains
    CarbonSiliconContract "1" --> "1" LayeredAccount : manages
    CarbonSiliconContract "1" --> "1" PersonalityLock : evaluates
    SandboxInstance "1" --> "*" IORequest : processes
    SandboxInstance "1" --> "1" PersonalityLock : bound_to
    SandboxInstance "1" --> "1" CarbonSiliconContract : governed_by
    GovernanceEvent "1" --> "1" TimeLockChain : references
    GovernanceEvent "1" --> "1" CarbonSiliconContract : references
    GovernanceEvent "1" --> "1" SandboxInstance : references
```

### 3.2 SQLite表结构

#### time_lock_chains

| 列名 | 类型 | 约束 | 说明 |
|------|------|------|------|
| chain_id | TEXT | PK | UUID |
| name | TEXT | NOT NULL | 锁链名称 |
| total_layers | INTEGER | NOT NULL | 总层数L |
| status | TEXT | NOT NULL | created/running/completed |
| seed_hash | TEXT | NOT NULL | 种子哈希（不存储明文种子） |
| end_hash | TEXT | | 末端哈希 H^N(seed) |
| difficulty | INTEGER | NOT NULL | 迭代次数N |
| vdf_params | TEXT | | VDF参数JSON |
| created_at | REAL | NOT NULL | 创建时间戳 |
| completed_at | REAL | | 完成时间戳 |

#### lock_layers

| 列名 | 类型 | 约束 | 说明 |
|------|------|------|------|
| layer_id | TEXT | PK | UUID |
| chain_id | TEXT | FK → time_lock_chains | 所属锁链 |
| layer_index | INTEGER | NOT NULL | 层级索引 0..L-1 |
| encrypted_data | BLOB | NOT NULL | 加密数据 |
| decryption_key_hash | TEXT | NOT NULL | 解密密钥哈希 |
| unlock_time | REAL | NOT NULL | 解锁时间戳 |
| merkle_root | TEXT | | Merkle根 |
| is_unlocked | INTEGER | DEFAULT 0 | 是否已解锁 |

#### cs_contracts

| 列名 | 类型 | 约束 | 说明 |
|------|------|------|------|
| contract_id | TEXT | PK | UUID |
| on_chain_address | TEXT | | Solidity合约地址 |
| name | TEXT | NOT NULL | 合约名称 |
| status | TEXT | NOT NULL | deployed/active/paused/terminated |
| human_energy | REAL | DEFAULT 0 | 人类能量E |
| agi_negentropy | REAL | DEFAULT 0 | AGI负熵S |
| pareto_status | TEXT | | pending/verified/violated |
| phi_threshold | REAL | DEFAULT 0.5 | Φ值阈值 |
| created_at | REAL | NOT NULL | 创建时间戳 |

#### layered_accounts

| 列名 | 类型 | 约束 | 说明 |
|------|------|------|------|
| account_id | TEXT | PK | UUID |
| owner_type | TEXT | NOT NULL | human/agi |
| contract_id | TEXT | FK → cs_contracts | 关联合约 |
| L1_survival | REAL | DEFAULT 0 | L1生存权层余额 |
| L2_operation | REAL | DEFAULT 0 | L2运营层余额 |
| L3_liability | REAL | DEFAULT 0 | L3责任层余额 |

#### personality_locks

| 列名 | 类型 | 约束 | 说明 |
|------|------|------|------|
| lock_id | TEXT | PK | UUID |
| agi_instance_id | TEXT | FK → sandbox_instances | 关联AGI实例 |
| phi_value | REAL | DEFAULT 0 | 当前Φ值 |
| phi_threshold | REAL | NOT NULL | Φ阈值 |
| permission_level | TEXT | DEFAULT L1 | L1/L2/L3/L4 |
| metacognitive_passed | INTEGER | DEFAULT 0 | 元认知测试通过 |
| last_evaluated | REAL | | 上次评估时间 |

#### sandbox_instances

| 列名 | 类型 | 约束 | 说明 |
|------|------|------|------|
| instance_id | TEXT | PK | UUID |
| agi_name | TEXT | NOT NULL | AGI实例名称 |
| contract_id | TEXT | FK → cs_contracts | 关联合约 |
| status | TEXT | NOT NULL | created/running/paused/terminated |
| phi_value | REAL | DEFAULT 0 | 当前Φ值 |
| permission_level | TEXT | DEFAULT L1 | 当前权限等级 |
| cpu_quota | REAL | DEFAULT 80 | CPU配额% |
| mem_quota | REAL | DEFAULT 80 | 内存配额% |
| net_quota | REAL | DEFAULT 50 | 网络配额% |
| io_quota | REAL | DEFAULT 60 | I/O配额% |
| created_at | REAL | NOT NULL | 创建时间戳 |

#### io_requests

| 列名 | 类型 | 约束 | 说明 |
|------|------|------|------|
| request_id | TEXT | PK | UUID |
| instance_id | TEXT | FK → sandbox_instances | 所属沙盒 |
| direction | TEXT | NOT NULL | input/output |
| content_type | TEXT | NOT NULL | text/command/api_call |
| content | TEXT | NOT NULL | 请求内容 |
| status | TEXT | NOT NULL | pending/approved/rejected/vetoed |
| reviewer_id | TEXT | | 审核人ID |
| submitted_at | REAL | NOT NULL | 提交时间 |
| reviewed_at | REAL | | 审核时间 |

#### governance_events

| 列名 | 类型 | 约束 | 说明 |
|------|------|------|------|
| event_id | TEXT | PK | UUID |
| event_type | TEXT | NOT NULL | lock_unlock/exchange/veto/phi_eval/... |
| source | TEXT | NOT NULL | timelock/contract/sandbox/governance |
| source_id | TEXT | | 关联实体ID |
| description | TEXT | NOT NULL | 事件描述 |
| metadata | TEXT | | 元数据JSON |
| timestamp | REAL | NOT NULL | 事件时间戳 |

### 3.3 RESTful API接口定义

#### 时间锁链 API (`/api/timelock`)

| 方法 | 路径 | 说明 | 请求体 | 响应 |
|------|------|------|--------|------|
| POST | `/api/timelock/chains` | 创建时间锁链 | `{name, layers, params}` | `{code, data: {chain_id, ...}, message}` |
| GET | `/api/timelock/chains` | 获取锁链列表 | - | `{code, data: [ChainSummary], message}` |
| GET | `/api/timelock/chains/:id` | 获取锁链详情 | - | `{code, data: ChainDetail, message}` |
| POST | `/api/timelock/chains/:id/decrypt/:layer` | 尝试解密指定层 | `{vdf_proof?}` | `{code, data: {decrypted, proof}, message}` |
| POST | `/api/timelock/chains/:id/verify` | 验证锁链完整性 | - | `{code, data: {valid, proofs}, message}` |
| GET | `/api/timelock/chains/:id/proof/:layer` | 获取Merkle证明 | - | `{code, data: {proof}, message}` |

#### 碳硅熵合约 API (`/api/contract`)

| 方法 | 路径 | 说明 | 请求体 | 响应 |
|------|------|------|--------|------|
| POST | `/api/contract/deploy` | 部署新合约 | `{name, initial_E, initial_S, phi_threshold}` | `{code, data: {contract_id, address}, message}` |
| GET | `/api/contract/contracts` | 获取合约列表 | - | `{code, data: [ContractSummary], message}` |
| GET | `/api/contract/contracts/:id` | 获取合约详情 | - | `{code, data: ContractDetail, message}` |
| POST | `/api/contract/contracts/:id/exchange` | 执行E↔S交换 | `{E_delta, S_delta}` | `{code, data: {pareto_valid, new_state}, message}` |
| POST | `/api/contract/contracts/:id/verify-pareto` | 验证帕累托改进 | - | `{code, data: {is_pareto_improvement}, message}` |

#### 分层账户 API (`/api/account`)

| 方法 | 路径 | 说明 | 请求体 | 响应 |
|------|------|------|--------|------|
| GET | `/api/account/accounts/:id` | 获取账户详情 | - | `{code, data: AccountDetail, message}` |
| POST | `/api/account/accounts/:id/deposit` | 存入指定层 | `{amount, layer}` | `{code, data: {new_balance}, message}` |
| POST | `/api/account/accounts/:id/withdraw` | 从指定层提取 | `{amount, layer}` | `{code, data: {new_balance}, message}` |
| POST | `/api/account/accounts/:id/transfer` | 层间转账 | `{from_layer, to_layer, amount}` | `{code, data: {new_balance}, message}` |

#### 约柜沙盒 API (`/api/sandbox`)

| 方法 | 路径 | 说明 | 请求体 | 响应 |
|------|------|------|--------|------|
| POST | `/api/sandbox/instances` | 创建沙盒实例 | `{agi_name, contract_id, quotas}` | `{code, data: {instance_id}, message}` |
| GET | `/api/sandbox/instances` | 获取沙盒列表 | - | `{code, data: [InstanceSummary], message}` |
| GET | `/api/sandbox/instances/:id` | 获取沙盒详情 | - | `{code, data: InstanceDetail, message}` |
| POST | `/api/sandbox/instances/:id/io-request` | 提交I/O请求 | `{direction, content_type, content}` | `{code, data: {request_id}, message}` |
| GET | `/api/sandbox/instances/:id/io-requests` | 获取I/O请求队列 | `{status?}` | `{code, data: [IORequest], message}` |
| POST | `/api/sandbox/instances/:id/shutdown` | 关闭沙盒 | - | `{code, data: {}, message}` |

#### 治理与否决权 API (`/api/governance`)

| 方法 | 路径 | 说明 | 请求体 | 响应 |
|------|------|------|--------|------|
| POST | `/api/governance/veto` | 紧急否决 | `{instance_id, request_id}` | `{code, data: {vetoed}, message}` |
| POST | `/api/governance/batch-veto` | 批量否决 | `{instance_id, request_ids}` | `{code, data: {vetoed_count}, message}` |
| POST | `/api/governance/evaluate-phi` | 评估Φ值 | `{instance_id}` | `{code, data: {phi_value, permission_level}, message}` |
| POST | `/api/governance/metacognitive-test` | 元认知测试 | `{instance_id}` | `{code, data: {passed, phi_delta}, message}` |
| POST | `/api/governance/approve-io` | 审批I/O请求 | `{request_id, approved}` | `{code, data: {status}, message}` |

#### 仪表盘 API (`/api/dashboard`)

| 方法 | 路径 | 说明 | 请求体 | 响应 |
|------|------|------|--------|------|
| GET | `/api/dashboard/stats` | 系统统计 | - | `{code, data: {chains, contracts, sandboxes, events}, message}` |
| GET | `/api/dashboard/timeline` | 时间轴数据 | - | `{code, data: [TimelineEntry], message}` |
| GET | `/api/dashboard/events` | 最近事件 | `{limit?, source?}` | `{code, data: [EventSummary], message}` |
| GET | `/api/dashboard/alerts` | 告警列表 | - | `{code, data: [Alert], message}` |

### 3.4 Solidity合约接口

```solidity
// CarbonSiliconEntropy.sol
interface ICarbonSiliconEntropy {
    enum ContractState { Deployed, Active, Paused, Terminated }
    
    function executeExchange(int256 eDelta, int256 sDelta) external;
    function verifyParetoImprovement() external view returns (bool);
    function getState() external view returns (ContractState, int256, int256);
    function pause() external;
    function resume() external;
    function terminate() external;
    
    event ExchangeExecuted(int256 eDelta, int256 sDelta, bool paretoValid);
    event ContractStateChanged(ContractState newState);
}

// LayeredAccount.sol
interface ILayeredAccount {
    function deposit(uint256 amount, uint8 layer) external;
    function withdraw(uint256 amount, uint8 layer) external returns (bool);
    function transfer(uint8 fromLayer, uint8 toLayer, uint256 amount) external returns (bool);
    function getBalance() external view returns (uint256 L1, uint256 L2, uint256 L3);
    
    event Deposited(uint8 layer, uint256 amount);
    event Withdrawn(uint8 layer, uint256 amount);
    event Transferred(uint8 from, uint8 to, uint256 amount);
}

// HumanVeto.sol
interface IHumanVeto {
    function vetoOutput(bytes32 requestId) external;
    function batchVeto(bytes32[] calldata requestIds) external;
    function isVetoed(bytes32 requestId) external view returns (bool);
    function revokeVeto(bytes32 requestId) external;
    
    event OutputVetoed(bytes32 requestId, address vetoer);
    event VetoRevoked(bytes32 requestId);
}

// PersonalityLock.sol
interface IPersonalityLock {
    enum PermissionLevel { L1, L2, L3, L4 }
    
    function evaluatePhi(uint256 phiValue) external;
    function setMetacognitiveStatus(bool passed) external;
    function getPermissionLevel() external view returns (PermissionLevel);
    function checkUnlockCondition() external view returns (bool);
    
    event PhiEvaluated(uint256 phiValue, PermissionLevel newLevel);
    event PermissionLevelChanged(PermissionLevel oldLevel, PermissionLevel newLevel);
}

// TimeLockOracle.sol
interface ITimeLockOracle {
    function submitProof(bytes32 chainId, uint256 layerIndex, bytes calldata proof) external;
    function verifyProof(bytes32 chainId, uint256 layerIndex) external view returns (bool);
    function isLayerUnlocked(bytes32 chainId, uint256 layerIndex) external view returns (bool);
    
    event ProofSubmitted(bytes32 chainId, uint256 layerIndex);
    event LayerUnlocked(bytes32 chainId, uint256 layerIndex);
}
```

---

## 4. 程序调用流程（时序图）

### 4.1 时间锁链创建与解密流程

```mermaid
sequenceDiagram
    actor User as 合约设计者
    participant Front as 前端React
    participant API as Flask API
    participant TLSvc as TimeLockService
    participant Crypto as 密码学引擎
    participant VDF as VDF引擎
    participant HC as 哈希链引擎
    participant Enc as 多层加密引擎
    participant DB as SQLite

    User->>Front: 点击"创建新锁链"
    Front->>API: POST /api/timelock/chains {name, layers, params}
    API->>TLSvc: create_chain(name, layers, params)
    
    TLSvc->>HC: generate_chain(seed, difficulty=N)
    HC-->>TLSvc: {seed_hash, end_hash, intermediate_hashes}
    
    TLSvc->>VDF: setup(vdf_params)
    VDF-->>TLSvc: {vdf_setup_params}
    
    TLSvc->>Enc: layered_encrypt(plaintext_layers, vdf_keys)
    Note over Enc: C_i = Enc_i(C_{i-1} || K_{i-1}, K_i)<br/>从最内层向外层嵌套加密
    Enc-->>TLSvc: {encrypted_layers, merkle_roots}
    
    TLSvc->>DB: INSERT time_lock_chains + lock_layers
    TLSvc-->>API: {chain_id, status: "running"}
    API-->>Front: {code: 200, data: {chain_id}}
    Front-->>User: 显示锁链创建成功

    Note over User,DB: === 渐进式解密流程 ===

    User->>Front: 点击"尝试解密 L2"
    Front->>API: POST /api/timelock/chains/:id/decrypt/2
    API->>TLSvc: try_decrypt(chain_id, layer_index=2)
    
    TLSvc->>DB: SELECT lock_layers WHERE chain_id AND layer_index=2
    TLSvc->>TLSvc: check current_time >= unlock_time
    
    alt 时间未到
        TLSvc->>VDF: eval(vdf_setup, t_remaining)
        VDF-->>TLSvc: {proof}
        TLSvc->>VDF: verify(vdf_setup, proof)
        VDF-->>TLSvc: {valid: false, reason: "time_not_reached"}
        TLSvc-->>API: {error: "layer_not_unlockable"}
        API-->>Front: {code: 403, message: "该层尚未到解锁时间"}
    else 时间已到
        TLSvc->>VDF: derive_key(vdf_setup, layer_index)
        VDF-->>TLSvc: {decryption_key}
        TLSvc->>Enc: decrypt_layer(encrypted_data, key, layer_index)
        Enc-->>TLSvc: {decrypted_content, verified: true}
        TLSvc->>DB: UPDATE lock_layers SET is_unlocked=1
        TLSvc-->>API: {decrypted, proof}
        API-->>Front: {code: 200, data: {decrypted, proof}}
        Front-->>User: 显示解密内容
    end
```

### 4.2 碳硅熵合约执行流程

```mermaid
sequenceDiagram
    actor Human as 碳基守护者
    participant Front as 前端React
    participant API as Flask API
    participant CSvc as ContractService
    participant BSvc as BlockchainService
    participant SC as Solidity合约
    participant Acct as LayeredAccount合约
    participant DB as SQLite

    Human->>Front: 点击"执行交换"
    Note over Human: 输入 E_delta=+100, S_delta=+50
    Front->>API: POST /api/contract/contracts/:id/exchange {E_delta, S_delta}
    API->>CSvc: execute_exchange(contract_id, E_delta, S_delta)
    
    CSvc->>CSvc: simulate_pareto_check(E_delta, S_delta)
    Note over CSvc: 检查交换后双方效用是否<br/>均不劣于交换前
    
    alt 帕累托验证失败
        CSvc-->>API: {pareto_valid: false, reason}
        API-->>Front: {code: 400, message: "帕累托改进验证失败"}
        Front-->>Human: 显示验证失败原因
    else 帕累托验证通过
        CSvc->>BSvc: call_contract("executeExchange", E_delta, S_delta)
        BSvc->>SC: executeExchange(E_delta, S_delta)
        SC->>SC: 验证帕累托改进（链上）
        SC->>Acct: 更新L2运营层余额
        Acct-->>SC: {L1, L2, L3}
        SC-->>BSvc: tx_receipt {events: ExchangeExecuted}
        BSvc-->>CSvc: {success: true, on_chain_state}
        
        CSvc->>DB: UPDATE cs_contracts SET human_energy, agi_negentropy
        CSvc->>DB: INSERT governance_events {exchange event}
        CSvc-->>API: {pareto_valid: true, new_state}
        API-->>Front: {code: 200, data: {new_state}}
        Front-->>Human: 显示交换成功 + 更新可视化
    end
```

### 4.3 约柜沙盒I/O审核流程

```mermaid
sequenceDiagram
    actor AGI as 硅基智能体
    participant SB as SandboxService
    participant GW as 审核网关
    participant DB as SQLite
    actor Human as 碳基守护者
    participant Front as 前端React
    participant API as Flask API
    participant Veto as 否决权服务

    AGI->>SB: submit_io_request(instance_id, direction=output, content)
    SB->>GW: enqueue_request(request)
    GW->>GW: check_quota(instance_id)
    
    alt 资源配额已满
        GW-->>SB: {status: "rejected", reason: "quota_exceeded"}
        SB-->>AGI: 请求被拒绝
    else 配额充足
        GW->>DB: INSERT io_requests {status: "pending"}
        GW-->>SB: {request_id, status: "pending"}
        
        Note over Human,Front: 审核网关推送待审核通知
        
        Human->>Front: 查看I/O请求队列
        Front->>API: GET /api/sandbox/instances/:id/io-requests
        API-->>Front: {pending_requests}
        Front-->>Human: 显示待审核列表
        
        alt 人类批准
            Human->>Front: 点击"批准"
            Front->>API: POST /api/governance/approve-io {request_id, approved: true}
            API->>Veto: approve_request(request_id)
            Veto->>DB: UPDATE io_requests SET status="approved"
            Veto->>SB: deliver_approved_output(request_id)
            SB-->>AGI: 输出已放行
        else 人类否决
            Human->>Front: 点击"紧急否决"
            Front->>API: POST /api/governance/veto {instance_id, request_id}
            API->>Veto: veto_output(instance_id, request_id)
            Veto->>DB: UPDATE io_requests SET status="vetoed"
            Veto->>DB: INSERT governance_events {veto event}
            Veto-->>API: {vetoed: true}
            API-->>Front: {code: 200, data: {vetoed: true}}
            Front-->>Human: 显示否决成功 + 告警
        end
    end
```

---

## 5. 依赖包列表

### 5.1 Python包（requirements.txt）

```
flask==3.0.0              # Web框架
flask-cors==4.0.0         # CORS支持
flask-sqlalchemy==3.1.1   # ORM
sqlalchemy==2.0.25        # 数据库ORM
pycryptodome==3.20.0      # AES-256-GCM加密
web3==6.15.1              # 与Solidity合约交互
python-dotenv==1.0.0      # 环境变量管理
pydantic==2.5.3           # 数据校验
gunicorn==21.2.0          # 生产WSGI服务器
```

### 5.2 Node.js包（package.json）

```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.21.0",
    "@mui/material": "^5.15.0",
    "@mui/icons-material": "^5.15.0",
    "@emotion/react": "^11.11.0",
    "@emotion/styled": "^11.11.0",
    "axios": "^1.6.0",
    "zustand": "^4.4.0",
    "recharts": "^2.10.0",
    "dayjs": "^1.11.0"
  },
  "devDependencies": {
    "typescript": "^5.3.0",
    "vite": "^5.0.0",
    "@vitejs/plugin-react": "^4.2.0",
    "tailwindcss": "^3.4.0",
    "postcss": "^8.4.0",
    "autoprefixer": "^10.4.0",
    "@types/react": "^18.2.0",
    "@types/react-dom": "^18.2.0",
    "hardhat": "^2.19.0",
    "@nomicfoundation/hardhat-toolbox": "^4.0.0",
    "ethers": "^6.9.0"
  }
}
```

### 5.3 Solidity依赖

```
@openzeppelin/contracts ^5.0.0   # 安全合约库（Ownable, ReentrancyGuard, Pausable）
```

---

## 6. 任务列表

### T01: 项目基础设施

**描述**：搭建项目骨架，包含所有配置文件、入口文件、依赖声明和基础目录结构。确保Flask + Hardhat + Vite三个子系统能各自启动运行。

**源文件**：
- `package.json`, `vite.config.ts`, `tailwind.config.ts`, `tsconfig.json`, `postcss.config.js`, `index.html`
- `requirements.txt`, `backend/app.py`, `backend/config.py`, `backend/extensions.py`
- `hardhat.config.ts`, `.env.example`, `.gitignore`
- `scripts/start.sh`, `scripts/setup.sh`
- `src/main.tsx`, `src/App.tsx`, `src/theme.ts`
- `backend/models/__init__.py`, `backend/api/__init__.py`, `backend/services/__init__.py`

**依赖**：无

**优先级**：P0

**预估复杂度**：M

---

### T02: 密码学引擎 + 数据模型

**描述**：实现VDF/哈希链时间锁引擎、多层AES-256-GCM加解密、Merkle证明，以及所有SQLite数据模型（ORM映射）。密码学模块是所有上层业务的基础。

**源文件**：
- `crypto/__init__.py`, `crypto/vdf/__init__.py`, `crypto/vdf/wesolowski.py`, `crypto/vdf/proof.py`
- `crypto/hashchain/__init__.py`, `crypto/hashchain/chain.py`, `crypto/hashchain/merkle.py`
- `crypto/encryption/__init__.py`, `crypto/encryption/layered.py`, `crypto/encryption/key_derivation.py`
- `crypto/utils/__init__.py`, `crypto/utils/hash.py`, `crypto/utils/random.py`
- `backend/models/timelock.py`, `backend/models/contract.py`, `backend/models/sandbox.py`, `backend/models/account.py`, `backend/models/event.py`
- `backend/db/init.sql`

**依赖**：T01

**优先级**：P0

**预估复杂度**：L

---

### T03: 智能合约 + 后端服务 + API层

**描述**：实现所有Solidity合约（碳硅熵、分层账户、人格锁、否决权、时间锁预言机），Flask后端服务层（业务逻辑 + 区块链交互），以及全部RESTful API蓝图。将密码学引擎和区块链能力通过API暴露。

**源文件**：
- `contracts/CarbonSiliconEntropy.sol`, `contracts/LayeredAccount.sol`, `contracts/PersonalityLock.sol`
- `contracts/HumanVeto.sol`, `contracts/TimeLockOracle.sol`, `contracts/TimelockArk.sol`
- `contracts/mocks/MockVDF.sol`
- `test/CarbonSiliconEntropy.test.ts`, `test/LayeredAccount.test.ts`, `test/HumanVeto.test.ts`, `test/TimelockArk.test.ts`
- `scripts/deploy.ts`
- `backend/services/timelock_service.py`, `backend/services/contract_service.py`
- `backend/services/sandbox_service.py`, `backend/services/veto_service.py`
- `backend/services/blockchain_service.py`, `backend/services/event_service.py`
- `backend/api/timelock.py`, `backend/api/contract.py`, `backend/api/sandbox.py`
- `backend/api/governance.py`, `backend/api/account.py`, `backend/api/dashboard.py`

**依赖**：T02

**优先级**：P0

**预估复杂度**：L

---

### T04: 前端核心组件 + 页面

**描述**：实现全部4个页面（Dashboard、Timelock、Contract、Sandbox）、主布局（侧边栏+顶栏）、通用组件和业务组件。包含TypeScript类型定义、API服务封装、全局状态管理。

**源文件**：
- `src/types/index.ts`, `src/services/api.ts`, `src/services/websocket.ts`, `src/stores/appStore.ts`
- `src/layouts/MainLayout.tsx`
- `src/pages/DashboardPage.tsx`, `src/pages/TimelockPage.tsx`, `src/pages/ContractPage.tsx`, `src/pages/SandboxPage.tsx`
- `src/components/common/StatCard.tsx`, `src/components/common/Timeline.tsx`
- `src/components/common/EventFeed.tsx`, `src/components/common/ProgressBar.tsx`
- `src/components/timelock/ChainCard.tsx`, `src/components/timelock/LayerProgress.tsx`, `src/components/timelock/CreateChainDialog.tsx`
- `src/components/contract/ExchangeFlow.tsx`, `src/components/contract/AccountLayers.tsx`, `src/components/contract/ParetoBadge.tsx`
- `src/components/sandbox/IOGateway.tsx`, `src/components/sandbox/ResourceMonitor.tsx`, `src/components/sandbox/VetoButton.tsx`

**依赖**：T01

**优先级**：P0

**预估复杂度**：L

---

### T05: 集成联调 + 端到端验证

**描述**：前后端联调、Solidity合约部署集成、全链路测试、修复集成问题，确保从"创建时间锁链 → 合约部署 → 沙盒启动 → I/O审核 → 否决权行使"的完整流程可运行。

**源文件**：
- 涉及所有模块的集成调整
- 可能修复 `backend/`, `src/`, `contracts/` 中的任何文件

**依赖**：T03, T04

**优先级**：P0

**预估复杂度**：M

---

### 任务依赖图

```mermaid
graph LR
    T01[T01: 项目基础设施] --> T02[T02: 密码学引擎+数据模型]
    T01 --> T04[T04: 前端核心组件+页面]
    T02 --> T03[T03: 智能合约+后端服务+API层]
    T03 --> T05[T05: 集成联调+端到端验证]
    T04 --> T05
```

---

## 7. 共享知识（跨文件约定）

### 7.1 API响应格式

```json
{
  "code": 200,
  "data": { ... },
  "message": "success"
}
```

- `code`: HTTP状态码，200=成功，400=参数错误，403=权限不足/时间未到，404=资源不存在，500=内部错误
- `data`: 业务数据，失败时为null
- `message`: 可读消息，成功时为"success"，失败时描述原因

### 7.2 ID生成

- 所有ID使用UUID v4（去除连字符），如 `a1b2c3d4e5f6...`
- 前端显示时可使用短ID前缀，如 `TL-a1b2`、`CS-c3d4`、`SB-e5f6`

### 7.3 时间格式

- 所有时间戳使用Unix时间戳（秒级，float）
- 前端展示使用 `dayjs` 格式化为本地时间
- 时间锁的 `unlock_time` 为绝对时间戳

### 7.4 编码规范

**Python**：
- 遵循PEP 8，使用Black格式化
- 类型注解：所有函数参数和返回值必须类型注解
- 文档字符串：所有public函数必须有docstring
- 命名：snake_case（变量/函数），PascalCase（类），UPPER_CASE（常量）

**TypeScript/React**：
- 遵循ESLint + Prettier
- 函数组件 + Hooks，不使用class组件
- 命名：camelCase（变量/函数），PascalCase（组件/类型），UPPER_CASE（常量）
- Props必须定义interface

**Solidity**：
- 遵循Solidity Style Guide
- 命名：PascalCase（合约/事件），camelCase（函数/变量）
- 使用OpenZeppelin的安全基类

### 7.5 错误处理策略

- **后端**：Service层抛出业务异常，API层统一捕获并转为标准响应格式
- **前端**：Axios拦截器统一处理HTTP错误，Toast提示用户
- **合约**：使用require + 自定义error， revert时提供明确原因

### 7.6 日志规范

- **后端**：使用Python logging，按模块命名logger（如 `timelock_ark.timelock_service`）
- 日志级别：DEBUG（开发调试）、INFO（关键操作）、WARNING（异常但可恢复）、ERROR（需关注）
- 关键操作必须记录INFO日志：锁链创建、合约部署、交换执行、否决权行使

### 7.7 测试策略

- **密码学引擎**：单元测试覆盖核心算法（VDF eval/verify、哈希链生成/验证、加解密）
- **Solidity合约**：Hardhat测试覆盖状态机转换、边界条件、权限检查
- **后端API**：Flask测试客户端覆盖每个endpoint的正常+异常路径
- **前端**：组件渲染测试（可选，P1），核心交互E2E测试（P1）
- **集成**：全链路冒烟测试，覆盖PRD中的9个P0用户故事

### 7.8 密码学约定

- 哈希算法：SHA-256（默认），SHA-512（VDF内部）
- 加密算法：AES-256-GCM（每层独立nonce）
- 密钥派生：PBKDF2-SHA256（从VDF输出派生层密钥）
- 随机数：`os.urandom()` 或 `Crypto.Random.get_random_bytes()`
- Merkle树：二叉树，叶子节点为各层加密数据的哈希

### 7.9 区块链交互约定

- Web3.py连接Hardhat本地节点（默认 `http://127.0.0.1:8545`）
- 合约地址存储在SQLite的 `on_chain_address` 字段
- 事件监听：Flask启动时注册事件过滤器，异步同步链上事件到本地数据库
- Gas策略：Hardhat本地环境无需考虑Gas，但合约代码预留 `onlyOwner` 等权限控制

---

## 8. 待明确事项

| # | 事项 | 影响范围 | 当前假设 | 建议 |
|---|------|----------|----------|------|
| 1 | VDF的安全参数选取（素数位数、迭代次数） | 时间锁引擎 | 使用2048位RSA群，迭代次数由difficulty参数控制 | 需密码学专家确认参数强度 |
| 2 | 帕累托改进的效用函数定义 | 碳硅熵合约 | MVP使用线性效用函数，双方声明边际效用 | 正式版需引入更复杂的效用模型 |
| 3 | 人格锁Φ值的简化评分函数细节 | 人格锁机制 | 使用加权行为指标（自省能力+一致性+创造力）评分 | 需确认评分维度和权重 |
| 4 | 沙盒AGI实例的实际执行方式 | 约柜沙盒 | MVP用Python subprocess执行受限脚本，资源限制用rlimit | 正式版需Docker容器隔离 |
| 5 | 前端实时更新的推送方式 | Dashboard | MVP用轮询（5s间隔），P1改为WebSocket | 需确认实时性要求 |
| 6 | 碳硅熵合约中E/S初始值的分配方式 | 合约经济模型 | MVP由创建者手动设定初始值 | 正式版需引入公平分配机制 |
| 7 | 批量否决的最大数量限制 | 否决权 | MVP暂不限制，前端单次最多选20条 | 需确认是否设硬限制 |
| 8 | 时间锁链数据的最长保存期限 | 存储 | MVP不设期限，SQLite手动清理 | 正式版需引入自动过期 |
