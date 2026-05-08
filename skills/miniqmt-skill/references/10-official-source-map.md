# 10 官方/半官方来源地图

> 目的：把 MiniQMT / QMT / XtQuant 的核心知识源按用途拆开，避免后续只盯一个入口。

## 一、核心来源分层

### 1. XtQuant 快速开始
- 地址：`https://dict.thinktrader.net/nativeApi/start_now.html`
- 价值：给出 XtQuant 的官方定位、运行依赖、XtData / XtTrader 的职责边界。
- 当前可确认的信息：
  - XtQuant 是基于 MiniQMT 衍生出的 Python 策略运行框架。
  - XtData 负责行情、K 线、分笔、财务、合约基础信息、板块行业等数据。
  - XtTrader 负责报单、撤单、资产/委托/成交/持仓查询，以及资金、委托、成交、持仓主推。
  - 运行前必须先启动 MiniQMT 客户端。
  - 官方页面目前明确支持 Python 3.6-3.12（64 位）。
- 最适合回答的问题：
  - XtQuant 到底是什么
  - XtData / XtTrader 如何分工
  - 基础运行前置条件是什么

### 2. QMT Python API 文档
- 地址：`https://qmt.ptradeapi.com/QMT_Python_API_Doc.html`
- 价值：这是最完整的 API 目录型来源，覆盖策略运行机制、ContextInfo、数据接口、交易函数、回调函数、财务数据、多因子、绘图函数、对象属性附录。
- 关键目录：
  - 创建策略 / 运行机制
  - ContextInfo 对象
  - 获取数据（历史、实时、财务、因子、ETF、期权、板块等）
  - 交易函数（passorder / cancel / order_value / order_shares / buy_open ...）
  - 实时主推回调（account_callback / order_callback / deal_callback / position_callback / orderError_callback）
  - 绘图函数
  - 财务与多因子字段表
  - 附录：市场代码、证券分类、account/order/deal/position 对象属性
- 最适合回答的问题：
  - 某个 API 是否存在
  - 参数、返回结构、对象属性是什么
  - 平台内 Python 策略模式与 ContextInfo 语义如何工作

### 3. 站点 FAQ 知识库
- 地址：`http://14.103.193.242:9999/miniqmt_help.html`
- 当前已本地抽取：500 条 FAQ，已落盘到本技能 references
- 价值：更接近“开发者常见问题语境”，对安装、连接、下载、下单、对象字段、策略实操有高密度问答。
- 最适合回答的问题：
  - 常见错误和排障
  - 常见 API 用法
  - 快速经验归纳

## 二、三类来源如何互补

### A. 定位层
先看 XtQuant 快速开始。
- 它回答“系统是什么、依赖什么、XtData/XtTrader 边界是什么”。

### B. 语义层
再看 QMT Python API 文档。
- 它回答“具体有哪些 API、参数和对象字段是什么”。

### C. 经验层
最后看 FAQ。
- 它回答“实际开发时大家最常踩的坑是什么”。

## 三、使用顺序建议

### 场景 1：刚接触 MiniQMT / XtQuant
1. 先看 XtQuant 快速开始
2. 再看 `01-foundation-and-setup.md`
3. 再补 `10-official-source-map.md`

### 场景 2：查某个 API 或对象字段
1. 先看 QMT Python API 文档目录
2. 再看 `08-api-semantics-and-object-model.md`
3. 如需经验补充，再看 FAQ 对应主题

### 场景 3：做实盘工程
1. 先看 `09-expert-playbook.md`
2. 再看 QMT Python API 文档的交易函数与主推回调
3. 最后看 `12-implementation-patterns.md`

## 四、当前明确边界

- XtQuant 官方页面更偏“模块定位 + 入门说明”，不是完整细节索引。
- QMT Python API 文档更偏“平台内策略 + ContextInfo + API 手册”，适合做语义核对。
- FAQ 更偏“实战问题整理”，适合补坑，不适合单独当唯一真相源。

## 五、工程判断

要把自己训练成 QMT / MiniQMT 专家，不能只背 FAQ。最稳的知识闭环是：
- **官方定位**：XtQuant 快速开始
- **API 语义**：QMT Python API 文档
- **开发者经验**：FAQ / 社区项目
- **系统设计**：本技能的专家手册与模式参考
