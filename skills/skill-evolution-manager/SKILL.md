---
description: '专门用于在对话结束时，根据用户反馈和对话内容总结优化并迭代现有 Skills 的核心工具。它通过吸取对话中的"精华"（如成功的解决方案、失败的教训、特定的代码规范）来持续演进
  Skills 库。


  触发场景：用户需要管理、创建、搜索技能时


  关键词：skill、evolution、manager'
license: MIT
metadata: {}
name: Skill Evolution Manager
---



# Skill Evolution Manager

这是整个 AI 技能系统的"进化中枢"。它不仅负责优化单个 Skill，还负责跨 Skill 的经验复盘和沉淀。


## 输出格式

### 执行前准备

在执行核心功能前，先读取必要的上下文：
1. 检查相关配置文件
2. 读取用户偏好设置
3. 确认依赖项可用性



返回结构化结果，包含：
- 执行状态（成功/失败）
- 关键数据（根据具体功能而定）
- 错误信息（如有）
- 下一步建议（可选）


## 核心职责

1.  **复盘诊断 (Session Review)**：在对话结束时，分析所有被调用的 Skill 的表现。
2.  **经验提取 (Experience Extraction)**：将非结构化的用户反馈转化为结构化的 JSON 数据（`evolution.json`）。
3.  **智能缝合 (Smart Stitching)**：将沉淀的经验自动写入 `SKILL.md`，确保持久化且不被版本更新覆盖。

## 使用场景

**Trigger**: 
- `/evolve`
- "复盘一下刚才的对话"
- "我觉得刚才那个工具不太好用，记录一下"
- "把这个经验保存到 Skill 里"

## 工作流 (The Evolution Workflow)

### 1. Trajectory 日志记录（Hermes 机制，第一优先级）
每次工具调用后，主动调用 trajectory_logger 记录执行轨迹：
```python
from trajectory_logger import log
log(
    action="exec",
    params={"command": "ls -la"},
    observation="成功，返回12个文件",
    duration_ms=45,
    success=True,
)
```
所有 agent 共用 `/root/.openclaw/brain/.trajectories/` 日志（跨 agent 共享）。

### 2. 经验复盘 (Review & Extract) — Trajectory 优先
当用户触发复盘时，Agent 必须执行：
1. **查 Trajectory 日志**：运行 `python3 trajectory_reflect.py --days 7`，用 Action + Observation 日志提炼错误模式
2. **扫描上下文**：找出用户不满意的点（报错、风格不对、参数错误）
3. **定位 Skill**：确定是哪个 Skill 需要进化
4. **生成 JSON**：
    ```json
    {
      "preferences": ["用户希望下载默认静音"],
      "fixes": ["Windows 下 ffmpeg 路径需转义"],
      "trajectory_errors": ["exec timeout 3次，需增加 timeout"],
      "custom_prompts": "在执行前总是先打印预估耗时"
    }
    ```

> **核心原则：进化系统的质量，由它能触及的最深层真实数据决定。**
> Hermes Trajectory 日志（L1）> 聊天记录复盘（L2）> 评分报告（L3）> 印象判断（L4）。禁止用 L4 做进化依据。

### 3. 经验持久化 (Persist)
Agent 调用 `scripts/merge_evolution.py`，将上述 JSON 增量写入目标 Skill 的 `evolution.json` 文件中。
- **命令**: `python scripts/merge_evolution.py <skill_path> <json_string>`

### 4. 文档缝合 (Stitch)
Agent 调用 `scripts/smart_stitch.py`，将 `evolution.json` 的内容转化为 Markdown 并追加到 `SKILL.md` 末尾。
- **命令**: `python scripts/smart_stitch.py <skill_path>`

### 5. 跨版本对齐 (Align)
当 `skill-manager` 更新了某个 Skill 后，Agent 应主动运行 `smart_stitch.py`，将之前保存的经验"重新缝合"到新版文档中。

## 核心脚本

- `scripts/merge_evolution.py`: **增量合并工具**。负责读取旧 JSON，去重合并新 List，保存。
- `scripts/smart_stitch.py`: **文档生成工具**。负责读取 JSON，在 `SKILL.md` 末尾生成或更新 `## User-Learned Best Practices & Constraints` 章节。
- `scripts/align_all.py`: **全量对齐工具**。一键遍历所有 Skill 文件夹，将存在的 `evolution.json` 经验重新缝合回对应的 `SKILL.md`。
- `trajectory_logger.py`: **Trajectory 记录器**（位于 brain-maintenance/scripts/）。所有 agent 共享的跨 agent 执行轨迹日志。
- `trajectory_reflect.py`: **Trajectory 复盘工具**。用 Action + Observation 日志生成错误模式分析。

## 与 brain-maintenance 的关系

skill-evolution-manager 管理 **skill 层**的进化，brain-maintenance 管理 **brain 层**的进化。

两者共同受达尔文进化机制驱动：
```
skill-evolution-manager（skill 层进化）
  → confirmed pattern
  → 写入 brain/concepts/
  → 成为跨 agent 共享知识

brain-maintenance（brain 层进化）
  → ingest / snapshot / lint / trajectory
  → log.md 记录
  → 反哺 skill 进化
```

统一评分入口：`darwin_score.py`（skill 进化 + brain 进化 + Trajectory 复盘 + 棘轮纪律 四维）

---

## 最佳实践

- **不要直接修改 SKILL.md 的正文**：除非是明显的拼写错误。所有的经验修正应通过 `evolution.json` 通道进行，这样可以保证在 Skill 升级时经验不丢失。
- **多 Skill 协同**：如果一次对话涉及多个 Skill，请依次为每个 Skill 执行上述流程。
- **Trajectory 记录要主动**：每次重要工具调用后立即记录，不要等到复盘时再补。


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。



---

## 延伸阅读：Wiki 知识库

本技能配备了持续进化的知识库，详见 [wiki/index.md](wiki/index.md)。

**核心内容**：
- [Concepts](wiki/compiled/concepts/): 1 条
- [Patterns](wiki/compiled/patterns/): 1 条
- [Anti-Patterns](wiki/compiled/anti-patterns/): 1 条
- [Best-Practices](wiki/compiled/best-practices/): 1 条

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.