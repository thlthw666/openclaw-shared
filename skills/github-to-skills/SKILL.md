---
description: Automated factory for converting GitHub repositories into specialized
  AI skills. Use this skill when the user provides a GitHub URL and wants to "package",
  "wrap", or "create a skill" from it. It automatically fetches repository details,
  latest commit hashes, and generates a standardized skill structure with enhanced
  metadata suitable for lifecycle management.
license: MIT
metadata: {}
name: github-to-skills
---



# GitHub to Skills Factory

This skill automates the conversion of GitHub repositories into fully functional AI skills.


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


## Core Functionality

1. **Analysis**: Fetches repository metadata (Description, README, Latest Commit Hash).
2. **Scaffolding**: Creates a standardized skill directory structure.
3. **Metadata Injection**: Generates `SKILL.md` with extended frontmatter (tracking source, version, hash) for future automated management.
4. **Wrapper Generation**: Creates a `scripts/wrapper.py` (or similar) to interface with the tool.

## Usage

**Trigger**: `/GitHub-to-skills <github_url>` or "Package this repo into a skill: <url>"

### Required Metadata Schema

Every skill created by this factory MUST include the following extended YAML frontmatter in its `SKILL.md`. This is critical for the `skill-manager` to function later.

```yaml
---
name: <kebab-case-repo-name>
description: <concise-description-for-agent-triggering>
# EXTENDED METADATA (MANDATORY)
github_url: <original-repo-url>
github_hash: <latest-commit-hash-at-time-of-creation>
version: <tag-or-0.1.0>
created_at: <ISO-8601-date>
entry_point: scripts/wrapper.py # or main script
dependencies: # List main dependencies if known, e.g., ["yt-dlp", "ffmpeg"]
---
```

## Workflow

1. **Fetch Info**: The agent first runs `scripts/fetch_github_info.py` to get the raw data from the repo.
2. **Plan**: The agent analyzes the README to understand how to invoke the tool (CLI args, Python API, etc.).
3. **Generate**: The agent uses the `skill-creator` patterns to write the `SKILL.md` and wrapper scripts, ensuring the **extended metadata** is present.
4. **Verify**: Checks if the commit hash was correctly captured.

## Resources

- `scripts/fetch_github_info.py`: Utility to scrape/API fetch repo details (README, Hash, Tags).
- `scripts/create_github_skill.py`: Orchestrator to scaffold the folder and write the initial files.

## Best Practices for Generated Skills

- **Isolation**: The generated skill should install its own dependencies (e.g., in a venv or via `uv`/`pip`) if possible, or clearly state them.
- **Progressive Disclosure**: Do not dump the entire repo into the skill. Only include the necessary wrapper code and reference the original repo for deep dives.
- **Idempotency**: The `github_hash` field allows the future `skill-manager` to check `if remote_hash != local_hash` to trigger updates.


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.