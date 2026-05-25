# AI Assistant

基于 Claude Code 构建的操作系统层级 AI 助手。

## 架构

```
┌─────────────────────────────────────────────────────────────┐
│                      UI Layer (Electron + React)             │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                   Gateway (TypeScript)                      │
│              HTTP/WebSocket + 消息路由 + 会话管理             │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                 Agent Core (Python)                         │
│     Main Agent │ Intent Classifier │ Context Manager        │
└─────────────────────────────────────────────────────────────┘
                              │
         ┌────────────────────┼────────────────────┐
         ▼                    ▼                    ▼
   ┌──────────┐        ┌──────────┐        ┌──────────┐
   │File Agent│        │System    │        │App Agent │
   │          │        │Agent     │        │          │
   └──────────┘        └──────────┘        └──────────┘
         │                    │                    │
         └────────────────────┼────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                       Tools Layer (MCP)                      │
│         文件操作 │ 系统命令 │ 应用操控 │ 浏览器控制           │
└─────────────────────────────────────────────────────────────┘
```

## 快速开始

### 安装依赖

```bash
# 安装 Python 依赖
cd packages/agent-core
poetry install

# 安装 Node 依赖
cd packages/gateway
pnpm install

# 安装 UI 依赖
cd packages/ui
pnpm install
```

### 运行

```bash
# 启动 Gateway
cd packages/gateway && pnpm dev

# 启动 Agent Core
cd packages/agent-core && poetry run python -m agent_core

# 开发 UI
cd packages/ui && pnpm dev
```

## 项目结构

```
ai-assistant/
├── packages/
│   ├── gateway/         # TypeScript Gateway 服务
│   ├── agent-core/      # Python Agent 核心引擎
│   ├── ui/              # Electron 桌面客户端
│   └── agents/          # 专家 Agent 集合
├── protos/              # gRPC 协议定义
├── configs/             # 全局配置
├── skills/              # 技能文件
└── docs/                # 文档
```

## 里程碑验证

```bash
cd packages/agent-core
python verify_milestones.py
```

- M1: Agent 循环跑通 ✅
- M2: 多 Agent 协作 ✅
- M3: 系统级操控 ✅
- M4: 隐私模式 ✅
- M5: 跨会话记忆 ✅
- M6: 安全拦截 ✅

## License

MIT
