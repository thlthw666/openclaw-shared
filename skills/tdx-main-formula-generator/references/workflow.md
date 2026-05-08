# Workflow

## Step 0: 识别公式类型
1. 先判断用户要的是：主图 / 副图 / 选股 / 预警
2. 如果用户没明说，按关键词自动推断：
   - `副图` → `sub_chart`
   - `选股` → `screener`
   - `预警/alert` → `alert`
   - 否则默认 `main_chart`
3. 若用户明确指定，以显式 `--formula-type` 优先

## Step 0.5: 先选兼容性档位
1. 默认先给“保守兼容版”，尤其是主图首版
2. 如果用户明确追求高保真，再考虑动态窗口 / 跨标的 / 伪分时近似
3. 若用户已反馈真实编辑器报错：
   - 先按报错句定位根因
   - 优先替换高风险写法（如裸 `NOT X`、保留名变量如 `TR`）
   - 修改后返回完整公式全版，不返回局部 diff

## Prompt path
1. 识别模式：价格惯性 / 均线趋势 / 区间突破
2. 提取参数：如 N1/N2/N3、阈值、周期
3. 生成统一状态机 spec（READY / CONDH / B1 / S1）
4. 按 `formula_type` 渲染公式
5. 跑校验：未来函数、未知函数、类型约束、样本保护
6. 输出公式 + 参数 + 风险

## Python path
1. 先做受限规范化：
   - `close/high/low/open/volume` → `C/H/L/O/VOL`
   - `df['close']` / `data.close` → `C`
   - `rolling(window=N).mean()` / `rolling(N).mean()` → `MA(x,N)`
   - `rolling(...).sum/max/min/std` → `SUM/HHV/LLV/STD`
   - `ewm(span=N).mean()` → `EMA(x,N)`
   - `shift(N)` → `REF(x,N)`
   - `diff()` → `x-REF(x,1)`
   - `np.where(cond,a,b)` → `IF(cond,a,b)`
2. 若出现循环/数组/函数定义，直接标记不支持
3. 根据变量和条件识别已支持模式
4. 渲染与校验

## Pine path
1. 先做受限规范化：
   - `ta.sma/ema/sum/highest/lowest/stdev` → `MA/EMA/SUM/HHV/LLV/STD`
   - `ta.cross/ta.crossover/ta.crossunder` → `CROSS`
   - `close[1]` → `REF(C,1)`
   - `input.int/input.float` → 参数默认值
   - 删除 `plot()/plotshape()/hline()` 等仅展示语句
2. 若出现 `strategy.*` / `security()` / 高阶对象语义，直接标记不支持
3. 根据规范化后片段识别模式
4. 渲染与校验

## Render path
统一先构造状态机，再按类型派生：
- `main_chart`：价格锚点线 + 图标/文本
- `sub_chart`：动量/状态线 + 图标
- `screener`：`XG:` 条件终端
- `alert`：`ALERT:` 条件终端

## Step 6：画线实现自检（2026-03-31 新增）
1. 输出行是否全部满足：`标签:表达式,线型,颜色;`
2. 有没有把颜色写在线型前面
3. 有没有误写成 `LINEDOT`
4. 有没有默认使用 `COLORWHITE`
5. 区间填充是否优先使用 `STICKLINE`
6. 分段着色是否优先使用 `IF(...,值,DRAWNULL)`
7. 图上是否只保留必要输出，中间变量尽量 `NODRAW`

## Safety rules
- 不把图形公式伪装成完整交易系统
- 不默认启用未来函数
- 不猜测多周期或实时数据能力
- 一旦发现语义冲突，优先给“近似实现 + 明示差异”
- 对选股/预警公式，若混入绘图语句则视为类型错误并打回
- 本地静态校验通过 ≠ 用户的通达信版本一定可直接编译；真实编辑器报错优先级更高
- 主图首版默认避免：裸 `NOT X`、变量名撞系统函数/保留名、跨标的引用、动态窗口/伪分时重置
- 复杂指标默认执行一次“画线实现自检”，不要只查逻辑不查展示层
