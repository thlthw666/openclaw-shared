# TinyFish 免费 Search + Fetch API 集成指南

**更新时间**: 2026-05-07  
**来源**: https://mp.weixin.qq.com/s/a2Ehg5Ntr5UDWgmRj3nfEQ

## 核心价值

TinyFish 于 2026-05-04 宣布 **Web Search 和 Fetch API 完全免费开放**，为 AI Agent 提供零门槛的联网能力。

### 关键特性
- ✅ **Search API**: 结构化网页搜索，返回 JSON 结果，低延迟
- ✅ **Fetch API**: 真实浏览器渲染 + 内容清洗，返回干净 Markdown/JSON/HTML
- ✅ **免费额度**: Search 5次/分钟，Fetch 25个URL/分钟
- ✅ **失败不计费**: 404/超时等失败请求不计入配额
- ✅ **无需信用卡**: 注册即用

## 快速开始

### 1. 注册获取 API Key
访问: https://agent.tinyfish.ai

### 2. 配置方式（三选一）

#### 方式A: 环境变量（推荐）
```bash
export TINYFISH_API_KEY="your-api-key-here"
```

#### 方式B: MCP 服务器（Claude/Cursor）
编辑 `~/.openclaw/openclaw.json`:
```json
{
  "mcpServers": {
    "tinyfish": {
      "url": "https://agent.tinyfish.ai/mcp",
      "apiKey": "your-api-key-here"
    }
  }
}
```

#### 方式C: CLI 工具
```bash
npm install -g @tiny-fish/cli
tinyfish auth login
```

### 3. API 调用示例

#### Search API
```bash
curl "https://api.search.tinyfish.ai?query=AI+Agent+tools" \
  -H "X-API-Key: $TINYFISH_API_KEY"
```

#### Fetch API
```bash
curl "https://api.fetch.tinyfish.ai?url=https://example.com" \
  -H "X-API-Key: $TINYFISH_API_KEY"
```

## 集成生态

### SDK 支持
- Python: `pip install tinyfish`
- TypeScript: `npm install @tiny-fish/sdk`
- CLI: `npm install -g @tiny-fish/cli`

### 平台集成
- OpenClaw
- Hermes Agent
- n8n（社区节点）
- Dify Marketplace
- Vercel Skills
- LangChain
- CrewAI
- Cline
- Goose
- Antigravity

## 免费额度与付费计划

### 免费版
- Search: 5次/分钟
- Fetch: 25个URL/分钟
- 适用场景: 原型验证、小规模管线、个人自动化

### 付费计划（可选）
- **Starter**: $15/月（Search 20/min, Fetch 100/min）
- **Pro**: $150/月（Search 50/min, Fetch 250/min）
- 注: 所有付费计划中 Search 和 Fetch 仍然免费，只是速率上限提升

## 技术架构

- 自建 Chromium 浏览器集群
- 完整 JavaScript 渲染能力
- Stealth 处理（反爬虫检测）
- 并行执行
- 内容清洗（去除导航栏、广告、Cookie 弹窗等噪声）

## 为什么重要

1. **零边际成本**: 将 Agent 联网从按调用计费变为免费基础设施
2. **框架无关**: 通过 MCP/REST API 提供统一抽象层，不绑定特定 Agent 框架
3. **降低门槛**: 个人开发者和小团队无需自建浏览器集群或承担高额 API 费用
4. **生态整合**: 已覆盖主流 Agent 框架和工具链

## 六代理共享配置

**配置位置**: `/root/.openclaw/shared-memory/tinyfish-integration.md`

**使用方式**: 
1. 石头哥注册获取 API Key
2. 配置到 OpenClaw（推荐环境变量或 MCP 方式）
3. 所有6个代理自动获得 TinyFish 搜索和抓取能力

**验证命令**:
```bash
curl "https://api.search.tinyfish.ai?query=test" \
  -H "X-API-Key: $TINYFISH_API_KEY"
```

---

**状态**: 待配置（需要石头哥注册并提供 API Key）
