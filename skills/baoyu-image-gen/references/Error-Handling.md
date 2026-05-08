---
title: "Error Handling"
description: "常见错误类型与重试/降级处理策略"
---

## Error Handling

## Error Handling

- Missing API key → error with setup instructions
- Generation failure → auto-retry up to 3 attempts per image
- Invalid aspect ratio → warning, proceed with default
- Reference images with unsupported provider/model → error with fix hint
