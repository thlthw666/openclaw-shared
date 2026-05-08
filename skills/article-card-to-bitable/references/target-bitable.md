---
description: article-card-to-bitable v2 固定写入目标。主路径为“信息主表 + 五个扩展表”，并保留“知识晶体库”单表兼容写法。
---

# Target Bitable（v2）

固定 App：
- app_token: `MUo2b8dUraIN41szXhQcMPtznFd`
- URL: `https://tanghailin.feishu.cn/base/MUo2b8dUraIN41szXhQcMPtznFd`

## 一、主路径：主表 + 扩展层

### 1) 信息主表（索引骨架主表）
- table_name: `信息主表`
- table_id: `tblc4fwXuEssRPnQ`
- view_id: `vewKKHR3qm`

#### 字段映射
| 字段名 | 类型 | 写入规则 |
|---|---|---|
| 标题 | 文本 / 主字段 | 写结构化卡片标题 |
| 来源类型 | 单选 | 固定写 `文章` |
| 来源链接 | 超链接 | 写原文 URL |
| 作者/出处 | 文本 | 有则写，没有留空 |
| 获取日期 | 日期时间 | 优先写文章发布时间；没有则抓取当天北京时间零点 |
| 核心结论 | 文本 | 写六个不变量里的 `核心判断` |
| 关键信息点 | 文本 | 写 `关键证据` 聚合文本 |
| 可执行动作 | 文本 | 写 `行动启示` 聚合文本 |
| 标签 | 多选 | 从 `three_level_tags` 一级标签映射到：方法论 / 产品 / 运营 / 技术 / 商业 / 认知 / 内容 / 待验证 |
| 状态 | 单选 | 固定写 `已提炼` |
| 相关项目 | 文本 | 默认留空 |
| 已沉淀 | 复选框 | 默认 `false` |
| 复盘结论 | 文本 | 默认留空 |

### 2) 扩展层数据表

#### 证据表
- table_id: `tbl0pGbmdpQL7XaP`
- view_id: `vewUAuFiiu`
- 字段：`父标题` / `父链接` / `证据序号` / `证据类型` / `证据内容`

#### 案例表
- table_id: `tbl68TviMf8pBPUL`
- view_id: `vewjSY83h6`
- 字段：`父标题` / `父链接` / `案例序号` / `案例标题` / `案例内容` / `案例启示`

#### 逻辑表
- table_id: `tblLJgAZOcOgX5aG`
- view_id: `vewUYtBEpc`
- 字段：`父标题` / `父链接` / `逻辑序号` / `逻辑节点` / `前后关系`

#### 行动表
- table_id: `tbldsLsXu7pdpMCS`
- view_id: `vewyi4sp0y`
- 字段：`父标题` / `父链接` / `动作序号` / `行动内容` / `指标/结果`

#### 边界表
- table_id: `tbl1cNi29Ga8gTW8`
- view_id: `vewslOGDfa`
- 字段：`父标题` / `父链接` / `边界序号` / `边界内容` / `失效触发`

## 二、兼容路径：知识晶体库单表

当扩展层写入失败、权限不足，或用户明确要求继续沿用单表卡片模式时，退化写入：

- table_name: `知识晶体库 (本体涌现版)`
- table_id: `tblTMDBubZT55uiq`
- view_id: `vewCIkf2SP`

#### 字段映射
| 字段名 | 类型 | 写入规则 |
|---|---|---|
| 卡片类型 | 单选 / 主字段 | 写前台卡型 |
| 核心标题 | 文本 | 写结构化卡片标题 |
| 三级标签 | 文本 | `一级/二级/三级` |
| 核心内容摘要 | 文本 | 写 `核心判断 + 逻辑链首条 + 关键证据首条` 的压缩摘要 |
| 数据/案例/观点精华 | 文本 | 写 `关键证据 / 逻辑链 / 案例锚点 / 行动启示 / 边界条件` 聚合文本 |
| 知识网链接 (求道/求适/求计/求通) | 文本 | 原样写入 |
| 原文链接 | 文本 | 原文 URL |
| 状态/优先级 | 单选 | 固定写 `待处理` |

## 三、旧表（已废弃，仅保底兼容）

> 不再作为 v2 主写入目标，仅供旧流程兜底。

- table_name: `数据表`
- table_id: `tblnciGf7pyQNLLU`

## 四、推荐写入顺序

1. 先写 `信息主表`
2. 再按需批量写 `证据表 / 案例表 / 逻辑表 / 行动表 / 边界表`
3. 若扩展层失败但主表成功，可回退补写 `知识晶体库 (本体涌现版)` 单表，避免信息完全丢失

## 五、脚本输出字段约定

`extract_cards.py parse-card` / `extract_cards.py extract` 现默认输出：

- `bitable_main_fields` → 对应 `信息主表`
- `bitable_extension_records.evidence` → 对应 `证据表`
- `bitable_extension_records.cases` → 对应 `案例表`
- `bitable_extension_records.logic` → 对应 `逻辑表`
- `bitable_extension_records.actions` → 对应 `行动表`
- `bitable_extension_records.boundaries` → 对应 `边界表`
- `bitable_card_fields` → 对应 `知识晶体库 (本体涌现版)`
- `bitable_legacy_fields` → 对应旧 `数据表`
