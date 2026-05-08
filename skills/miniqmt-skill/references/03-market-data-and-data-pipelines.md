# 03 行情数据与数据管线

> 来源：`http://14.103.193.242:9999/miniqmt_help.html`
> 抽取时间：由 `scripts/pull_miniqmt_help.py` 生成
> 问答总数：**500**


## 分类说明
- **范围**：xtdata、实时/历史行情、K线/Tick/L2、订阅、下载、复权、财务与板块数据。
- **包含**：行情读取、download_history_data、get_market_data、订阅、字段结构、本地数据落盘。
- **不含**：下单撤单、账户资产持仓、策略状态机、生产运维。

## 问答

### 10. 如何获取实时行情数据？

使用xtdata.get_full_tick([stock])方法可以获取指定股票的全推行情。返回的字典中包含lastPrice（最新价）等字段。

### 12. 如何订阅账户并接收推送？

调用xt_trader.subscribe(acc)订阅账户后，可以使用xt_trader.run_forever()阻塞线程以持续接收交易状态、委托、成交等实时推送消息。

### 45. `xtdata` 模块的主要功能是什么？

提供历史行情数据（K线）、实时行情数据（Tick）、财务数据、板块信息、基础信息等数据的获取和订阅功能。

### 46. 获取历史K线数据前，必须要做什么？

必须先下载数据到本地。使用 `xtdata.download_history_data(stock_code, period=’1d’, …)`。

### 47. `download_history_data` 是同步还是异步的？

是异步的。调用后立即返回，数据在后台下载。你需要等待下载完成，或通过回调函数获知完成。

### 48. 如何知道历史数据下载完成了？

可以通过 `download_history_data` 的回调参数指定一个回调函数，下载完成后会调用。或者，在调用 `get_market_data` 时，如果数据不存在，它会尝试同步下载（可能较慢）。

### 51. 如何获取一只股票的日K线数据？

```python
# 先下载（假设已下过则跳过）
# xtdata.download_history_data(‘600900.SH’, period=’1d’, start_time=’20200101’)
# 再获取
data = xtdata.get_market_data(field_list=[‘close’, ‘open’, ‘high’, ‘low’, ‘volume’], stock_list=[‘600900.SH’], period=’1d’, count=100)
```

### 52. `get_market_data` 返回的数据结构是什么？

返回一个字典，键为股票代码，值为一个pandas DataFrame，索引为时间，列名为请求的字段。

### 53. `get_market_data_ex` 和 `get_market_data` 有什么区别？

`get_market_data_ex` 功能更强大，支持更多参数，如 `dividend_type` (复权类型)，是更推荐的接口。

### 54. 如何获取前复权数据？

使用 `get_market_data_ex`，并设置参数 `dividend_type=’front’`。

### 55. 复权类型 `’front’`, `’back’`, `’none’` 分别代表什么？

`’front’`: 前复权。`’back’`: 后复权。`’none’`: 不复权。

### 56. 如何订阅实时行情？

使用 `xtdata.subscribe_quote(stock_code, period=’1d’, callback=my_callback)` 或 `subscribe_whole_quote`。

### 57. `subscribe_quote` 和 `subscribe_whole_quote` 有什么区别？

`subscribe_quote` 订阅指定股票的指定周期数据。`subscribe_whole_quote` 订阅全推，接收所有已订阅股票的实时变动，更底层，数据更全，但资源消耗更大。

### 58. 订阅后，实时数据如何获取？

数据会通过你注册的**回调函数**推送。也可以在回调外，使用 `get_full_tick` 或 `get_local_data` 等接口获取最新的缓存数据。

### 59. 如何获取股票的最新价、买一价、卖一价等实时Tick数据？

```python
tick_data = xtdata.get_full_tick([‘600900.SH’])
if ‘600900.SH’ in tick_data:
    last_price = tick_data[‘600900.SH’][‘lastPrice’]
    bid1_price = tick_data[‘600900.SH’][‘bidPrice’][0] # 买一价
```

### 60. `get_full_tick` 返回的数据包含哪些字段？

包含最新价(`lastPrice`)、昨收(`lastClose`)、开盘(`open`)、最高(`high`)、最低(`low`)、成交量(`volume`)、成交额(`amount`)、买卖五档价量、时间戳等丰富信息。

### 61. Level2数据如何获取？

通过 `subscribe_l2_quote` 订阅，然后在回调中处理，或使用 `get_l2_order`、`get_l2_transaction` 等接口获取实时数据。**注意：Level2数据无历史数据**。

### 62. 为什么Level2数据无法获取历史数据？

这是API的设计如此。Level2数据量巨大，只提供实时推送服务，不提供历史查询。数据在交易日结束后会被清理。

### 63. 如何获取财务数据（如PE, PB）？

使用 `get_financial_data` 接口，例如 `xtdata.get_financial_data([‘600900.SH’], [‘PE’])`。

### 64. 如何获取板块成分股？

使用 `get_sector_list` 获取板块列表，再用 `get_stock_list_in_sector` 获取板块内成分股。

### 65. 数据下载很慢怎么办？

首次下载某个股票/周期的数据时会较慢。建议在策略初始化阶段提前批量下载好所需数据。网络环境也会影响速度。

### 66. 本地数据存储在哪里？

通常存储在QMT安装目录下的 `datacenter` 或 `userdata_mini\\datacenter` 文件夹内。

### 73. 在回测框架中，如何模拟 `get_full_tick` 的功能？

回测时没有实时Tick。需要用K线数据（如1分钟线）的`close`价格来近似模拟Tick。

### 74. `xtdata` 模块需要单独进行 `init` 或 `connect` 吗？

通常不需要。只要QMT客户端已登录，`import xtdata` 后即可使用其函数。但使用`xtdatacenter`高级功能时可能需要`init`。

### 75. 执行 `xtdatacenter.init()` 时提示“监听58609端口失败”？

端口被占用。使用 `xtdc.init(False)` 不自动监听，然后手动 `xtdc.listen(port=58601)` 指定另一个端口。

### 80. 知识库中提到的 `CROSS_UP`, `MA` 等函数是xtdata提供的吗？

不是。这些是用户自定义的、基于 `numpy` 和 `pandas` 的技术指标函数示例，需要你自己实现或从知识库中复制。

### 81. 如何批量下载多个股票的历史数据？

循环调用 `download_history_data`，或使用多线程/异步方式以提高效率。

### 83. 实时行情回调函数执行太慢，错过了Tick怎么办？

回调函数内的处理逻辑必须非常轻量、快速。如果涉及复杂计算，应将其放入队列，由另一个工作线程处理，避免阻塞回调线程。

### 84. 如何获取当日的分钟K线数据？

订阅该股的分钟线周期（如 `period=’1m’`），数据会通过回调推送。也可以使用 `get_local_data` 获取已缓存的最新分钟线。

### 170. 如何获取市场基础信息（如板块、指数权重）？

使用`xtdata`模块的相关函数，如`download_sector_data`下载板块数据，`get_index_weight`获取指数成分股权重，`get_instrument_detail`查询证券详细属性。

### 171. 如何获取历史行情数据（支持多周期、复权）？

使用`xtdata.get_market_data_ex`函数，可指定`period`（周期）、`dividend_type`（复权类型）、`start_time`、`end_time`等参数，灵活获取所需历史数据。

### 190. 如何下载tick级别历史数据？

使用`xtdata.download_history_data`函数，设置`period='tick'`，并指定起止时间，即可下载分笔成交数据。

### 202. 如何订阅全推行情以提高效率？

在高订阅场景下，推荐使用`xtdata.subscribe_whole_quote`订阅全推数据，可以提升数据接收和处理的效率。

### 203. 单股订阅数量有什么限制？

建议单股订阅数量不宜超过50只，过多可能影响数据接收和处理的性能。

### 204. 静态信息（如财务数据）如何更新？

静态信息可以按周或日定期调用相应接口进行更新，以确保数据的时效性。

### 205. 使用xtdata模块前需要确保什么？

需确保MiniQmt客户端已具备所需数据，或通过`download_history_data`等补充接口预先下载数据到本地。

### 222. 获取历史行情数据的建议是什么？

建议使用者根据具体需求选择相应的函数、周期与复权类型来高效获取目标数据。

### 241. 如何批量下载多个周期的历史数据？

循环调用`download_history_data`，为每个股票指定不同的`period`参数（如'1d', '1m'），或使用多线程/进程并发下载以提高效率。

### 242. 数据下载进度如何监控？

`download_history_data`支持传入回调函数，在下载开始、进行中、完成或失败时触发，可在回调中打印或记录进度信息。

### 243. 本地数据存储的目录结构是怎样的？

数据通常按市场、品种、周期分层存储在`userdata_mini/datacenter`目录下，例如`sh/stock/1d`存放上海A股的日线数据。

### 245. `get_market_data`的`count`参数和`start_time`/`end_time`参数可以同时使用吗？

通常不能同时使用。`count`用于指定获取最近N条数据，`start_time`/`end_time`用于指定时间范围。需根据API文档确认具体规则。

### 263. 如何提高获取历史数据的速度？

1. 确保数据已提前下载到本地。2. 使用`get_market_data_ex`并合理设置`dividend_type`（‘none’通常最快）。3. 避免在循环中频繁调用，尽量批量获取。4. 使用多线程异步获取多个股票的数据。

### 264. 实时行情回调函数被频繁调用，如何优化处理逻辑？

1. 回调函数内只做最简单的数据存储或队列放入操作。2. 使用生产者-消费者模式，将复杂计算交给独立的工作线程。3. 对同一股票的频繁推送进行采样或聚合。

### 265. 如何订阅所有A股股票的实时涨跌停状态？

订阅全推行情（`subscribe_whole_quote`），在回调中检查每个tick数据的`limitUpPrice`和`limitDownPrice`字段，与`lastPrice`比较即可判断。

### 275. 如何将QMT的实时数据接入到Backtrader中进行实盘模拟？

需要编写一个Backtrader的`Live Data Feed`。在该Feed的`_load`方法中，调用`xtdata.get_full_tick`获取最新价格，并填充到Backtrader的lines中，推动策略的`next`方法执行。

### 284. 如何实现板块轮动策略？

1. 获取各板块指数（或板块内成分股平均）的日线数据。2. 计算各板块的动量或强度指标（如RSI、涨幅）。3. 定期（如每周）调入强度最强的板块，调出强度最弱的板块。

### 313. 如何获取港股、美股等外盘行情数据？

`xtdata`模块支持部分外盘市场。使用对应的证券代码格式（如腾讯控股`0700.HK`），通过`get_market_data`、`subscribe_quote`等函数获取。但数据范围和深度可能取决于券商和MiniQMT版本的支持情况。

### 315. 如何获取全推行情数据？

使用`subscribe_whole_quote`函数订阅全推行情。在注册的回调函数中，会收到所有订阅股票的实时行情快照。也可以使用`get_full_tick`函数主动获取指定股票的实时全推数据。

### 316. 如何获取Level2行情数据？

使用`subscribe_l2_quote`订阅Level2行情。然后可以通过`get_l2_order`获取买卖队列（十档行情），通过`get_l2_transaction`获取逐笔成交数据。

### 317. 如何获取股票的财务数据（利润表、资产负债表）？

使用`xtdata.get_financial_data`函数，传入股票代码、报表日期和所需字段（如`total_revenue`, `net_profit`, `total_assets`），可以获取指定报告期的财务数据。

### 319. 如何获取指数、板块的行情数据？

将指数或板块代码（如`000300.SH`代表沪深300指数）作为证券代码传入`get_market_data`等函数即可获取其K线数据。板块成分股列表可通过`get_sector_constituent`获取。

### 340. 如何获取股票的后复权价格？

在调用`get_market_data`或`download_history_data`时，设置`dividend_type`参数为`'backward'`，即可获取后复权价格序列。

### 341. 前复权、后复权、不复权有什么区别？在策略中如何选择？

1. **不复权**：原始价格，有除权缺口，反映历史真实成交价。2. **后复权**：以当前价格为基准，向前复权，价格曲线连续，便于计算历史收益率。3. **前复权**：以历史起点为基准，向后复权，价格曲线连续，便于与当前价格比较。策略回测通常使用后复权价格计算收益；实盘交易监控使用不复权或前复权价格。

### 342. 如何获取股票的复权因子？

使用`xtdata.get_divid_factors`函数，可以获取股票历次分红、送股、配股等除权除息事件的详细数据和复权因子。

### 344. 如何获取股票的分时图数据（TICK数据）？

订阅`tick`数据（`subscribe_quote`，周期参数设为`'tick'`），或在非交易时段使用`download_history_data`下载历史`tick`数据。

### 345. TICK数据包含哪些字段？

通常包含：时间戳、最新价、成交量、成交额、买卖盘五档（十档）价格和数量、总委买量、总委卖量等。具体字段需参考`get_full_tick`返回的数据结构说明。

### 354. 如何回测一个基于TICK数据的超高频策略？

1. 下载历史TICK数据。2. 编写回测引擎，按时间顺序逐笔推送TICK数据，模拟实时回调。3. 在每笔TICK数据到达时，运行策略逻辑，产生信号。4. 以下一笔TICK的买一/卖一价（或加入滑点）作为成交价进行模拟交易。5. 记录所有交易并计算绩效。这个过程计算量巨大，需要精心优化。

### 356. 如何获取股票的行业、概念板块分类信息？

使用`xtdata.get_sector_list`获取所有板块列表，然后使用`get_sector_constituent`获取某个板块下的成分股列表。反之，也可以通过股票代码查询其所属的板块。

### 407. 如何获取股票的概念板块数据？

概念板块属于动态分类。可以通过 `xtdata.get_sector_list` 获取所有概念板块列表，然后使用 `get_sector_constituent` 查询某个概念板块的成分股。反之，也可以通过股票代码查询其所属的概念板块列表。

### 408. 如何获取股票的财务预警数据（如业绩预告类型、净利润变动幅度）？

使用 `xtdata.get_financial_forecast` 函数（如果提供），可以获取公司发布的业绩预告信息，包括预告类型（预增、预减、扭亏等）、预计净利润变动区间等。

### 413. 如何获取股票的大宗交易历史数据？

使用 `xtdata.get_block_trade` 函数，传入股票代码和日期范围，可以获取该股票的大宗交易记录，包括成交日期、成交价、成交量、成交金额、买卖方营业部等。

### 428. 如何获取回购（逆回购）的行情数据？

回购品种有特定代码（如`204001.SH`代表1天期国债逆回购）。将其作为代码传入通用行情接口即可获取行情。注意其价格代表年化利率。

### 432. 如何获取全球主要市场指数行情（如道琼斯、纳斯达克）？

如果券商和MiniQMT支持外盘行情，可以将外盘指数代码（如`DJI.US`）传入 `get_market_data` 等函数获取。支持情况需确认。

### 435. 如何获取加密货币行情数据？

`xtdata` 不提供加密货币数据。需要连接加密货币交易所的API（如Binance、OKX）获取。

### 436. 如何实现一个简单的数据下载器，定期下载全市场股票日线数据？

1. 使用 `xtdata.get_stock_list_in_sector('沪深A股')` 获取全市场股票列表。
2. 循环列表，对每只股票调用 `xtdata.download_history_data(stock_code, period='1d', incrementally=True)` 进行增量下载。
3. 使用 `schedule` 或 `crontab` 设置每日收盘后定时运行此脚本。

### 437. 如何将下载的行情数据保存为CSV文件？

使用 `xtdata.get_local_data` 或 `get_market_data_ex` 获取数据（返回DataFrame）。然后使用Pandas的 `to_csv` 方法：`df.to_csv('stock_data.csv', index=False)`。注意处理多股票返回的字典结构。

### 439. 如何检查本地是否已有某只股票的特定周期历史数据？

尝试调用 `xtdata.get_local_data(stock_code, period)`。如果返回空字典或None，可能表示本地没有数据。更可靠的方法是先调用 `download_history_data` 进行下载（增量模式会自动跳过已有部分）。

### 441. 如何订阅全推行情，并在回调中只处理我关注的几只股票？

```python
def callback(datas):
    focus_list = ['000001.SZ', '600031.SH']
    for code in focus_list:
        if code in datas:
            tick_data = datas[code]
            # 处理该股票的tick数据
            print(f"{code}: {tick_data['lastPrice']}")

xtdata.subscribe_whole_quote(code_list=['SH', 'SZ'], callback=callback)
xtdata.run()
```

### 442. 如何订阅Level2十档行情？

```python
def on_l2_data(data):
    print(data)  # data包含买卖十档价格、数量等信息

subscribe_id = xtdata.subscribe_l2_quote('000001.SZ', callback=on_l2_data)
# 记得在不需要时调用 xtdata.unsubscribe(subscribe_id) 取消订阅
```

### 443. 如何订阅千档盘口行情？

```python
def on_l2thousand(data):
    print(data)

subscribe_id = xtdata.subscribe_l2thousand('000001.SZ', gear_num=10, callback=on_l2thousand)
```
参数 `gear_num` 指定订阅的档位数，`None` 表示全部档位。

### 444. 如何订阅逐笔委托和逐笔成交数据？

Level2逐笔数据订阅函数可能为 `subscribe_l2_order` 和 `subscribe_l2_transaction`。用法类似：指定股票代码和回调函数。数据推送频率很高，回调函数处理逻辑需高效。

### 445. 如何同时订阅实时行情和历史数据（保证数据连续）？

```python
stock = '000001.SZ'
# 先订阅历史数据范围，触发数据下载/缓存
hist_sub_id = xtdata.subscribe_quote(stock, period='1d', start_time='20250101', end_time='20251231', count=-1)
# 再订阅实时全推，用于接收更新
whole_sub_id = xtdata.subscribe_whole_quote(code_list=[stock])
# 之后，通过 get_market_data_ex 获取数据时，会自动拼接历史缓存和实时更新
```

### 446. 如何取消订阅？

使用 `xtdata.unsubscribe(subscribe_id)` 函数，传入订阅时返回的订阅号（`subscribe_id`）。务必在策略退出或不再需要时取消订阅，释放资源。

### 447. 订阅回调函数执行太慢，导致数据堆积怎么办？

1. **优化回调逻辑**：避免在回调中进行复杂计算、数据库写入等阻塞操作。只做必要的数据提取和简单判断。
2. **使用队列**：将收到的数据快速放入一个线程安全的队列（如 `queue.Queue`），由另一个工作线程异步处理。
3. **减少订阅范围**：只订阅真正需要的股票和数据类型。

### 449. `get_market_data` 和 `get_market_data_ex` 有什么区别？

`get_market_data` 是较早期的接口，参数顺序固定。`get_market_data_ex` 是增强版，支持更多参数（如 `dividend_type` 复权类型），并且返回的数据结构可能更统一（字典形式，键为股票代码）。建议使用 `get_market_data_ex`。

### 450. 如何获取复权行情数据？

在 `get_market_data_ex` 中设置 `dividend_type` 参数：`'front'`（前复权），`'back'`（后复权），`'none'`（不复权）。例如：`data = xtdata.get_market_data_ex(field_list=[], stock_list=['000001.SZ'], period='1d', dividend_type='back', count=100)`

### 452. 如何获取tick（分笔）数据？

将 `period` 参数设置为 `'tick'`。但注意，`get_market_data_ex` 可能对tick数据支持有限。实时tick数据主要通过订阅 `subscribe_whole_quote` 或 `subscribe_quote`（周期为tick）的回调获取。历史tick数据下载和获取需确认API支持情况。

### 453. 如何获取多个股票、多个字段的行情数据？

```python
stock_list = ['000001.SZ', '600031.SH']
field_list = ['open', 'high', 'low', 'close', 'volume']
data = xtdata.get_market_data_ex(field_list=field_list, stock_list=stock_list, period='1d', count=10)
# data 是一个字典，键为股票代码，值为包含这些字段的DataFrame
for code, df in data.items():
    print(code, df.head())
```

### 454. `get_local_data` 和 `get_market_data_ex` 有什么区别？何时使用？

`get_local_data` 只从本地缓存读取数据，不包含实时推送的最新数据，也不触发数据下载。`get_market_data_ex` 会尝试拼接本地历史数据和实时订阅的最新数据，提供连续的数据视图。如果只需要检查已下载到本地的历史数据，用 `get_local_data`；如果需要包含实时行情的最新数据，用 `get_market_data_ex`（并确保已订阅实时行情）。

### 455. 如何获取财务数据字段列表？

可能通过 `xtdata.get_field_list('financial')` 或类似函数获取所有可查询的财务字段名称。具体函数需查阅文档。常见字段如 `total_revenue`（营业收入）、`net_profit`（净利润）、`total_assets`（总资产）。

### 456. 如何获取指定报告期（如2023年年报）的财务数据？

```python
# 假设函数为 get_financial_data
fin_data = xtdata.get_financial_data(stock_list=['000001.SZ'], fields=['net_profit'], report_date='20231231')
# report_date 格式为 YYYYMMDD，对于年报通常用1231，季报用0331、0630、0930
```

### 457. 如何获取财务数据的时间序列（多期）？

可能通过设置 `start_date` 和 `end_date` 参数，或 `count` 参数，来获取多个报告期的财务数据。返回结构可能是按报告期排列的DataFrame。

### 458. 如何下载财务数据到本地？

使用 `xtdata.download_financial_data(stock_list)` 函数，传入股票列表，将财务数据下载到本地缓存，以便后续快速获取。

### 459. 如何获取板块（如“半导体”）的成分股列表？

```python
# 首先确保板块数据已下载：xtdata.download_sector_data()
# 获取板块成分股
constituents = xtdata.get_sector_constituent('半导体')
print(constituents)  # 返回股票代码列表
```

### 460. 如何获取股票所属的所有板块？

可能通过 `xtdata.get_stock_sector('000001.SZ')` 函数，返回该股票所属的板块名称列表。

### 461. 如何获取所有板块分类的列表？

```python
sector_list = xtdata.get_sector_list()
print(sector_list)  # 返回所有板块名称列表
```

### 465. 如何获取股票的除权除息详情？

```python
divid_info = xtdata.get_divid_factors('000001.SZ', start_time='20200101', end_time='20241231')
# 返回DataFrame，包含除权除息日、分红方案（每股派息、送股、配股比例等）
```

### 471. `xtdata.run()` 的作用是什么？必须调用吗？

`xtdata.run()` 启动事件循环，用于接收和处理订阅数据的回调。如果你使用了任何订阅功能（如 `subscribe_whole_quote`），并且需要持续接收回调，则必须调用 `xtdata.run()` 并使其保持运行（通常放在主线程末尾）。如果只使用主动获取数据接口（如 `get_market_data_ex`），则不需要调用。

### 472. 如何在一个程序中同时使用行情订阅和交易功能？

典型结构：
```python
import xtdata
from xtquant.xttrader import XtQuantTrader

# 1. 连接行情
xtdata.connect(port=58610)
# 2. 订阅行情（设置回调）
xtdata.subscribe_whole_quote(...)
# 3. 连接交易
path = '...userdata_mini'
trader = XtQuantTrader(path, session_id)
trader.start()
trader.connect()
trader.subscribe(account)
# 4. 启动行情事件循环（会阻塞当前线程）
# 可以在新线程中运行 xtdata.run()，或者使用异步框架整合
import threading
threading.Thread(target=xtdata.run, daemon=True).start()
# 主线程继续执行交易逻辑或策略循环
```

