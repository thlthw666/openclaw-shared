# Dinox 六代理共享知识库 · 操作手册

> P0 | 创建：2026-03-30 | 维护：tech-explorer-agent

## 卡片盒信息

- **名称**：六代理共享知识库
- **ID**：`019d3dd9-30ce-76c1-9597-af7ef984be61`
- **用途**：6个AI代理动态共享文件夹，长期价值内容自动归档

## 代理前缀

| 代理 | 前缀 |
|------|------|
| tech-explorer-agent | `TE` |
| stock-analyst-agent | `SA` |
| writer-agent | `WR` |
| cognitive-agent | `CO` |
| trend-agent | `TR` |
| general-agent | `GE` |

## 命名规范

```
[前缀]-[YYYYMMDD]-[主题关键词]
示例：TE-20260330-AI人物信息源图谱
```

## 常用命令（复制即用）

```bash
# 写入新笔记（当前 CLI 用 --boxes，不是 --zettel_boxes）
dinox note create \
  --title '[前缀]-[日期]-[主题]' \
  --content '@/path/to/file.md' \
  --type note \
  --boxes '六代理共享知识库'

# 列出卡片盒所有笔记（当前 CLI 用 --boxes，不是 --box）
dinox note search '' --offline --boxes '六代理共享知识库'

# 按关键词搜索
dinox note search '关键词' --offline --boxes '六代理共享知识库'

# 按代理前缀搜索
dinox note search 'SA-' --offline --boxes '六代理共享知识库'

# 读取完整内容
dinox note detail <note_id>

# 更新已有笔记的归属卡片盒
dinox note update <note_id> --boxes '六代理共享知识库'
```

## 准入规则（强制）

只有满足“长期复用价值”的内容才能进入正式共享库。允许入库的典型类型：
- 深度研究报告
- 市场/行业分析结论卡
- 长期有效的工具手册 / SOP
- 结构化知识卡（术语、框架、方法、人物图谱）
- 经整理后的文章精华卡，不是原始抓取稿

以下内容**禁止**直接写入正式共享库：
- `TEST` / `TMP` / smoke test / 临时验证条目
- 单次扫描日报、一次性巡检快照、纯运行日志
- 阶段汇报、过程回执、未收口的项目周报
- 只有几段话的 stub / 提纲 / 半成品
- 仅用于证明“写入成功”的占位文档

## 写入后验收（强制）

写入 Dinox 成功后，不算完成；必须至少再做一次回读验收：
1. `dinox note detail <note_id>` 能正常读出正文；
2. 标题不含 `TEST` / `TMP` / `DELETE` 等测试标记；
3. 正文是完整知识卡，而不是阶段流水账或残缺 stub；
4. 内容最少要覆盖：主题、结论/用途、关键结构或方法、复用场景；
5. 能说明来源文件或来源主题，便于后续追溯。

## 注意事项

- `--tags` 参数需标签预先存在，创建时**跳过**此参数
- 同主题更新用 `dinox note update`，不要重复新建
- `dinox` 和 `dino` 命令等效（wrapper）
- 若内容不确定是否够格，先放本地 `reports/` 或待审盒，不要直接污染正式共享库
