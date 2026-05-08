# Contract

## Inputs

### 1) prompt
自然语言描述，常见形式：
- “做一个 5/20 均线金叉主图”
- “生成一个 5/20 均线金叉副图”
- “给我一个 20 日突破选股公式”
- “做一个 20 日突破预警公式”

### 2) python
受限 Python / pandas 指标片段。当前接受：
- 简单变量赋值
- `rolling().mean()/sum()/max()/min()/std()`
- `ewm(span=...).mean()`
- `shift()` / `diff()`
- `np.where()`
- `ma()/ema()/ref()/hhv()/llv()/cross()` 这类可直译调用
- 布尔条件组合
- `df['close']` / `data.close` 等常见字段访问别名

### 3) pine
受限 Pine 子集。当前接受：
- `ta.sma / ta.ema / ta.sum / ta.highest / ta.lowest / ta.stdev`
- `ta.cross / ta.crossover / ta.crossunder`
- `close/high/low/open/volume`
- 简单 `input.int/input.float` 参数定义
- 简单布尔条件与历史引用（如 `close[1]`）

### 4) strategy-description
规则列表、文章摘要、伪代码。适合先抽成：
- 变量
- 趋势条件
- 触发条件
- 退出条件
- 近似项

## Formula Types

支持四类目标输出：
- `main_chart`：主图叠加线、买卖图标、状态线
- `sub_chart`：副图动量/状态线、买卖图标
- `screener`：条件选股终端输出（如 `XG:`）
- `alert`：预警终端输出（如 `ALERT:`）

默认按用户文本自动推断；也可通过 CLI `--formula-type` 强制指定。

## Outputs

脚本默认输出一个 JSON：
- `ok`: 是否通过静态校验
- `status`: `success / partial_success / unsupported`
- `mode`: prompt / python / pine / strategy-description / auto-resolved
- `pattern`: 命中的模式族
- `formula_type`: 实际输出类型
- `formula`: 可直接粘贴的通达信公式
- `params`: 参数字典
- `assumptions`: 假设列表
- `approximations`: 近似列表
- `warnings`: 风险提示
- `unsupported`: 不支持项
- `validation`: 校验结果（未来函数 / 未知函数 / 类型约束 / 样本保护）
- `normalized_source`: 归一化后的 Python/Pine 片段
- `selection_expr`: 选股终端表达式
- `alert_expr`: 预警终端表达式

## Generation policy

- 先识别模式，再渲染公式；不要直接让模型裸写整段通达信代码。
- 先构造统一状态机，再按公式类型渲染：
  - 主图：价格锚点 + 图标/文本
  - 副图：动量线/状态线 + 图标
  - 选股：`XG:` 终端
  - 预警：`ALERT:` 终端
- 每个模式至少包含：
  - 样本保护（例如 `BARSCOUNT`）
  - 状态条件
  - B/S 边沿信号
  - 类型匹配的终端输出
- 对不支持结构必须明确返回 `unsupported`，而不是静默忽略。

## Delivery format

面对用户时，按以下顺序给：
1. 先给可直接粘贴公式
2. 再给公式类型与参数说明
3. 再给假设/近似
4. 最后给风险边界与未支持语义
