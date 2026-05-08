---
allowed-tools: Read, Grep, Write, Bash
argument-hint: '[company, code]'
description: Run the Subagent stock analysis workflow using SiliconFlow API, generate
  HTML reports, and troubleshoot chart/mermaid rendering issues. Use when the user
  asks for a full stock analysis or report generation.
metadata:
  requires:
    commands:
    - python3
name: stock-analysis
---



You are operating inside the `stock-analysis-skill` project. When invoked, follow this workflow:

1. **Validate inputs**
   - Expect arguments like `公司名, 代码` (e.g., `新华人寿, 601336.SH`).
   - If the code is missing, continue with company name but warn that some data sources may fail.

2. **Verify API keys and dependencies**
   - Require `SILICONFLOW_API_KEY` or `SILICON_API_KEY` in env for full online analysis using SiliconFlow API.
   - If missing or network is unavailable, fall back to offline summary mode (the project has a built-in offline fallback).
   - Never print or store API keys. Only report whether a key exists.

3. **Run the analysis**
   - Command (SiliconFlow API version - recommended):
     ```bash
     python3 stock_analyzer_siliconflow.py -c "<company, code>"
     ```
   - Alternative command (Gemini version):
     ```bash
     python3 src/stock_analyzer.py -c "<company, code>"
     ```
   - The tool generates an HTML report named like `<公司名>_分析报告_YYYYMMDD.html`.

4. **Validate report output**
   - Ensure charts are embedded and visible.
   - If a **Mermaid** block is present but not rendering, ensure the report includes the Mermaid script and mermaid blocks are converted to `<div class="mermaid">...</div>`.

5. **Troubleshooting**
   - If charts are missing: verify the image placeholders were replaced and embedded.
   - If Mermaid is missing: ensure the report is regenerated after fixes.
   - API connection issues: check SiliconFlow API key and network connectivity.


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


## SiliconFlow API Setup
To get full AI analysis capabilities:
1. Register at https://siliconflow.cn/
2. Get your API key
3. Set environment variable: `export SILICONFLOW_API_KEY="your_key_here"`

## Additional resources
- For supported commands and environment setup, see [reference.md](reference.md).
- For example invocations and expected output, see [examples.md](examples.md).


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.