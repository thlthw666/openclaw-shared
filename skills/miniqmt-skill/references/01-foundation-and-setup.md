# 01 基础认知与环境搭建

> 来源：`http://14.103.193.242:9999/miniqmt_help.html`
> 抽取时间：由 `scripts/pull_miniqmt_help.py` 生成
> 问答总数：**500**


## 分类说明
- **范围**：MINIQMT/QMT 是什么、核心模块、安装条件、Python/xtquant 兼容性、客户端与连接前置条件。
- **包含**：定义、安装、启动、依赖、session_id、客户端连接、入门自检。
- **不含**：具体行情下载、下单流程、持仓资产查询、策略框架设计。

## 问答

### 1. MINIQMT是什么？

MINIQMT是迅投QMT的极简模式（又称小QMT），是一套专为量化开发者设计的轻量级交易接口框架。其核心定位是“为量化开发者提供简洁纯净的实盘交易接口”，让用户可以在本地Python环境中自由编写策略，通过官方接口包与MINIQMT客户端进行通信。

### 2. MINIQMT的核心组件是什么？

MINIQMT的核心是xtquant库，它包含两个主要模块：xtdata（提供行情数据支持）和xttrader（提供交易接口）。

### 3. 使用MINIQMT前需要做什么准备？

需要启动迅投MiniQMT客户端，并确认您所在的券商支持MINIQMT模式。建议在采用前检查Python版本兼容性及券商QMT是否支持MINIQMT模式。

### 4. MINIQMT支持哪些Python版本？

根据知识库，xtquant库支持Python 3.6至3.8版本。使用前需确认Python版本兼容性。

### 5. 如何安装xtquant库？

xtquant库通常由券商或迅投提供安装包，需按照官方指引进行安装，而非通过公开的pip源。

### 6. MINIQMT的架构设计理念是什么？

MINIQMT采用“投研分离”的设计理念。QMT客户端仅作为后台运行的交易通道和数据中转站，策略在本地Python IDE中独立运行，拥有极高的自由度和扩展性。

### 14. 如何安装第三方库？

可以使用pip安装，并指定国内镜像源以加速，例如：`pip install pandas numpy -i https://pypi.tuna.tsinghua.edu.cn/simple`。

### 15. 连接MiniQMT客户端失败，可能的原因有哪些？

1. MiniQMT客户端未启动。2. 连接路径配置错误。3. Python版本不兼容。4. 端口被占用。5. 账号权限未开通。

### 16. 如何解决“无法连接xtquant服务”的错误？

检查QMT-投研版或QMT-极简版是否已正确开启。

### 17. 如何设置PySide2的Qt平台插件路径？

可以使用`xttools`模块中定义的函数来定位并设置`QT_QPA_PLATFORM_PLUGIN_PATH`环境变量。

### 18. “session_id”是什么？如何生成？

`session_id`是用于标识策略会话的唯一ID。通常可以使用`str(uuid.uuid1())`或时间戳等方式生成，确保不同策略实例使用不同的ID。

### 27. 如何检查`xtquant`库是否有更新？

可以使用`check_for_update`函数来检查当前安装版本与PyPI最新版本是否一致。

### 30. 模拟盘和实盘环境有什么区别？

模拟盘使用虚拟资金进行交易验证，实盘则连接真实资金账户。所有策略在实盘前必须在模拟环境充分验证。

### 36. 如何确保策略与MiniQMT客户端的连接稳定？

正确处理连接、断开、重连的逻辑，并在回调中监控账号状态。网络异常时应有重连机制。

### 37. 策略运行时，可以手动在QMT客户端界面下单吗？

可以，但不建议。手动下单可能会干扰策略的仓位管理逻辑，导致策略状态计算错误。应尽量避免混合操作。

### 38. 如何监控策略连接是否断开了？

可以通过定时查询账户资产或持仓，如果长时间查询失败或收到特定的断开连接回调（如果API提供），则判断为断开，需要执行重连逻辑。

### 40. 重连时，原来的 `session_id` 还能用吗？

可以继续使用原来的`session_id`。但需注意，同一个`session_id`的重连操作之间也需要间隔3秒以上。

### 41. 连接成功后，需要立即查询资产和持仓来初始化策略状态吗？

是的，这是最佳实践。策略启动时，应通过 `query_stock_asset` 和 `query_stock_positions` 获取当前真实的账户状态，而不是假设初始状态为空。

### 42. 在非交易时间（如晚上）运行策略脚本进行数据预处理，需要连接交易端吗？

如果只使用 `xtdata` 模块获取历史数据，则不需要连接交易端（`xttrader`）。数据模块可以独立工作。

### 43. `xtdata` 和 `xttrader` 可以分别连接吗？

可以。它们是两个相对独立的模块。你可以只使用 `xtdata` 做分析，也可以同时使用两者。

### 44. 初次使用，最简单的“Hello World”式测试代码是什么？

```python
import random
from xtquant.xttrader import XtQuantTrader
from xtquant.xttype import StockAccount
path = r’你的userdata_mini路径’
session_id = random.randint(100000, 999999)
trader = XtQuantTrader(path, session_id)
trader.start()
if trader.connect() == 0:
    acc = StockAccount(‘你的资金账号’)
    if trader.subscribe(acc) == 0:
        print(“连接和订阅成功！”)
        # 这里可以尝试查询资产 asset = trader.query_stock_asset(acc)
```

### 82. 订阅太多股票会导致客户端卡顿吗？

可能会。订阅全推或订阅大量股票的实时行情会占用较多内存和CPU。建议根据策略需要，只订阅必要的股票。

### 128. 策略崩溃或异常退出后，如何重新启动并恢复？

策略启动时，必须通过查询账户获取真实状态，而不是依赖内存中的状态。这样无论何时重启，都能基于当前实际情况做出决策。

### 156. 学习QMT量化交易，推荐的学习路径是什么？

1) 掌握Python基础。2) 阅读官方xtquant API文档。3) 运行并理解知识库中的基础示例。4) 在模拟盘编写和测试简单策略。5) 小资金实盘验证。6) 逐步增加策略复杂度。

### 157. 除了xtquant，还有其他连接QMT的方式吗？

有，例如VBA（内置）、C++接口等。但Python (xtquant) 是目前最流行、生态最丰富的方式。

### 165. 如何查看xtquant库的版本？

在Python中执行 `import xtquant; print(xtquant.__version__)` 查看版本。或参考知识库中__init__.txt文件，其中显示__version__ = \"xtquant\"。

### 166. 如何检查xtquant库是否有更新？

知识库中的__init__.txt文件包含check_for_update函数，可检查PyPI上的最新版本。执行该函数会提示是否有新版本及更新说明地址。

### 186. “1策略启动框架”是什么？

知识库中一个面向QMT交易系统的智能AI策略启动框架，集成了数据获取、交易可行性检查、买卖执行、账户数据保存、自定义模型运行及交易通知等功能，用于模拟盘环境学习。

### 215. 策略启动框架的使用限制是什么？

其设计用于在模拟盘环境下辅助学习与科学交易方法探讨，明确声明代码不构成投资建议且风险由使用者自担。

### 216. 使用策略启动框架的建议是什么？

建议在充分理解源码与风险的前提下，仅在匹配自身风险承受能力的模拟环境中使用，避免直接用于实盘交易。

### 314. 如何连接指定的VIP行情服务器？

在`xtdata.connect`函数中，可以通过`host`和`port`参数指定VIP服务器的地址和端口。具体服务器地址和token需要从券商或迅投获取。

### 348. 如何连接多个MiniQMT客户端？

为每个客户端创建不同的`XtQuantTrader`实例，并使用不同的`session_id`和客户端路径进行连接和订阅。确保每个客户端的`session_id`唯一，避免冲突。

### 349. `session_id`的作用是什么？如何生成？

`session_id`用于标识一个独立的交易会话，保证回调消息能正确路由到对应的策略实例。可以使用随机数、时间戳、进程ID等生成一个唯一字符串。

### 350. 策略运行时，MiniQMT客户端崩溃或断开连接怎么办？

在策略中实现心跳检测或连接状态监控。如果检测到连接断开，尝试重新初始化`XtQuantTrader`对象并重新连接、订阅。同时记录异常日志并可能暂停下单。

### 351. 如何优化策略，减少对MiniQMT客户端资源的占用？

1. 仅订阅策略需要的股票和周期数据。2. 避免在回调函数中进行复杂计算。3. 合理设置数据下载和更新的频率。4. 及时取消不再需要的订阅。

### 361. 如何获取股票的ESG（环境、社会、治理）评分数据？

ESG数据属于专业数据，`xtdata`不直接提供。需要从MSCI、Sustainalytics、富时罗素等评级机构，或国内商道融绿等数据服务商获取。

### 448. 如何获取订阅的连接状态和数据质量？

使用 `xtdata.get_quote_server_status()` 函数，可以返回当前连接的行情服务器状态信息，包括延迟、丢包率等（如果服务器提供）。

### 469. 如何连接指定的行情端口？

```python
# 方法1：使用默认扫描
xtdata.connect()
# 方法2：指定端口
xtdata.connect(port=58610)  # 默认端口
# 方法3：指定IP和端口
xtdata.connect(ip='127.0.0.1', port=58610)
# 方法4：使用 xtdata.reconnect(port=58609) 进行重连
```

### 470. 如何连接VIP行情服务器？

参考知识库中的“连接VIP服务器”示例：
1. 导入 `xtdatacenter` 模块。
2. 使用 `xtdc.set_token('your_token')` 设置token。
3. 使用 `xtdc.set_allow_optmize_address(addr_list)` 设置VIP服务器地址池。
4. 调用 `xtdc.init()` 和 `xtdc.listen()` 启动服务并获取端口。
5. 最后用 `xtdata.connect(port=port)` 连接。

### 473. 如何获取数据存储的本地目录路径？

使用 `xtdata.data_dir` 属性，可以获取当前连接下数据缓存存储的本地文件夹路径。

