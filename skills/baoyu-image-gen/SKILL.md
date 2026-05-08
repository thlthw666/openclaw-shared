---
description: AI image generation with OpenAI, Google, OpenRouter, DashScope, Jimeng,
  Seedream and Replicate APIs. Supports text-to-image, reference images, aspect ratios,
  and batch generation from saved prompt files. Sequential by default; use batch parallel
  generation when the user already has multiple prompts or wants stable multi-image
  throughput. Use when user asks to generate, create, or draw images.
metadata:
  openclaw:
    homepage: https://github.com/JimLiu/baoyu-skills#baoyu-image-gen
    requires:
      anyBins:
      - bun
      - npx
name: baoyu-image-gen
version: 1.56.3
---


# baoyu-image-gen

Official API-based image generation. Supports OpenAI, Google, OpenRouter, DashScope (阿里通义万象), Jimeng (即梦), Seedream (豆包) and Replicate providers.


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


## 参考文档索引

| 文档 | 描述 | 何时读取 |
|------|------|----------|
| [Script Directory](references/Script-Directory.md) | 脚本所在目录路径与调用方式 | 需要知道脚本位置时 |
| [Step 0: Load Preferences](references/Step-0-Load-Preferences-BLOCKING.md) | 执行前必须完成的偏好加载流程（阻塞步骤） | 每次生图前必读 |
| [Usage](references/Usage.md) | 完整命令行用法、参数示例与多场景调用方式 | 不确定如何调用时 |
| [Options](references/Options.md) | 所有 CLI 选项及默认值说明 | 需要查具体参数时 |
| [Environment Variables](references/Environment-Variables.md) | API Key 等环境变量配置说明 | 配置新 provider 时 |
| [Model Resolution](references/Model-Resolution.md) | 模型名解析规则、别名映射与 provider 路由逻辑 | 切换模型或排查模型问题时 |
| [Provider Selection](references/Provider-Selection.md) | 各 provider 优先级与选择策略 | 需要指定 provider 时 |
| [Quality Presets](references/Quality-Presets.md) | low/medium/high/ultra 质量预设对应参数 | 需要调整生图质量时 |
| [Aspect Ratios](references/Aspect-Ratios.md) | 支持的宽高比列表与各 provider 兼容性 | 需要指定图片比例时 |
| [Generation Mode](references/Generation-Mode.md) | 单图/批量/并行模式说明与适用场景 | 需要批量生图时 |
| [Error Handling](references/Error-Handling.md) | 常见错误类型与重试/降级策略 | 生图失败排查时 |
| [Extension Support](references/Extension-Support.md) | 扩展插件支持说明 | 需要扩展功能时 |

需要详细信息时，根据上表按需读取对应的 references/ 文件。


## Out of Scope

本技能**不适用**于以下场景：
- 需要实时交互或人工判断的复杂决策
- 超出技能明确定义范围的任务
- 需要其他专用技能或工具的场景

遇到不适用场景时，应主动告知用户并推荐合适的替代方案。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.