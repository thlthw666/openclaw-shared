# 记忆操作

## 信号触发条件
用户说"记录"某事、需要写入记忆、收到关键信息需要持久化。

## "记录"操作三步走（硬约束）
凡石头哥说"记录"，必须同时执行：
1. 写入 daily notes（memory/YYYY-MM-DD.md）
2. 写入飞书任务看板（app_token=QamdbgHdzahV3qs0DHocYIWEnzc, table_id=tblDkZqRGTNXSl82）
3. 创建飞书日历事件（user_open_id=ou_272fe1aafc03cddaefb8a3706c67bd71）

三步都要做，不允许只做其中一两步。

## WAL 协议（先写后答）
扫描每条用户消息，命中以下任一条先写文件再回复：
- 修正："不是 X，是 Y"
- 专有名词：人名、地名、公司、产品
- 偏好："我喜欢/不喜欢"
- 决策："就用 X 吧"
- 具体值：数字、日期、ID、URL

## 跨代理同步
影响多个代理的规则/决策，先写本地再写入 shared-memory/。共享层只保留去敏后的结论。
