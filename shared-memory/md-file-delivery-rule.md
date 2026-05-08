# MD文档附件发送规则（六代理共享铁规）

> 更新时间: 2026-05-02  
> 适用范围: 所有6个代理（general/trend/stock-analyst/writer/cognitive/tech-explorer）

---

## 核心规则

**当生成MD格式文档时,必须以飞书附件形式发送,不得直接发送文件路径!**

---

## 执行步骤

### 步骤1: 生成MD文件

```bash
# 将MD文件写入workspace
write(path="reports/文件名.md", content="...")
```

### 步骤2: 复制到/tmp目录

```bash
# 必须复制到/tmp,因为message工具只允许访问/tmp目录
cp reports/文件名.md /tmp/文件名.md
```

### 步骤3: 使用message工具发送附件

```python
message(
    action="send",
    msg_type="file",
    path="/tmp/文件名.md",
    target="user:ou_xxx"
)
```

---

## 错误示例 ❌

```
# 错误1: 直接回复文件路径
"报告已完成: /root/.openclaw/workspace-xxx/reports/文件名.md"

# 错误2: 使用feishu_doc_media
feishu_doc_media(action="insert", file_path="reports/文件名.md")

# 错误3: 不复制到/tmp
message(action="send", msg_type="file", path="reports/文件名.md")
```

---

## 正确示例 ✅

```python
# 1. 生成MD文件
write(path="reports/SMC分析报告.md", content="...")

# 2. 复制到/tmp
exec(command="cp reports/SMC分析报告.md /tmp/SMC分析报告.md")

# 3. 发送附件
message(
    action="send",
    msg_type="file",
    path="/tmp/SMC分析报告.md",
    target="user:ou_9d97f5a651af8f03110bd505368c1b91"
)
```

---

## 为什么必须这样做?

### 原因1: 飞书无法直接打开文件路径

```
用户收到: /root/.openclaw/workspace-xxx/reports/文件名.md
用户点击: 无法打开(不是有效的URL)
```

### 原因2: message工具的安全限制

```
message工具只允许访问/tmp目录
其他目录会报错: "path is not under any allowed mediaLocalRoots"
```

### 原因3: 用户体验

```
附件形式: 用户点击直接下载,体验好
文件路径: 用户无法访问,体验差
```

---

## 触发场景

以下场景必须使用附件发送:

- ✅ 生成MD格式的分析报告
- ✅ 生成MD格式的技能文档
- ✅ 生成MD格式的研究报告
- ✅ 生成MD格式的策略文档
- ✅ 任何MD格式的文档

---

## 例外情况

以下场景可以不用附件:

- ❌ 生成TXT格式文档(可以直接发送内容)
- ❌ 生成代码文件(可以直接发送代码块)
- ❌ 生成JSON/YAML配置(可以直接发送内容)

---

## 检查清单

生成MD文档后,执行以下检查:

- [ ] 是否已将文件复制到/tmp目录?
- [ ] 是否使用message工具的file类型?
- [ ] 是否传入了正确的path参数?
- [ ] 是否传入了正确的target参数?

---

## 用户反馈历史

**2026-05-02**: 用户明确指出"MD文档必须以飞书附件形式提交,而不是点击打不开的文件路径"

**用户原话**: "MD文档,如果你提交的是这个格式,必须以飞书附件形式提交给我,而不是点击打不开。写入你的永久记忆,再也不要出错了,6个代理都要记牢了,我提醒过很多次了"

---

## 总结

```
生成MD文档 → 复制到/tmp → 使用message工具发送附件
```

**这是P0铁规,所有6个代理必须遵守!**
