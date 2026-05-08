# Browser Use 集成参考

## 核心技术特性

### 1. 视觉优先架构

**技术原理**：
- 弃用 Playwright DOM selector
- 改用 Chrome DevTools Protocol (CDP) 直接控制浏览器
- 截图 + 视觉坐标定位，不依赖 DOM 结构

**Token 优化**：
```
传统方案：完整 DOM 树（10,000+ tokens）
Browser Use：截图 + 简化 DOM（~1,000 tokens）
节省：50%
```

**优势**：
- UI 变化不影响执行
- 反爬虫检测困难（行为像真人）
- 自我修复能力强

### 2. 最小集成示例

```python
from browser_use import Agent
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

agent = Agent(
    task="去京东搜索 iPhone 15，找到最便宜的那个",
    llm=client,
    model="gpt-4o"
)

result = agent.run()
```

### 3. 依赖管理注意事项

**已知冲突**：
- `browser-use==0.12.0` 要求 `openai==2.16.0`
- `langchain-openai` 要求 `openai>=2.26.0`
- **解决方案**：不使用 langchain-openai，直接用 openai 库

**安装命令**：
```bash
pip install browser-use==0.12.0 --break-system-packages
```

### 4. 自我修复机制

**执行流程**：
```
1. 截图识别目标位置
2. 执行动作（点击/输入）
3. 截图验证结果
4. 失败 → 重新识别 → 重试
5. 成功 → 继续下一步
```

**应用场景**：
- 动态页面爬取
- 需要验证码的网站
- UI 频繁变化的系统
- 反爬虫严格的网站

### 5. 与 OpenClaw 集成建议

**Token 优化组合**：
- Prompt Caching（缓存通用指令）
- 视觉优先（减少 DOM 传输）
- 增量更新（只传变化部分）
- **预期效果**：在现有 97.8% 节省基础上再减 50%

**Skill 设计模式**：
- 加入「执行 → 验证 → 重试」闭环
- 失败时自动触发重试（最多 3 次）
- 记录执行日志到 MEMORY.md

## 参考资料

- 原文：https://mp.weixin.qq.com/s/j79Fg15Mq9i_rwzjVAK7jg
- GitHub：anthropics/browser-use
- 版本：0.12.0