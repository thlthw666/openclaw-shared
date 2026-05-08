---
title: "运维复盘记录"
description: "服务管理、端口冲突、模型配置、飞书配置、常见问题排查的实战经验"
---

## 运维复盘记录 (Operations Review)

## 运维复盘记录 (Operations Review)

### 2026-02-15: OpenClaw 配置与故障排查规则

#### 1. 服务管理

**启动/重启/停止**
```bash
sudo systemctl start openclaw.service
sudo systemctl restart openclaw.service
sudo systemctl stop openclaw.service
sudo systemctl status openclaw.service
```

**查看日志**
```bash
# 实时日志
sudo journalctl -u openclaw.service -f

# 最近N行
sudo journalctl -u openclaw.service -n 100 --no-pager

# 过滤特定内容
sudo journalctl -u openclaw.service | grep -E "error|received message|dispatching"
```

#### 2. 端口冲突解决

**检查端口占用**
```bash
sudo netstat -tulnp | grep 18789
sudo lsof -i :18789
```

**停止占用端口的容器**
```bash
sudo docker ps -a | grep 18789
sudo docker stop $(sudo docker ps -q --filter "publish=18789")
sudo docker rm <container_id>
```

**强制释放端口**
```bash
sudo fuser -k 18789/tcp
```

#### 3. 模型配置

**查看当前模型**
```bash
openclaw models
```

**设置默认模型**
```bash
openclaw models set kimi-coding/k2p5
```

**修改特定代理模型**
```python
import json

with open('/root/.openclaw/openclaw.json', 'r') as f:
    config = json.load(f)

for agent in config['agents']['list']:
    if agent['id'] == 'agent-name':
        agent['model'] = {'primary': 'model-name'}
        # 或删除 model 使用默认: del agent['model']

with open('/root/.openclaw/openclaw.json', 'w') as f:
    json.dump(config, f, indent=2, ensure_ascii=False)
```

#### 4. 代理管理

**查看代理列表**
```bash
openclaw agents list
openclaw agents list --bindings  # 查看路由规则
```

**Bindings 配置格式**
```json
{
  "bindings": [
    {
      "agentId": "agent-name",
      "match": {
        "channel": "feishu",
        "accountId": "account-name"
      }
    }
  ]
}
```

**注意**：
- `match` 中只能有 `channel` 和 `accountId`
- 不能使用 `account`、`peer` 等字段
- `accountId` 必须与 `channels.feishu.accounts` 中的 key 匹配

#### 5. 飞书配置

**查看飞书账号**
```bash
cat ~/.openclaw/openclaw.json | jq '.channels.feishu.accounts'
```

**飞书账号配置格式**
```json
{
  "channels": {
    "feishu": {
      "accounts": {
        "account-name": {
          "appId": "cli_xxx",
          "appSecret": "xxx",
          "name": "显示名称",
          "agentId": "对应的agent-id"
        }
      }
    }
  }
}
```

**用户授权（Pairing）**
```bash
# 查看待授权用户
openclaw pairing list feishu

# 批准用户
openclaw pairing approve feishu <配对码>
```

#### 6. 配置文件管理

**备份配置**
```bash
cp ~/.openclaw/openclaw.json ~/.openclaw/openclaw.json.backup_$(date +%Y%m%d_%H%M%S)
```

**恢复配置**
```bash
cp ~/.openclaw/openclaw.json.backup_xxx ~/.openclaw/openclaw.json
sudo systemctl restart openclaw.service
```

**配置验证**
```bash
openclaw doctor
openclaw doctor --fix  # 自动修复配置问题
```

#### 7. 常见问题排查

**问题：飞书消息无回复**

检查步骤：
1. 查看消息是否被接收：`grep "received message" 日志`
2. 查看是否有 dispatching：`grep "dispatching to agent" 日志`
3. 查看是否有回复：`grep "dispatch complete" 日志` 检查 `replies` 数量
4. 检查用户是否已授权：`openclaw pairing list feishu`

**问题：路由到错误的 agent**

解决方案：
1. 检查 bindings 配置：`cat ~/.openclaw/openclaw.json | jq '.bindings'`
2. 确认 `accountId` 与飞书账号名称匹配
3. 确认 `agentId` 字段存在于飞书账号配置中

**问题：配置无效**

解决方案：
1. 运行 `openclaw doctor` 检查配置错误
2. 使用 `openclaw doctor --fix` 自动修复
3. 删除不支持的配置字段（如 `routing`、`memory` 等）

#### 8. 批量操作脚本模板

**批量修改代理模型**
```python
import json

with open('/root/.openclaw/openclaw.json', 'r') as f:
    config = json.load(f)

# 除了特定代理，其他都用默认模型
for agent in config['agents']['list']:
    if agent['id'] not in ['tech-explorer-agent']:
        if 'model' in agent:
            del agent['model']
    else:
        agent['model'] = {'primary': 'yunyi-claude/claude-opus-4-6'}

with open('/root/.openclaw/openclaw.json', 'w') as f:
    json.dump(config, f, indent=2, ensure_ascii=False)
```

**批量添加 bindings**
```python
import json

with open('/root/.openclaw/openclaw.json', 'r') as f:
    config = json.load(f)

agents = ['writer-agent', 'tech-explorer-agent', 'cognitive-agent', 'trend-agent']
config['bindings'] = [
    {
        'agentId': agent,
        'match': {'channel': 'feishu', 'accountId': agent}
    }
    for agent in agents
]

with open('/root/.openclaw/openclaw.json', 'w') as f:
    json.dump(config, f, indent=2, ensure_ascii=False)
```

#### 9. 关键配置路径

- 主配置：`~/.openclaw/openclaw.json`
- 代理目录：`~/.openclaw/agents/<agent-name>/agent/`
- 模型配置：`~/.openclaw/agents/<agent-name>/agent/models.json`
- 认证配置：`~/.openclaw/agents/<agent-name>/agent/auth-profiles.json`
- 备份目录：`~/.openclaw/*.bak` 或 `~/.openclaw/*.backup*`

#### 10. 重要提示

1. **修改配置后必须重启服务**才能生效
2. **bindings 配置格式严格**，不支持的字段会导致启动失败
3. **用户授权是必需的**，未授权用户无法收到回复
4. **配置文件使用 JSON 格式**，修改时注意语法正确性
5. **备份配置文件**再进行重大修改

---

### 2026-02-14: Kimi Coding 内置登录配置

#### 背景
用户要求配置内置 kimi-coding 提供商，使用专属 API Key 替代原有本地代理配置。

#### 2026-04-10: 修复模型加挂配置的一致性问题
- **现象**：在配置文件 (`openclaw.json` 与 `models.json`) 中加挂 `gpt-5.3-codex-spark` 后，CLI `models list` 列表显示滞后，且导致 agent 运行时路由感知异常。
- **根因**：OpenClaw CLI 查询逻辑会优先读取代理级 `models.json` 配置。若全局与代理级配置元数据不同步，CLI 会出现缓存式显示错误。
- **解决方案**：
  1. 使用标准化 Python 脚本进行双文件同步更新，确保 `providers` 定义与 `agents` 引用的一致性。
  2. CLI 缓存清理：涉及模型列表刷新时，若配置已落地但 UI 未变，可通过彻底对齐双文件 + 网关热重载解决。
  3. 实践建议：以后执行“模型加挂”任务，**必须优先执行双文件同步脚本**，严禁通过直接编辑单一配置文件来扩容模型。
- **沉淀技能**：已通过实战验证 `xiaoro` 服务商下的 `gpt-5.3-codex-spark` 支持 `Tool Calling`，可直接作为具备代理执行能力的高可用模型使用。



**初始状态：**
- `kimi-code` provider: `baseUrl: http://127.0.0.1:18899/coding/v1`
- apiKey: 旧密钥

**变更步骤：**

1. **第一次尝试** (13:28 UTC)
   - 误将 endpoint 改为 Moonshot 官方 API (`api.moonshot.cn`)
   - 验证失败：密钥不是官方 API key
   - 回滚决策

2. **正确配置** (13:37 UTC)
   - 识别到密钥是 **内置本地代理服务** 的认证密钥
   - 确认本地服务运行在 `http://127.0.0.1:18899`
   - 更新 `kimi-code` provider 配置

**最终配置：**
```json
{
  "kimi-code": {
    "baseUrl": "http://127.0.0.1:18899/coding/v1",
    "apiKey": "sk-kimi-KixXTZdQaDfDtMM4BPo7dXOP6SedH9GhgJBYEUanSDgpiAu4sdOH9AvrD8Ed8KG1",
    "api": "openai-completions",
    "models": [{
      "id": "kimi-for-coding",
      "contextWindow": 262144,
      "maxTokens": 32768
    }]
  }
}
```

**影响范围：**
- ✅ stock-analyst-agent (投资分析师)
- ✅ cognitive-agent (认知代理)
- ✅ trend-agent (热点追踪)
- ✅ 默认代理 (defaults)

#### 关键经验

**1. 密钥类型识别**
- 不是所有 `sk-` 开头的密钥都是官方 API key
- 本地代理服务通常有自己的认证机制
- 验证方式：`curl -H "Authorization: Bearer $KEY" $ENDPOINT/models`

**2. Endpoint 识别技巧**
- `/v1/models` 返回 404 → 尝试其他路径（如 `/coding/v1/models`）
- 返回 `invalid_authentication_error` = 密钥问题
- 返回模型列表 = 配置正确

**3. 配置验证流程**
```bash
# 1. 测试连接
curl -H "Authorization: Bearer $KEY" $ENDPOINT/models

# 2. 确认返回
{"data":[{"id":"kimi-for-coding",...}]}

# 3. 应用配置
gateway config.patch

# 4. 自动重启验证
session_status
```

#### 问题与解决

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| 官方 API 验证失败 | 密钥非官方签发 | 识别为本地代理密钥 |
| 404 Not Found | 路径错误 | 使用 `/coding/v1` 而非 `/v1` |
| 密钥无效错误 | 字符转义问题 | 仔细核对密钥完整字符串 |

#### 后续建议

1. **文档化本地服务端点**
   - 记录所有本地代理服务的地址和路径
   - 保存各服务的认证方式和密钥来源

2. **标准化验证脚本**
   ```bash
   # 建议添加到 health_check.py
   def verify_kimi_coding():
       endpoint = "http://127.0.0.1:18899/coding/v1"
       key = config.models.providers.kimi-code.apiKey
       # 自动验证并报告状态
   ```

3. **配置版本控制**
   - 重大变更前自动备份
   - 记录变更时间和操作人
   - 保留回滚路径

---

*复盘记录由系统自动生成，用于积累运维经验*

---

### 2026-02-20: 高推理强度 + 75s 超时配置未生效（飞书/网页）排障闭环

#### 背景与目标
用户目标是将 OpenClaw 主模型推理强度设置为 `high`、超时设置为 `75s`，避免首 token 过久导致超时报错，并确认飞书频道与网页端都使用新配置。

#### 现场症状
1. 飞书频道仍表现为旧行为，怀疑配置未生效。
2. 网页端无法与 OpenClaw 正常对话。
3. 已修改全局配置，但实际会话仍像低推理或关闭推理。

#### 根因结论
1. **全局配置本身正确**：
   - `agents.defaults.thinkingDefault = high`
   - `agents.defaults.timeoutSeconds = 75`
   - 目标模型能力中 `reasoning = true`
2. **真正拦截点是会话级覆盖**：
   - 飞书会话存在 `thinking = off` 的 session override，优先级高于全局默认。
3. **运行环境存在服务冲突**：
   - `openclaw.service` 与 `openclaw-gateway.service` 同时启用，重复拉起网关，日志出现端口占用（`Port 18789 is already in use`）。
4. **入口误判导致“网页不可对话”错觉**：
   - `:18789` 才是 OpenClaw 控制界面。
   - `:5678` 是旧的/无关页面（Situation Monitor）。

#### 配置优先级（必须牢记）
`inline directive > session override > global default > model fallback`

只改全局默认而不清理 session override，会出现“配置看起来对，运行却不对”。

#### 标准化排障流程（SOP）
1. **先看静态配置是否达标**
   - 检查 `~/.openclaw/openclaw.json`：
   - `agents.defaults.thinkingDefault` 是否为 `high`
   - `agents.defaults.timeoutSeconds` 是否为 `75`
   - 主模型 `capabilities.reasoning` 是否为 `true`
2. **再看运行时日志是否按预期下发**
   - 关键检索：
   - `thinking`
   - `timeout`
   - `dispatch`
   - `first token`
3. **检查会话级覆盖**
   - 针对目标渠道（飞书）与目标会话，检查 session 文件/状态中是否存在 `thinking=off` 或其他覆盖项。
   - 若存在，移除或改为 `high`。
4. **排除服务冲突和端口抢占**
   - 只保留一个网关 systemd 单元。
   - 确认 `18789` 只有一个进程监听。
5. **确认访问入口正确**
   - 仅以 OpenClaw 实际 UI/网关端口验证，不使用历史监控页端口做结果判断。
6. **重启后做端到端验证**
   - 网页发起一次长推理请求。
   - 飞书同一会话再测一次，观察是否仍被 session override 覆盖。

#### 修复动作模板
```bash
# 1) 备份配置
cp ~/.openclaw/openclaw.json ~/.openclaw/openclaw.json.backup_$(date +%Y%m%d_%H%M%S)

# 2) 校验关键默认项
jq '.agents.defaults | {thinkingDefault, timeoutSeconds}' ~/.openclaw/openclaw.json

# 3) 校验模型是否支持 reasoning
jq '.models.providers' ~/.openclaw/openclaw.json | grep -n "reasoning"

# 4) 检查冲突服务
systemctl status openclaw.service --no-pager
systemctl status openclaw-gateway.service --no-pager

# 5) 检查端口占用
ss -lntp | grep 18789

# 6) 查看日志关键字
journalctl -u openclaw-gateway.service -n 300 --no-pager | grep -Ei "thinking|timeout|dispatch|Port 18789|first token"
```

#### 飞书专项检查清单
1. 先确认路由到的 agent 与 accountId 匹配（避免“看似配置问题，实为路由错误”）。
2. 再确认该会话是否残留 `thinking=off`。
3. 对同一会话做二次请求，对比日志中 `thinking` 字段是否已转为 `high`。
4. 若仍异常，排查上游模型可用性（如 provider timeout、rate limit），与配置生效问题分离判断。

#### 网页不可对话专项检查清单
1. 核对访问地址是否为 OpenClaw 网关真实端口。
2. 检查是否误进旧监控页面。
3. 检查网关日志中是否有会话创建/消息接收/dispatch 记录。
4. 如有请求但无回复，再看模型上游错误（timeout / cooldown / rate_limit）。

#### 多轮工具调用能力验证流程
1. 准备一个需要至少 2 轮工具调用的问题（例如：先查配置，再查日志，再给结论）。
2. 观察单次会话内是否出现连续工具调用链，并能基于前一次结果继续。
3. 验证输出是否包含：
   - 工具调用步骤顺序
   - 中间结果引用
   - 最终可执行结论
4. 若中途中断，优先检查：
   - 会话 `thinking` 是否被降级/关闭
   - timeout 是否过短
   - 模型 provider 是否出现短时不可用

#### 预防性机制
1. **单服务原则**：网关只保留一个 systemd unit，杜绝重复拉起。
2. **会话覆盖巡检**：定期扫描 session override，清理 `thinking=off` 等历史残留。
3. **端口真值表**：在团队文档固定“功能端口映射”，避免把旧监控页当业务入口。
4. **四段式验证**：配置值正确 -> 运行日志正确 -> 会话覆盖正确 -> 渠道实测正确。
5. **将上游不稳定与配置问题分离**：provider timeout/rate_limit 需单独统计，不与“配置未生效”混为一类。


### 2026-03-24: 微信渠道路由绑定排障

#### 问题现象
微信消息发给 writer-agent（李子），但始终由 general-agent（汤子）接收回复。

#### 根因（三层叠加）

**1. Binding 精度不够（最根本）**
`openclaw-weixin → writer-agent` 的绑定只有 `match.channel`，没有 `match.accountId`，
走的是 `byAnyAccount`（通配）层。路由优先级：
```
binding.peer > binding.account（精确）> binding.channel（通配）> default
```
通配层优先级低，有残留 session 时会被跳过直接走 default。

**2. Session Reuse 抢路由**
`general-agent:main` 历史上接过微信 DM，`origin.provider = openclaw-weixin` 被写入 `sessions.json`。
`dmScope=main` 时新消息会直接复用这个 main session，**不重走 bindings**。
手动删 sessions.json 条目治标不治本——新消息一来立刻重建。

**3. Config Invalid 让 Gateway 用旧缓存**
排障过程中误加了 `log.level=debug`（OpenClaw 不支持该字段），
`openclaw config validate` 报 `Unrecognized key: log`，Gateway 静默跑旧配置，
修改的 accountId 精确绑定完全没生效。

#### 正确修复步骤

```python
import json
from pathlib import Path
p = Path('/root/.openclaw/openclaw.json')
cfg = json.loads(p.read_text())
for b in cfg['bindings']:
    if b['agentId'] == 'writer-agent' and b['match'].get('channel') == 'openclaw-weixin':
        b['match']['accountId'] = '662ccb2d58b9-im-bot'  # 微信账号的 accountId
p.write_text(json.dumps(cfg, ensure_ascii=False, indent=2))
```

然后：
```bash
# 验证配置合法
openclaw config validate

# 热重载 Gateway（systemd 未安装时用 HUP）
kill -HUP <openclaw_pid> <openclaw-gateway_pid>
# 两个进程都要打，用 ps aux | grep openclaw 找 PID
```

#### 通用规律与防范

| 规律 | 说明 |
|------|------|
| **channel 绑定必须加 accountId** | 仅凭 `match.channel` 的通配绑定，在有残留 main session 时会被 session reuse 覆盖 |
| **config validate 前置** | 每次修改 openclaw.json 后必须先 validate，再 HUP；invalid config 不会报错只会静默用旧配置 |
| **HUP 打两个进程** | `openclaw`（父进程）和 `openclaw-gateway`（子进程）都要发 SIGHUP |
| **accountId 查法** | 微信 accountId 在 `~/.openclaw/openclaw-weixin/accounts/` 目录下的 json 文件名（去掉 .json）或 `openclaw agents list --bindings` 里显示的值 |
| **session reuse 判断** | `agents/<agent>/sessions/sessions.json` 里 `agent:<id>:main` 的 `origin.provider` 若是 `openclaw-weixin`，说明被微信会话劫持 |
