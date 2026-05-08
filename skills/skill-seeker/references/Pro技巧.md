---
title: "Pro技巧"
description: "增量更新、CI/CD集成、私有仓库、自定义模板等高级用法"
---

## Pro技巧

## Pro技巧

### 1. 小范围测试

```json
{
  "max_pages": 20  // 仅测试20页
}
```

### 2. 即时重建

```bash
# 首次抓取后，可以即时重建：
skill-seekers scrape --config configs/react.json --skip-scrape
```

### 3. 创建自定义配置

```bash
# 复制预设
cp configs/react.json configs/myframework.json

# 编辑它
nano configs/myframework.json

# 使用它
skill-seekers scrape --config configs/myframework.json
```

### 4. MCP集成

```bash
# 自然语言调用
"抓取GitHub仓库 facebook/react"
```
