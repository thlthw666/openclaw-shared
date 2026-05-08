# OpenClaw Sessions 文件结构参考

## Session 目录结构

```
~/.openclaw/sessions/<agent-name>/
├── <session-id-1>/
│   ├── 1
│   ├── 2
│   ├── 3
│   └── ...
├── <session-id-2>/
└── ...
```

## Seq 文件（序列号文件）

每个 session 目录下的数字文件（1, 2, 3...）称为 seq 文件，记录 agent 的操作序列。

### 关键信息

- **文件名即序列号**：数字越大表示越新的操作
- **持续增长**：seq 号持续增长（如 131 → 142 → 148）表示 agent 在正常推进
- **停滞不前**：seq 号长时间不变（超过 30 分钟）可能表示真正卡住

### 常见内容模式

```
read_file: /tmp/llm_compile_request_*.txt
→ agent 正在读取编译请求

waiting for response file
→ agent 在等待 LLM 推理结果

write_file: ...
→ agent 正在写入文件
```

## 临时文件（skill-wiki-evolver 流程）

### 编译请求文件
```
/tmp/llm_compile_request_<timestamp>.txt
```
- 主会话写入，agent 读取
- 包含下一个需要编译的任务信息

### 响应文件
```
/tmp/llm_compile_response_<timestamp>.txt
```
- 主会话写入 LLM 推理结果
- agent 读取后继续下一步

## 诊断命令速查

### 查看最新 session
```bash
ls -lt ~/.openclaw/sessions/<agent-name>/ | head -5
```

### 读取最新 seq 文件
```bash
latest_seq=$(ls -t ~/.openclaw/sessions/<agent-name>/<session-id>/ | grep '^[0-9]' | head -1)
cat ~/.openclaw/sessions/<agent-name>/<session-id>/$latest_seq
```

### 检查进程状态
```bash
ps aux | grep <agent-name> | grep -v grep
```