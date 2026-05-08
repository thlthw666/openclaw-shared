# RESOLVER.md — Brain Filing Decision Tree

## Master Resolver

当需要为一个新实体/知识建档时，按以下顺序判断存放位置：

1. **是具体的人吗？** → `people/`（必须有 Canonical Slug：`名-姓.md`）
2. **是具体公司/组织吗？** → `companies/`
3. **是我在做的项目（有 repo/团队/规格说明）吗？** → `projects/`
4. **是我自己的原创想法/洞察吗？** → `originals/`
5. **是可教的思维框架/概念吗？** → `concepts/`
6. **是待实现的想法（没人做）吗？** → `ideas/`
7. **是公开内容（文章/视频/媒体）吗？** → `media/`
8. **是会议记录吗？** → `meetings/`
9. **不知道放哪？** → `inbox/`（是信号：schema 可能需要演化）

## MECE 原则
每个目录只放一种知识域，每个实体只有一个主目录。
但：实体页内部用 typed backlinks 展示所有关联面——人在 `people/`，但她的公司、她参与的项目、她的作品都可以从她的页面链接出去。

## 命名规则
- people: `名-姓.md`（全小写，空格变连字符）
- companies: `公司名.md`
- 有歧义时加辨识后缀：`david-liu-yc.md` vs `david-liu-acme.md`

## 每次建新页面之前必读
1. RESOLVER.md（本文件）
2. 目标目录的 README.md

---

## 当前 Brain 目录状态
- ✅ `people/` — 有内容
- ✅ `companies/` — 待填充
- ✅ `concepts/` — 有内容（LLM Wiki / Compiled Truth+Timeline / Entity Detection / Dream Cycle）
- ✅ `projects/` — 有内容（GBrain）
- ✅ `originals/` — 有内容（今日洞察）
- ⬜ `ideas/` — 待填充
- ⬜ `media/` — 待填充
- ⬜ `meetings/` — 待填充
