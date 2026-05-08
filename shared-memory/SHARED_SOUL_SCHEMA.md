# Shared Soul Schema（共享灵魂契约）

目标：跨代理共享“可复用结构化经验”，而非原始聊天文本。

## 共享什么
- 统一目标模板：任务目标、约束、成功标准
- 统一证据模板：来源、时间戳、可信等级
- 统一失败模板：失败原因、修复动作、复发条件
- 统一记忆模板：P0/P1/P2 生命周期

## 不共享什么
- 原始噪声对话
- 未验证猜测
- 高风险操作凭据

## 使用方式
1. 在 `records/` 新建记录文件，按模板填写 frontmatter。
2. 运行 `python3 scripts/shared_soul_guard.py --strict --report logs/shared-soul-guard.json`。
3. 通过后再在跨代理流程中引用。
