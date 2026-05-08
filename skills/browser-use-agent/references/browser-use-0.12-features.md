# Browser Use 0.12 核心特性

## 技术革新

### 1. 弃用 Playwright，改用 CDP
- **Chrome DevTools Protocol (CDP)**：直接控制浏览器
- **视觉优先**：不依赖 DOM selector
- **Token 减半**：截图 + 简化 DOM

### 2. 视觉识别 + 坐标点击
```
传统方案：
1. 获取完整 DOM 树（10,000+ tokens）
2. LLM 分析 DOM 结构
3. 生成 selector（如 #button-submit）
4. 执行点击

Browser Use 0.12：
1. 截图（1 张图 = ~1,000 tokens）
2. LLM 视觉识别目标位置
3. 直接点击坐标（x, y）
4. Token 用量减半
```

### 3. 自我修复机制
```
执行动作 → 截图验证 → 判断是否成功 → 失败则重试
```

## 使用场景

### 1. 反爬虫绕过
- 真人操作模拟（鼠标轨迹 + 随机延迟）
- 不依赖 DOM（检测不到自动化特征）
- 自适应（UI 变了也能识别）

### 2. 验证码处理
- 视觉识别验证码位置
- 自动点击/输入
- 失败自动重试

### 3. 动态页面
- 不依赖 DOM 结构
- 截图识别目标
- 自适应 UI 变化

## Token 优化策略

1. **截图压缩**：只传关键区域
2. **简化 DOM**：只传可交互元素
3. **增量更新**：只传变化部分

## 参考资料
- 官方文档：https://github.com/browser-use/browser-use
- 技术文章：https://mp.weixin.qq.com/s/j79Fg15Mq9i_rwzjVAK7jg
