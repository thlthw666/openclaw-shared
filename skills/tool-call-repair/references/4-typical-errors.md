# 4 类典型错误

来自文章《DeepSeek V4 Pro「6/10 次击败 Opus 4.7」！开发者怒揭真相》

## 1. Optional 字段传 null

**问题**: optional 字段传了 null,但 schema 期望的是「省略这个字段」

**修复**: 删除值为 null 的 optional 字段

```python
if field.optional and value is None:
    del result[field.name]
```

## 2. 数组类型收到字符串

**问题**: 本该输出数组,模型却给了一个 JSON 字符串

**修复**: 将字符串包装成单元素数组

```python
if schema.type == "array" and isinstance(value, str):
    result[field.name] = [value]
```

## 3. 数组类型收到空对象

**问题**: schema 要数组,模型塞了一个空对象 `{}` 占位

**修复**: 将空对象替换为空数组

```python
if schema.type == "array" and value == {}:
    result[field.name] = []
```

## 4. 数组类型收到裸字符串

**问题**: schema 要数组,模型直接给了一个裸字符串

**修复**: 将裸字符串包装成单元素数组

```python
if schema.type == "array" and isinstance(value, str):
    result[field.name] = [value]
```

## 核心观点

- **Tool Confusion > Capability Gap**: 模型能力一直都有,关键在格式契约
- **validate-then-repair > preprocess-then-validate**: 先验证报错,再精准修复
