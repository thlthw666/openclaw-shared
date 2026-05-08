# OpenClaw 工具调用 Harness 审计报告

**生成时间**: 2026-05-05 08:15:54  
**审计范围**: /usr/lib/node_modules/openclaw

---

## 📊 审计摘要

- **总检查项**: 6
- **发现实现**: 6 (100.0%)
- **缺失实现**: 0 (0.0%)

---

## 🔍 详细检查结果

### ✅ JSON Schema 验证机制

**状态**: found
**检查文件数**: 21850
**发现模式**: 306 个
**匹配文件**: 274 个

**示例文件**:
- `dist/config-schema-CBtJ4osk.js`
- `dist/setup.plugin-config-BkCuwGhl.js`
- `dist/loader--FR-1ZCZ.js`

---

### ✅ Optional 字段处理

**状态**: found
**检查文件数**: 10925
**发现模式**: 747 个
**匹配文件**: 689 个

**示例文件**:
- `dist/manifest-registry-CXpW6f0a.js`
- `dist/runtime-shared-DPvHwujJ.js`
- `dist/dist-DS2D_iUu.js`

---

### ✅ 数组类型处理

**状态**: found
**检查文件数**: 10925
**发现模式**: 4711 个
**匹配文件**: 2533 个

**示例文件**:
- `dist/setup-core-iox8fqvO.js`
- `dist/memory-embedding-provider-runtime-CGzU3_BQ.js`
- `dist/status.agent-local-BmBBFw08.js`

---

### ✅ 错误恢复机制

**状态**: found
**检查文件数**: 21850
**发现模式**: 3256 个
**匹配文件**: 2780 个

**示例文件**:
- `dist/status-message-4JqrTkil.js`
- `dist/doctor-config-preflight-cXksRWC2.js`
- `dist/windows-command-Cit4MnND.js`

---

### ✅ 多轮工具调用支持

**状态**: found
**检查文件数**: 10925
**发现模式**: 158 个
**匹配文件**: 127 个

**示例文件**:
- `dist/action-log-sGJnOXQQ.js`
- `dist/session-transcript-repair-D9T_omS-.js`
- `dist/runtime-entry-E00TPeAl.js`

---

### ✅ 模型格式适配

**状态**: found
**检查文件数**: 21850
**发现模式**: 272 个
**匹配文件**: 252 个

**示例文件**:
- `dist/agent-harness-runtime-CpgGKKoD.js`
- `dist/provider-auth-ref-x1jwAZs7.js`
- `dist/channel.runtime--9uZPcUw.js`

---

## 💡 改进建议


### 参考文章核心观点

- **Tool Confusion > Capability Gap**: 模型能力一直都有，关键在格式契约
- **validate-then-repair > preprocess-then-validate**: 先验证报错，再精准修复
- **4 类典型错误**: optional 字段、数组类型、空对象、裸字符串
- **同一模型不同平台**: 成功率能差 9 倍 (35% vs 4%)

---

**下一步**: 执行 WO-TC-102 分析历史失败日志
