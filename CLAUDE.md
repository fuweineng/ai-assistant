# AI Assistant 项目规范

## 项目概述

基于 Claude Code 构建的操作系统层级 AI 助手，具备多 Agent 协作、端云协同、系统级操控能力。

## 架构原则

1. **模块化**: 每个包职责单一，通过 gRPC 解耦
2. **安全优先**: 所有工具调用经过安全层审查
3. **记忆分层**: 工作记忆 → 会话记忆 → 持久记忆
4. **工具协议**: 统一使用 MCP 协议

## 包结构

```
packages/
├── gateway/        # TypeScript - 消息网关
├── agent-core/     # Python - Agent 核心引擎
├── tools/          # TypeScript - 工具集
├── agents/         # Python - 专家 Agent
│   ├── file-agent/     # 文件管理
│   ├── system-agent/   # 系统操控
│   ├── app-agent/      # 应用操作
│   ├── browser-agent/  # 浏览器控制
│   └── search-agent/   # 深度搜索
├── memory/         # Python - 记忆系统
├── security/       # TypeScript - 安全层
└── ui/             # Electron + React - 桌面客户端
```

## 开发规范

- 遵循 KISS 原则
- 所有 Python 包使用 Poetry 管理
- 所有 TypeScript 包使用 pnpm 管理
- 工具执行顺序: 专用工具 → MCP 工具 → Shell 命令
- Commit 格式: `<type>: <description>`