# 16 QMT 附录、对象与枚举导航

## 一、为什么这份附录很重要

真正容易踩坑的，不是“有没有这个 API”，而是：
- 市场简称代码怎么写
- `is_typed_stock` 到底怎么分类
- `order / deal / position / account` 对象有哪些字段
- 委托状态、报单状态、价格类型这些枚举到底什么意思

这些内容大多在文档附录里，平时最容易被忽略。

## 二、附录结构怎么用

### 1. 市场与证券分类
看这些：
- 附录1 市场简称代码
- 附录2 CSRC 行业列表
- 附录3 `is_typed_stock` 证券分类表
  - 基础类型
  - 扩展类型

适用：
- 证券类型判断
- 市场代码规范化
- 行业归类

### 2. 核心交易对象属性
看这些：
- `account` 资金账号对象
- `order` 委托对象
- `deal` 成交对象
- `position` 持仓对象
- `CCreditAccountDetail` 信用账号对象
- `CreditSloEnableAmount` 可融券明细对象
- `StkCompacts` 负债合约对象
- `StkSubjects` 担保标的对象
- `PassorderArguments` 下单参数对象
- `CTaskDetail` 任务对象

适用：
- 做字段映射
- 写 DTO / dataclass / pydantic model
- 做回调入库与状态机更新

### 3. 关键枚举与状态字典
看这些：
- `enum_EEntrustBS` 买卖方向
- `EEntrustSubmitStatus` 报单状态
- `enum_EEntrustTypes` 委托类型
- `enum_EEntrustStatus` 委托状态
- `enum_EBrokerPriceType` 价格类型
- `enum_EOffset_Flag_Type` 操作类型
- 其余融资融券/期货相关状态枚举

适用：
- 把底层状态码翻译成人能读懂的状态机
- UI 显示
- 审计日志规范化

## 三、工程建议

### 不要直接把官方对象当领域对象
正确做法：
- 官方对象 → 适配层 DTO
- DTO → 领域对象 / 事件对象 / 快照对象

### 为什么
因为官方对象会随版本漂移，但你的系统内部对象不应该跟着飘。

## 四、最值得立即落地的动作

1. 给 `order / deal / position / account` 建自己的一层映射模型
2. 给所有枚举做统一字典翻译
3. 给 UI 和日志统一使用同一套翻译后的状态文案
4. 给市场代码 / 证券分类做统一标准化函数

## 五、推荐阅读顺序

1. 先读 `02-instruments-and-code-normalization.md`
2. 再读本文件
3. 再读 `15-qmt-trading-and-callback-map.md`
4. 最后把这些字段和状态翻译到自己的系统模型里
