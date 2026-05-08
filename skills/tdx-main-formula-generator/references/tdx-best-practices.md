# 通达信指标编写正负面清单 + 创新亮点使用清单

> 基于IMA量化知识库中三篇实战笔记提炼：ARIMA近似副图、三重RSI副图、OFI订单流失衡副图。
> 持续更新，每次实战后补充。

---

## 一、正面清单（推荐做法）

### 1. 变量命名
- 全部使用自定义变量名，加后缀区分：如 `RSI5`（非RSI）、`MA200`（非MA）、`ATRVX`（非TR/ATR）
- 多个同类变量加数字后缀：`DF1/DF2`、`RS1/RS2`、`COND1/COND2/COND3/COND4`
- 联合信号用语义命名：`JOINT`、`JOINTSM`、`OFIRAW`、`BUYSIG`、`BULLSIG`

### 2. DRAWICON 正确写法
```
{正确：三参数独立调用}
DRAWICON(BULLSIG, JOINTSM, 1);
DRAWICON(BEARSIG, JOINTSM, 2);

{错误：嵌套在IF里}
SIG_B:IF(UPCROSS,FRVSM,DRAWNULL),COLORRED,DRAWICON(1);  {禁止}
```

### 3. 逻辑非的写法
```
{正确}
NOT(SIDEWAY)
SIDEWAY=0

{错误}
NOT SIDEWAY  {禁止，部分版本报错}
```

### 4. 防除零保护
```
OFIRAW:=(OBV_UP-OBV_DN)/(VOL+1);   {+1防除零}
HLRNG:=H-L+0.001;                   {防H=L时除零}
```

### 5. 平稳性保证（时间序列类指标）
- AR系数之和必须 < 1，否则序列发散：φ1+φ2=0.9 < 1 ✅
- EMA平滑降噪，周期建议5~14

### 6. 多层次结构注释
```
{--- 第一层：原始数据计算 ---}
{--- 第二层：信号逻辑 ---}
{--- 第三层：副图输出 ---}
```

### 7. 绘图属性写法
- 颜色：`COLORWHITE` / `COLORFFAA00` / `COLOR999999`
- 线宽：`LINETHICK1` ~ `LINETHICK7`
- 虚线：`DOTLINE`
- 无效点：`DRAWNULL`

### 8. 穿零/穿线信号
```
UPCROSS:=CROSS(FRVSM,0);    {上穿零轴}
DNCROSS:=CROSS(0,FRVSM);    {下穿零轴}
BULLSIG:=CROSS(JOINTSM,0.15);   {上穿阈值}
BEARSIG:=CROSS(-0.15,JOINTSM);  {下穿负阈值}
```

---

## 二、负面清单（禁止/高风险做法）

### 绝对禁止
| 错误写法 | 报错信息 | 正确替代 |
|---------|---------|----------|
| `NOT X`（裸写法） | 某个操作数没有相应的操作符匹配 | `NOT(X)` 或 `X=0` |
| `DRAWICON` 嵌套在 `IF` 里 | 函数带的参数太少，至少要有3个参数 | `DRAWICON(C,P,T)` 独立三参数 |
| 变量名用 `TR` | 变量TR与函数名重复 | 改用 `TRX`/`ATRVX` |
| 变量名用 `MA`/`RSI`/`ATR`/`STD`/`OBV` | 变量与函数名重复 | 加后缀如 `MA200`/`RSI5` |
| `DRAWICON` 第三参数用变量 | 图标编号必须是常量 | `DRAWICON(C,P,1)` |

### 未来函数（禁止用于正式指标）
| 函数 | 风险 |
|------|------|
| `BACKSET(C,N)` | 向前赋值，典型未来函数 |
| `ZIG(K,N)` / `ZIGZAG(N)` | 重绘型，最终K线确认后才固定 |
| `DRAWLINE(...,EX=1)` | EX=1时向右延伸到未来 |
| `FUTURE(X,N)` | 直接引用未来数据 |
| `TOPBOTTOM` | 顶底判断，重绘型 |

### 选股/预警公式禁止混入
- 主图/副图绘图语句（`DRAWLINE`/`STICKLINE`/`POLYLINE`等）
- 选股公式结果必须是布尔值（0或1），不能是浮点数

### 高风险但可用（需测试）
| 函数 | 风险 | 建议 |
|------|------|------|
| `FILTERX(X,N)` | 部分旧版本不支持 | 优先用 `FILTER` |
| `CORREL/COVAR/SLOPE` | 需新版通达信 | 在假设说明中标注 |
| `SUMBARS(X,A)` | 逻辑复杂，注意方向 | 测试验证 |
| `POLYLINE(C,P)` | 连线逻辑依赖历史，注意重绘 | 谨慎使用 |

---

## 三、创新亮点使用清单

### 亮点1：时间序列思想近似（ARIMA类）
**来源**：ARIMA近似副图指标实战
```
{差分消除趋势}
DF1:=C-REF(C,1);

{AR自回归惯性：用加权历史差分近似}
ARV:=0.6*DF1+0.3*DF2;

{MA冲击残差：用预测残差近似}
RS1:=DF1-ARV;
MAV:=0.4*RS1+0.2*RS2;

{综合偏向信号}
FRV:=ARV+MAV;
```
**适用场景**：价格惯性/趋势延续判断，零轴穿越作为方向信号
**注意**：AR系数之和必须<1保证平稳

---

### 亮点2：多条件AND逻辑信号（R3类）
**来源**：三重RSI副图指标实战
```
{多条件分层定义，最后AND合并}
COND1:=RSI5<30;                                          {超卖}
COND2:=RSI5<REF(RSI5,1) AND REF(RSI5,1)<REF(RSI5,2);  {连续下降}
COND3:=REF(RSI5,3)<60;                                  {近期曾中性}
COND4:=CLOSE>MA200;                                     {趋势过滤}
BUYSIG:=COND1 AND COND2 AND COND3 AND COND4;
```
**适用场景**：多重条件筛选，均值回归入场信号
**优点**：条件分层清晰，易于调参和扩展

---

### 亮点3：价格位置×成交量联合信号（OFI类）
**来源**：订单流失衡OFI副图指标实战，论文Finance and Stochastics 2026
```
{成交量方向近似失衡率}
OBV_UP:=VOL*(C>=O);
OBV_DN:=VOL*(C<O);
OFIRAW:=(OBV_UP-OBV_DN)/(VOL+1);

{价格在高低点区间的归一化位置}
HLRNG:=H-L+0.001;
YVAL:=(C-L)/HLRNG;

{联合信号：量×位置}
JOINT:=OFIRAW*(2*YVAL-1);
```
**适用场景**：量价共振判断，买压+价格偏上=看涨，卖压+价格偏下=看跌
**优点**：有学术论文支撑（内生均衡解释），信号有方向理论依据

---

### 亮点4：ATR归一化参考（波动率适应）
**来源**：ARIMA副图实战
```
{ATR归一化，用自定义名避免保留名冲突}
ATRVX:=EMA(MAX(MAX(H-L,ABS(H-REF(C,1))),ABS(L-REF(C,1))),14);
```
**适用场景**：将信号阈值按波动率动态调整，高波动股自动放大容忍度

---

### 亮点5：双线输出（主信号+辅助信号）
**来源**：OFI副图实战
```
{主线：联合信号（最重要）}
JOINT_L:JOINTSM,COLORWHITE,LINETHICK2;
{辅线：纯失衡率（参考）}
OFI_L:OFISM,COLORFFAA00,LINETHICK1;
{阈值虚线}
UPL:0.15,COLORRED,DOTLINE;
DNL:-0.15,COLOR00FF00,DOTLINE;
```
**适用场景**：同时展示合成信号和原始分量，便于理解和调参

---

### 亮点6：卖出信号与买入信号分离设计
**来源**：三重RSI实战
```
{买入：多条件AND}
BUYSIG:=COND1 AND COND2 AND COND3 AND COND4;
{卖出：单一简单条件}
SELLSIG:=CROSS(RSI5,50);
```
**适用场景**：均值回归策略，买入严格多条件筛选，卖出用简单动能指标

---

## 四、公式模板骨架（副图标准模板）

```
{策略名称 - I appreciate you sharing that content, but I'm a support assistant for Cursor, the AI code editor. I don't have any context about a previous conversation or document you're referring to, and I'm not able to continue generating content that was produced outside of this conversation.

It looks like you're working with Tongdaxin (通达信) formula code. That's outside the scope of what I can help with here.

If you have questions about Cursor itself, such as how to use its AI features, editor settings, subscriptions, or anything else related to the product, I'm happy to help.

---

## 四、跨标的比值分析规范（2026-03-29 新增）

> 来源：EarlETF《通达信比值分析》实战提炼

### 规范1：跨标的取值必须说明数据前提

```
{【数据前提】跨标的取值前，必须在通达信下载对应品种本地日线。
 否则只返回最新值，无历史数据，指标失效。
 推荐基准：国证A指(399317)，2005年发布，A股最早全市场代表指数。}
GZA:="399317$CLOSE";
```

### 规范2：周期选择用交易日而非自然日

```
{年线用242个交易日，而非250/252/260等近似值}
BOLL:MA(R,242);
STDV:STD(R,242);
```

### 规范3：跨标的比较用收益率差，消除量纲

```
{正确：收益率差，消除价格量纲，跨品种可比}
DIF40:(C/REF(C,40)-GZA/REF(GZA,40))*100;

{错误示范：直接做价格差，两者量纲不同，无意义}
{WRONG: DIF:C-GZA;}
```

### 规范4：参考线阈值必须标注「需因品种调整」

```
{±10为参考阈值，高波动品种需扩宽；请参考历史震荡区间人工校准}
-10,DOTLINE;
10,DOTLINE;
0,COLORWHITE,DOTLINE;
```

### 规范5：基准指数选择原则

| 原则 | 说明 |
|------|------|
| 数据年限优先 | 选2005年前发布的指数，历史更长，回测更可信 |
| 全市场代表性 | 国证A指(399317) > 沪深300，后者偏大盘蓝筹 |
| 记录选择理由 | 避免后期误换基准导致历史信号失真 |
| 无指数用ETF | 通达信未收录的指数，用对应ETF代替 |

### 亮点5：比值分析双模式

**模式A：比值+布林带（判断中长期相对趋势）**
```
GZA:="399317$CLOSE";
R:C/GZA,LINETHICK2;
BOLL:MA(R,242);
UB:BOLL+2*STD(R,242);
LB:BOLL-2*STD(R,242);
{上穿UB=相对走强突破；下穿LB=相对走弱突破，信号持续性强}
```

**模式B：N日收益差（寻找阶段买点）**
```
GZA:="399317$CLOSE";
DIF40:(C/REF(C,40)-GZA/REF(GZA,40))*100;
DIF40_MA:MA(DIF40,242);
{年线穿越0轴=阶段走强/走弱信号，适合大类风格轮动}
```

**适用场景**：行业ETF相对大盘比较、个股超额收益判断、风格轮动信号
