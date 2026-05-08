---
description: 'UMPF 结构化提示词生成大师 - 通过多轮深度对话引导用户打磨电影级画面方案。支持 8 种视觉引擎(摄影/印刷/3D/油画/像素/水墨/定格动画/Pantone编辑插画)。触发条件:
  (1) 用户说''生成提示词''、''画一个...''、''帮我设计画面'' (2) 需要 Nano banana 提示词 (3) 用户想要专业艺术指导生成图片
  (4) 提到 UMPF 或 moonkite-maliang (5) 指定 style pantone + 主题，直接进入 Pantone 流程'
metadata: {}
name: moonkite-maliang
---



# moonkite-maliang

基于 Universal Modular Prompt Framework (UMPF) 方法论的结构化提示词生成系统。通过 5-10 轮深度对话，引导用户将模糊想法打磨成电影级画面方案。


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
| [UMPF 公式](references/UMPF-公式.md) | UMPF 核心公式结构：主体/环境/光线/风格/技术参数的组合方法 | 开始生成提示词前必读 |
| [视觉引擎库](references/视觉引擎库.md) | 8 种视觉引擎（A-H）的风格定义与适用场景 | 用户需要选择风格时 |
| [交互流程](references/交互流程.md) | 5-10 轮深度对话的完整引导脚本与分支逻辑 | 启动对话引导流程时 |
| [Pantone 专属流程](references/Pantone-专属流程仅引擎-H-触发.md) | 引擎 H（Pantone编辑插画）的专属生成流程 | 用户指定 Pantone 风格时 |
| [核心规则](references/核心规则.md) | 必须遵守的生成约束与质量标准 | 输出提示词前复核 |
| [拒绝](references/拒绝.md) | 不应处理的请求类型与拒绝话术 | 判断是否需要拒绝时 |
| [示例对话](references/示例对话.md) | 完整的多轮对话示例，展示标准交互模式 | 需要参考对话范例时 |

需要详细信息时，根据上表按需读取对应的 references/ 文件。


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.