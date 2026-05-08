# 14 QMT ContextInfo 与数据接口导航

## 这份文件解决什么问题

当你在 QMT Python API 文档里看到一长串 `ContextInfo.*` 时，最容易迷路。这里把它按用途压成 6 组。

## 一、策略运行时上下文

重点看这些：
- `ContextInfo.set_universe()`
- `ContextInfo.set_account()`
- `ContextInfo.start / ContextInfo.end`
- `ContextInfo.capital`
- `ContextInfo.period`
- `ContextInfo.barpos`
- `ContextInfo.is_last_bar()`
- `ContextInfo.is_new_bar()`
- `ContextInfo.do_back_test`
- `ContextInfo.benchmark`

适用：
- 写平台内 Python 策略
- 区分回测 / 运行模式
- 管理股票池、周期、回测区间

## 二、市场/证券基础信息

重点看这些：
- `ContextInfo.get_stock_name()`
- `get_open_date()`
- `ContextInfo.market`
- `ContextInfo.stockcode`
- `is_sector_stock()`
- `is_typed_stock()`
- `get_industry_name_of_stock()`
- `ContextInfo.get_instrumentdetail()`

适用：
- 标的识别
- 证券分类
- 市场后缀、板块、行业判断

## 三、历史与实时行情

重点看这些：
- `ContextInfo.get_history_data()`
- `ContextInfo.get_market_data()`
- `ContextInfo.get_market_data_ex()`
- `ContextInfo.get_full_tick()`
- `ContextInfo.get_local_data()`
- `ContextInfo.subscribe_quote()`
- `ContextInfo.unsubscribe_quote()`
- `ContextInfo.get_all_subscription()`
- `ContextInfo.get_divid_factors()`
- `ContextInfo.get_trading_dates()`

适用：
- K 线、Tick、实时订阅
- 本地缓存读取
- 复权、历史交易日处理

## 四、板块、行业、指数与扩展数据

重点看这些：
- `ContextInfo.get_sector()`
- `ContextInfo.get_industry()`
- `ContextInfo.get_stock_list_in_sector()`
- `ContextInfo.get_weight_in_index()`
- `ContextInfo.get_main_contract()`
- `ContextInfo.get_option_list()`
- `ContextInfo.get_option_undl_data()`
- `ContextInfo.get_option_detail_data()`
- `ContextInfo.get_option_iv()`
- `ContextInfo.bsm_price()`
- `ContextInfo.bsm_iv()`

适用：
- 期货主力、期权、指数权重、板块成分、行业数据

## 五、财务与因子

重点看这些：
- `ContextInfo.get_financial_data()`
- `ContextInfo.get_factor_data()`
- `get_factor_value()`
- `get_factor_rank()`
- 财务字段表：`ASHAREBALANCESHEET / ASHAREINCOME / ASHARECASHFLOW / CAPITALSTRUCTURE / PERSHAREINDEX`

适用：
- 基本面过滤
- 因子研究
- 多因子选股

## 六、辅助时间/统计类

重点看这些：
- `ContextInfo.get_bar_timetag()`
- `ContextInfo.get_tick_timetag()`
- `timetag_to_datetime()`
- `ContextInfo.get_last_volume()`
- `ContextInfo.get_total_share()`
- `ContextInfo.get_turnover_rate()`
- `ContextInfo.get_svol()`
- `ContextInfo.get_bvol()`
- `ContextInfo.get_longhubang()`
- `ContextInfo.get_top10_share_holder()`

适用：
- 时间转换
- 成交量/换手率补充
- 龙虎榜与股东数据补充

## 工程判断

如果你做的是 **独立 Python + xtquant** 路线，这份官方文档里大量 `ContextInfo.*` 更像“平台内策略模式”的语义镜像，不要机械照搬。真正实盘工程里，更应该学习：
- 它暴露了哪些能力
- 哪些对象和时间语义需要自己重建
- 哪些字段适合映射到自己的领域模型
