# 15 QMT 交易函数与回调导航

## 一、先记住最重要的边界

QMT 文档里的交易函数，是“平台策略语义 + 交易通道语义”的混合体。真正做独立 MiniQMT / XtQuant 实盘工程时，不要直接把这些函数当业务核心，而要把它们当底层执行能力。

## 二、交易函数怎么分组看

### 1. 综合下单 / 算法下单
重点入口：
- `passorder()`
- `algo_passorder()`
- `smart_algo_passorder()`

适用：
- 平台内策略模式
- 希望直接走 QMT 内建交易语义

### 2. 订单查询与撤销
重点入口：
- `get_trade_detail_data()`
- `get_value_by_order_id()`
- `get_last_order_id()`
- `can_cancel_order()`
- `cancel()`
- `cancel_task()``
- `pause_task()`

适用：
- 订单生命周期追踪
- 撤单与任务控制

### 3. 目标仓位/目标金额类交易
重点入口：
- `order_lots()`
- `order_value()`
- `order_percent()`
- `order_target_value()`
- `order_target_percent()`
- `order_shares()`

适用：
- 组合型策略
- 目标仓位/目标金额驱动的下单方式

### 4. 期货/衍生品方向函数
重点入口：
- `buy_open()`
- `buy_close_tdayfirst()`
- `buy_close_ydayfirst()`
- `sell_open()`
- `sell_close_tdayfirst()`
- `sell_close_ydayfirst()`

适用：
- 期货开平仓
- 区分平今/平昨逻辑

### 5. 信用与新股相关
重点入口：
- `get_debt_contract()`
- `get_assure_contract()`
- `get_enable_short_contract()`
- `get_ipo_data()`
- `get_new_purchase_limit()`
- `query_credit_opvolume()`

适用：
- 两融
- 新股申购
- 信用账户能力核查

## 三、实时回调怎么理解

重点回调：
- `account_callback()`
- `order_callback()`
- `deal_callback()`
- `position_callback()`
- `orderError_callback()`

### 正确理解
这些回调不是“顺手通知”，而是交易系统的主事件源。

### 正确工程做法
- 回调里只做：接收 → 轻映射 → 投递事件队列
- 不要在回调里做重查询
- 不要在回调里直接改复杂业务状态
- 不要在回调里直接驱动复杂 UI

## 四、独立实盘工程的推荐映射

把官方交易函数和回调映射到自己的 4 层：

1. **Order Intent**
- 策略想做什么

2. **Broker Order**
- 实际发给 QMT / XtTrader 的委托

3. **Execution Report**
- 回调回来了什么

4. **Portfolio Projection**
- 最终如何更新持仓、资金、风险暴露

## 五、最值得重点学的不是函数名，而是这三件事

1. 文档已经说明：交易链路天然是事件驱动的
2. 订单状态和成交状态必须分开治理
3. 查询、撤单、部分成交、异常回报都属于同一订单生命周期的一部分

## 六、实盘阅读顺序建议

1. 先读本文件
2. 再读 `12-implementation-patterns.md`
3. 再读 FAQ 里的：
- `04-trading-execution-and-order-lifecycle.md`
- `05-account-state-positions-and-risk.md`
4. 需要核对字段时，再回官方附录和对象属性表
