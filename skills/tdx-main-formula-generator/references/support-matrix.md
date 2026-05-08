# Support Matrix

## 当前支持

### A. 价格惯性 / VWAP 偏离类
关键词示例：
- 价格惯性
- VWAP
- SMVWAP
- 偏离阈值
- 标准差偏移

当前可派生：
- 主图：长短成本线 / 阈值线 / B/S 图标
- 副图：动量线 / 趋势差 / 状态轴
- 选股：默认输出 `B1`
- 预警：默认输出 `B1 OR S1`

### B. 均线趋势 / 金叉死叉类
关键词示例：
- 均线金叉
- EMA 趋势
- MA crossover
- 快慢线

当前可派生：
- 主图：快慢线 / 持有状态线 / B/S 图标
- 副图：差离值 / 信号线 / 状态轴
- 选股：默认输出金叉或状态由假转真
- 预警：默认输出 `B1 OR S1`

### C. 区间突破 / 通道类
关键词示例：
- 20 日突破
- 通道突破
- 唐奇安
- HHV / LLV

当前可派生：
- 主图：上下轨 / 中轨 / B/S 图标
- 副图：区间位置 / 状态轴
- 选股：默认输出向上突破 `B1`
- 预警：默认输出 `B1 OR S1`

### D. Python 子集增强
当前额外支持：
- `df['close']` / `data.close` 等字段别名
- `rolling(window=N)` / `rolling(N)`
- `ewm(span=N).mean()`
- `shift()` / `diff()`
- `np.where()`
- 简单 AND/OR/NOT 布尔条件

### E. Pine 子集增强
当前额外支持：
- `ta.sma / ta.ema / ta.sum / ta.highest / ta.lowest / ta.stdev`
- `ta.cross / ta.crossover / ta.crossunder`
- `input.int / input.float`
- `close[1]` 这类历史引用
- 去除 `plot()/plotshape()/hline()` 之类仅展示语句

## 当前不支持

- 完整回测收益统计 / 订单执行 / 仓位仿真
- 复杂 MACD/KDJ/BOLL/RSI 专用模式库（当前仍走现有三类模式族）
- 多周期 `security()` / 跨品种引用
- 盘中逐笔 / 分时实时 VWAP 精确复刻
- DLL、自定义外部数据源
- 循环、数组、对象、复杂函数定义
- Pine `strategy.*`、`line.new`、`label.new`、`table.new` 等高阶对象语义
- 复杂 pandas `groupby/merge/resample/pivot` 管道

## 未来函数策略

遇到以下函数直接告警：
- `BACKSET`
- `ZIG`
- `DRAWLINE`
- `PEAK`
- `PEAKBARS`
- `TROUGH`
- `TROUGHBARS`

## 版本口径

当前按“普通通达信公式 + 条件公式”口径设计：
- 主图、副图、选股、预警共用统一状态机
- 以常见桌面版公式编辑器可接受的写法为准
- 不依赖扩展 DLL
- 风格后缀只使用保守集合（如 `COLORWHITE`, `LINETHICK2`）

## 兼容性优先附则（2026-03-26）

真实踩坑后补充：
- 首版主图默认优先固定窗口保守写法，不默认启用动态窗口 / 伪分时重置 / 跨标的引用
- 裸 `NOT X` 属于兼容性风险写法，优先改成 `NOT(X)` 或 `X=0`
- 变量名避免使用可能与系统函数/保留名冲突的短名，如 `TR`
- 用户一旦贴出编辑器报错，后续交付必须给完整可复制版，不只给局部修改片段
