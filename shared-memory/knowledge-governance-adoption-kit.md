# 6 代理知识治理基线接入包

状态：active
日期：2026-04-19

## 目标
给其他代理一个可直接接入的最小包，让它们不是“知道有这套基线”，而是能按清单把基线缝进自己的启动规则、知识写入规则与维护流程里。

## 一、接入顺序
### Step 1. 启动时读取共享基线
每个代理启动时至少应读取：
- `/root/.openclaw/shared-memory/knowledge-governance-baseline.md`
- `/root/.openclaw/shared-memory/knowledge-governance-baseline.abstract.md`

### Step 2. 在本代理 AGENTS.md 中加入最小约束
建议加入如下口径：

```md
## 共享知识治理基线（必读）
启动时读取：
- /root/.openclaw/shared-memory/knowledge-governance-baseline.md
- /root/.openclaw/shared-memory/knowledge-governance-baseline.abstract.md

知识写入时遵守：
- 先判断边界
- 先写 packet
- 再走 intake / merge / projection
- 不直写 canonical
- 高价值 Query 命中规则时，允许进入 packet 候选
```

### Step 3. 在本代理技能/流程里加入四个判断
1. 这是系统治理还是长期知识？
2. 这是新 topic 还是旧 topic 的补充？
3. 这是过程噪声还是可复用结论？
4. 这次回答是否满足高价值 Query 回流条件？

## 二、最小接入能力
若一个代理要算“已接入共享治理基线”，至少应具备：
- 边界表入口
- packet-first 口径
- 不直写 canonical 的约束
- 高价值 Query 可进入 packet 候选
- 至少一条 lint / review 检查口径

## 三、推荐接入材料
### 必接
- 共享基线主文档
- 共享基线摘要文档

### 推荐接
- 边界表
- runbook
- ingestion gate
- lint/review protocol
- query gate
- query candidate 入口

## 四、接入完成判定
满足以下 5 条，视为接入完成：
1. 启动规则已声明读取共享基线
2. 知识写入规则已声明 packet-first
3. 已声明不直写 canonical
4. 已声明高价值 Query 回流口径
5. 已形成至少一条可复查的治理检查动作

## 五、不要怎么接
- 不要只把共享基线链接贴过去就算完成
- 不要只同步文档，不同步行为规则
- 不要让所有代理共用同一份正文模板
- 不要为了统一而牺牲各代理领域差异

## 六、一句话口径
共享的是治理方式，不是所有代理都写成同一篇文章。
