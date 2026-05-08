# MINIQMT量化智库 · 常见问题解答 · MECE导航图

> 来源：`http://14.103.193.242:9999/miniqmt_help.html`
> 抽取时间：由 `scripts/pull_miniqmt_help.py` 生成
> 问答总数：**500**


## 使用原则

- 先按任务类型选类，再读对应参考文件；不要一口气把 500 条 FAQ 全塞进上下文。
- 主题知识优先读 01-07；只有参数释义、对象字段、回调语义等零散问题，再读 08。
- 需要覆盖全部站点知识时，再读 `99-full-faq.md`。

## 分类边界

### 01 基础认知与环境搭建（40 条）
- **范围**：MINIQMT/QMT 是什么、核心模块、安装条件、Python/xtquant 兼容性、客户端与连接前置条件。
- **包含**：定义、安装、启动、依赖、session_id、客户端连接、入门自检。
- **不含**：具体行情下载、下单流程、持仓资产查询、策略框架设计。
- **文件**：`references/01-foundation-and-setup.md`

### 02 标的体系与代码规范（35 条）
- **范围**：证券/合约/市场代码、股票/债券/基金/期货/期权等品种识别与规范化。
- **包含**：证券类型判断、交易品种边界、沪深北代码规范、市场后缀处理、可融资融券标的识别。
- **不含**：历史行情获取、委托参数、账户资金、策略调度。
- **文件**：`references/02-instruments-and-code-normalization.md`

### 03 行情数据与数据管线（89 条）
- **范围**：xtdata、实时/历史行情、K线/Tick/L2、订阅、下载、复权、财务与板块数据。
- **包含**：行情读取、download_history_data、get_market_data、订阅、字段结构、本地数据落盘。
- **不含**：下单撤单、账户资产持仓、策略状态机、生产运维。
- **文件**：`references/03-market-data-and-data-pipelines.md`

### 04 交易执行与订单生命周期（62 条）
- **范围**：xttrader 下单/撤单/改单、同步异步接口、委托状态、成交回报、各类交易场景。
- **包含**：order_stock 参数、价格类型、委托状态、撤单、同步/异步、信用/期货/期权/ETF 交易动作。
- **不含**：静态行情下载、纯账户查询、策略架构、生产故障排查。
- **文件**：`references/04-trading-execution-and-order-lifecycle.md`

### 05 账户状态、持仓与风控（33 条）
- **范围**：账户类型、资产/可用资金/冻结资金、持仓对象、账户状态、仓位与风控查询。
- **包含**：query_stock_positions、query_stock_asset、账户状态、资金和持仓对象字段、风控视图。
- **不含**：行情读取、下单参数、策略调度、异常恢复。
- **文件**：`references/05-account-state-positions-and-risk.md`

### 06 策略工程与系统设计（79 条）
- **范围**：策略框架、调度、状态管理、日志监控、因子/选股、回测迁移与实盘工程化。
- **包含**：策略骨架、Backtrader 迁移、轮询/调度、状态机、日志、监控、绩效、选股因子。
- **不含**：安装连接、单纯行情 API 细节、单笔下单参数、基础排障。
- **文件**：`references/06-strategy-engineering-and-system-design.md`

### 07 调试排障、运维与生产化（6 条）
- **范围**：错误排查、自动重连、模拟盘/实盘差异、部署、流控、性能与生产运行边界。
- **包含**：异常/错误/失败、自动重连、部署、实盘上线检查、流控、清理过期数据、未来函数风险。
- **不含**：单纯 API 参数释义、正常行情读取和委托参数说明。
- **文件**：`references/07-debugging-ops-and-production.md`

### 08 API 语义、参数与对象模型（156 条）
- **范围**：返回结构、对象字段、参数格式、回调约束、通用问答与零散语义说明。
- **包含**：参数格式/可选值、对象字段、返回值、时间格式、period、回调语义、杂项 FAQ。
- **不含**：前面七类已能明确归属的主题性知识。
- **文件**：`references/08-api-semantics-and-object-model.md`

## 专家化阅读顺序

1. 先读 `01-foundation-and-setup.md` 建立心智模型。
2. 行情侧问题读 `03-market-data-and-data-pipelines.md`。
3. 交易侧问题读 `04-trading-execution-and-order-lifecycle.md` + `05-account-state-positions-and-risk.md`。
4. 做实盘/框架/迁移时读 `06-strategy-engineering-and-system-design.md` + `07-debugging-ops-and-production.md`。
5. 卡在对象字段、时间格式、参数含义时，再补 `08-api-semantics-and-object-model.md`。

