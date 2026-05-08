---
name: "tdx-smc-indicator-development"
description: "通达信SMC（Smart Money Concept）聪明钱理论指标开发技能。当用户提到开发SMC指标、订单块（Order Block）识别、FVG（Fair Value Gap）公允价值缺口、市场结构突破（BOS）、流动性扫荡、CHOCH信号、通达信公式编写、主图指标开发、选股公式、技术分析指标优化、可视化区分问题、ATR自适应阈值、动态引用技巧、或任何涉及'聪明钱'、'机构建仓'、'价格失衡'、'反转识别'等关键词时使用此技能。即使用户只说'帮我写个交易指标'或'优化我的公式'，如果涉及订单块、缺口、反转等概念，也应触发此技能。"
metadata: { "openclaw": { "emoji": "📊" } }
---

# 通达信SMC聪明钱理论指标开发

帮助你从零开发或优化基于SMC第一性原理的通达信主图指标和选股公式，包含订单块识别、FVG缺口标记、市场结构分析和可视化优化。

## 适用场景

- 需要开发SMC聪明钱理论的通达信指标
- 订单块（Order Block）和FVG（Fair Value Gap）识别不准确
- 可视化效果混乱，无法区分多空信号或不同元素
- 指标逻辑与SMC第一性原理不符
- 需要配套的选股公式筛选回调买入机会
- 遇到通达信语法错误（变量名超长、函数名冲突等）
- 需要ATR自适应阈值以适应不同股票和市场环境

## 核心步骤

### 1. 确认SMC第一性原理定义

在编写任何代码前，必须与用户确认核心概念的定义，因为SMC理论有多种解读版本：

**订单块（Order Block）**
- 标准定义：反转前的最后一根反向K线（下跌转上涨时的最后一根阴线，上涨转下跌时的最后一根阳线）
- 变体定义：快速拉升/下跌K线前一根小实体反向K线的高低点区间
- 确认条件：订单块后上涨必须高于前高（或下跌低于前低）

**FVG（Fair Value Gap）**
- 标准定义：三根K线中，K3最低 > K1最高（多头），或K1最低 > K3最高（空头）
- 变体定义：只在第三根K线高点 > 第二根K线高点，且处于明显上升趋势时标记
- 有效性：缺口未被价格填充

**为什么这一步重要**：不同定义会导致完全不同的识别逻辑。必须先确认用户期望的定义，再编写代码。

### 2. 编写核心识别逻辑

#### 订单块识别（标准版）

```tdx
{多头订单块：反转前的最后一根阴线}
{1. 识别反转点：从下跌转上涨}
DOWN_TREND:=C<MA(C,5) AND MA(C,5)<MA(C,10);
UP_MOVE:=C>O AND C>REF(H,1);
REVERSAL_UP:=REF(DOWN_TREND,1) AND UP_MOVE;

{2. 找到反转前的最后一根阴线}
IS_BEAR_BAR:=C<O;
LAST_BEAR_N:=BARSLAST(IS_BEAR_BAR)+1;
LAST_BEAR_H:=REF(H,LAST_BEAR_N);
LAST_BEAR_L:=REF(L,LAST_BEAR_N);

{3. 验证：这根阴线在反转点之前}
BEAR_BEFORE_REV:=LAST_BEAR_N<=5 AND REVERSAL_UP;

{4. 验证：价格回调测试了这个区域}
PRICE_TESTED:=LLV(L,MIN(LAST_BEAR_N,30))<=LAST_BEAR_H;

{5. 多头订单块有效条件}
BULL_OB_VALID:=BEAR_BEFORE_REV AND PRICE_TESTED AND LAST_BEAR_N<=30;
```

**为什么这样写**：
- `BARSLAST`锁定信号形成的位置，避免每根K线都重新计算
- `REF(H,LAST_BEAR_N)`动态引用信号形成时的K线数据
- `MIN(LAST_BEAR_N,30)`防止引用超出范围

#### FVG识别（标准版）

```tdx
{多头FVG：三根K线形成的向上缺口}
K1_H:=REF(H,2);
K1_L:=REF(L,2);
K2_H:=REF(H,1);
K2_L:=REF(L,1);
K3_H:=H;
K3_L:=L;

{多头FVG：K3的最低价 > K1的最高价}
BULL_FVG:=K3_L>K1_H AND (K3_L-K1_H)/(K1_H+0.001)>0.005;
BFVG_TOP:=K3_L;
BFVG_BOT:=K1_H;

{FVG有效性：未被填充}
LAST_BFVG_N:=BARSLAST(BULL_FVG);
ACT_BFVG_TOP:=IF(LAST_BFVG_N<30,MAX(REF(K2_L,LAST_BFVG_N),REF(K3_L,LAST_BFVG_N)),0);
ACT_BFVG_BOT:=IF(LAST_BFVG_N<30,REF(K1_H,LAST_BFVG_N),0);
BFVG_FILLED:=LLV(L,MIN(LAST_BFVG_N,30))<=ACT_BFVG_BOT;
BFVG_ACTIVE:=NOT(BFVG_FILLED) AND LAST_BFVG_N<30;
```

**为什么这样写**：
- 直接引用FVG形成时的K线（`REF(K1_H,LAST_BFVG_N)`），避免中间变量漂移
- 缺口大小过滤（>0.5%）减少噪音
- 时间窗口限制（30根K线）避免过期信号

### 3. ATR自适应阈值优化

固定百分比阈值（如1.5%）在不同股票和市场环境下表现不一致。使用ATR（Average True Range）可以自动适应波动率：

```tdx
{计算ATR}
TR_VAL:=MAX(MAX(H-L,ABS(H-REF(C,1))),ABS(L-REF(C,1)));
ATR14:=MA(TR_VAL,14);

{自适应阈值}
FAST_THRESH:=ATR14*1.5; // 快速K线阈值
SMALL_THRESH:=ATR14*0.3; // 小实体阈值

{应用到订单块识别}
K_BODY:=ABS(C-O);
FAST_UP:=C>O AND K_BODY>FAST_THRESH AND C>REF(C,1);
PREV_BODY:=ABS(REF(C,1)-REF(O,1));
PREV_SMALL:=PREV_BODY<SMALL_THRESH;
```

**为什么使用ATR**：
- 高波动股票自动提高阈值，低波动股票自动降低阈值
- 避免在震荡市中产生过多信号
- 在趋势市中及时捕捉机会

### 4. 可视化优化

#### 核心原则
- **订单块**：粗实心矩形（8px），颜色鲜明
- **FVG**：细空心矩形（6px），颜色半透明
- **多空对比**：冷暖色系明确区分

```tdx
{订单块：8PX实心，强对比色}
{多头订单块：深蓝色实心}
STICKLINE(BULL_OB_VALID,BULL_OB_HIGH,BULL_OB_LOW,8,1),COLOR0066FF;
DRAWTEXT(BULL_OB_VALID,BULL_OB_HIGH*1.002,'多OB'),COLOR0066FF;

{空头订单块：深红色实心}
STICKLINE(BEAR_OB_VALID,BEAR_OB_HIGH,BEAR_OB_LOW,8,1),COLORFF3333;
DRAWTEXT(BEAR_OB_VALID,BEAR_OB_HIGH*1.002,'空OB'),COLORFF3333;

{FVG：6PX空心，半透明色}
{多头FVG：青色空心}
STICKLINE(BFVG_ACTIVE,ACT_BFVG_TOP,ACT_BFVG_BOT,6,0),COLOR00CCCC;
DRAWTEXT(BFVG_ACTIVE,ACT_BFVG_TOP*1.001,'多FVG'),COLOR00CCCC;

{空头FVG：橙色空心}
STICKLINE(SFVG_ACTIVE,ACT_SFVG_TOP,ACT_SFVG_BOT,6,0),COLORFF9900;
DRAWTEXT(SFVG_ACTIVE,ACT_SFVG_TOP*1.001,'空FVG'),COLORFF9900;
```

**为什么这样设计**：
- 粗细对比（8px vs 6px）让订单块和FVG一眼可辨
- 实心vs空心进一步强化区分
- 冷暖色系（蓝/青 vs 红/橙）符合交易者直觉
- 文字标注减少新手困惑

### 5. 选股公式开发

选股公式用于筛选符合SMC理论的回调买入机会：

```tdx
{核心条件}
{1. 60天内有多头订单块且未被填充}
HAS_BULL_OB:=COUNT(BULL_OB_SIG,60)>0;
OB_NOT_FILLED:=LLV(L,60)>BULL_OB_L*0.97;
COND1:=HAS_BULL_OB AND OB_NOT_FILLED;

{2. 订单块之后有FVG且未被填充}
HAS_FVG_AFTER_OB:=COUNT(BULL_FVG,30)>0 AND LAST_BFVG_N<LAST_BULL_N;
FVG_NOT_FILLED:=LLV(L,30)>ACT_BFVG_BOT*0.98;
COND2:=HAS_FVG_AFTER_OB AND FVG_NOT_FILLED;

{3. 当前回调到FVG或订单块区间内}
IN_OB_ZONE:=C<=BULL_OB_H*1.02 AND C>=BULL_OB_L*0.98;
IN_FVG_ZONE:=C<=ACT_BFVG_TOP*1.02 AND C>=ACT_BFVG_BOT*0.98;
COND3:=IN_OB_ZONE OR IN_FVG_ZONE;

{4. 均线多头排列}
MA5:=MA(C,5);
MA10:=MA(C,10);
MA20:=MA(C,20);
COND4:=MA5>MA10 AND MA10>MA20;

{5. 成交量温和}
VOL_MA:=MA(VOL,20);
VOL_OK:=VOL<VOL_MA*1.5;

{选股信号}
XG: COND1 AND COND2 AND COND3 AND COND4 AND VOL_OK;
```

**为什么这样设计**：
- 五重过滤确保高质量信号
- 时间窗口（60天/30天）平衡信号数量和质量
- 成交量过滤避免追高

## 常见陷阱与解决方案

### ❌ 陷阱1：变量名超长或与函数名冲突

**错误示例**：
```tdx
BEAR_OB_HIGH_ACTIVE:=...; // 变量名超过15字符
TR:=MAX(H-L,ABS(H-REF(C,1))); // TR是内置函数
```

**为什么会失败**：通达信限制变量名≤15字符，且不能与内置函数同名（TR/MA/EMA/HHV/LLV等）

**✅ 正确做法**：
```tdx
BEAR_OB_H_ACT:=...; // 缩短到15字符内
TR_VAL:=MAX(H-L,ABS(H-REF(C,1))); // 改名避免冲突
```

### ❌ 陷阱2：订单块区间引用错误

**错误示例**：
```tdx
LAST_BULL_N:=BARSLAST(BULL_OB_SIG);
BULL_OB_H:=REF(H,LAST_BULL_N+1); // 引用到前前根K线
```

**为什么会失败**：`BARSLAST`返回的是距离当前K线的根数，`+1`会引用到信号前一根K线，而不是信号本身

**✅ 正确做法**：
```tdx
LAST_BULL_N:=BARSLAST(BULL_OB_SIG);
BULL_OB_H:=IF(LAST_BULL_N<30,REF(H,LAST_BULL_N+1),0); // 正确引用
// 或者直接引用信号形成时的K线
BULL_OB_H:=IF(LAST_BULL_N<30,REF(REF(H,1),LAST_BULL_N),0);
```

### ❌ 陷阱3：FVG色块位置漂移

**错误示例**：
```tdx
BFVG_TOP:=MAX(K2_L,K3_L); // 每根K线都计算
ACT_BFVG_TOP:=REF(BFVG_TOP,LAST_BFVG_N); // 引用时拿到错误值
```

**为什么会失败**：中间变量`BFVG_TOP`在每根K线都重新计算，引用时拿到的是当前K线的值，而不是FVG形成时的值

**✅ 正确做法**：
```tdx
// 直接引用FVG形成时的K线
LAST_BFVG_N:=BARSLAST(BULL_FVG);
ACT_BFVG_TOP:=IF(LAST_BFVG_N<30,MAX(REF(K2_L,LAST_BFVG_N),REF(K3_L,LAST_BFVG_N)),0);
ACT_BFVG_BOT:=IF(LAST_BFVG_N<30,REF(K1_H,LAST_BFVG_N),0);
```

### ❌ 陷阱4：订单块不延伸显示

**错误示例**：
```tdx
STICKLINE(BULL_OB_SIG,BULL_OB_H,BULL_OB_L,5,1); // 只在信号当天显示
```

**为什么会失败**：`BULL_OB_SIG`只在信号形成当天为真，后续K线为假，导致订单块只显示一根

**✅ 正确做法**：
```tdx
// 延伸显示直到被填充
BULL_OB_FILL:=LLV(L,MIN(LAST_BULL_N,30))<=BULL_OB_L;
BULL_OB_ACT:=NOT(BULL_OB_FILL) AND LAST_BULL_N<=30;
STICKLINE(BULL_OB_ACT,BULL_OB_H,BULL_OB_L,5,1),COLOR0055FF;
```

## 关键代码模式

### 动态引用技巧

```tdx
// 用BARSLAST锁定信号位置
LAST_N:=BARSLAST(SIGNAL);

// 用REF引用信号形成时的K线数据
VALUE:=IF(LAST_N<30,REF(H,LAST_N+1),0);

// 或者直接引用多个K线
VALUE1:=IF(LAST_N<30,REF(K1_H,LAST_N),0);
VALUE2:=IF(LAST_N<30,REF(K2_L,LAST_N),0);
```

### 有效性验证模式

```tdx
// 订单块有效性：未被填充 + 时间窗口
OB_FILLED:=LLV(L,MIN(LAST_N,30))<=OB_LOW;
OB_ACTIVE:=NOT(OB_FILLED) AND LAST_N<=30;

// FVG有效性：未被填充 + 时间窗口
FVG_FILLED:=LLV(L,MIN(LAST_N,30))<=FVG_BOT;
FVG_ACTIVE:=NOT(FVG_FILLED) AND LAST_N<30;
```

### 多空对称模式

```tdx
// 多头逻辑
BULL_COND:=条件A AND 条件B;
BULL_VALUE:=IF(BULL_COND,计算值,0);

// 空头逻辑（完全对称）
BEAR_COND:=条件A' AND 条件B'; // 条件A'是条件A的反向
BEAR_VALUE:=IF(BEAR_COND,计算值,0);
```

## 环境与前置条件

- **软件**：通达信金融终端（V7.0+）
- **语法版本**：通达信公式语言（TDX）
- **变量名限制**：≤15字符，不能与内置函数同名
- **语句规则**：赋值用`:=`，输出用`:`，每条语句以分号结束
- **主图指标限制**：不能有输出语句（如`XG:`），只能用`STICKLINE`/`DRAWTEXT`/`DRAWICON`

## 通达信编写铁规（P0优先级）

1. **变量名≤15字符**（超长会报错）
2. **不能与内置函数同名**（TR/MA/EMA/HHV/LLV/CROSS等）
3. **赋值用`:=`，输出用`:`**
4. **每条语句必须以分号结束**
5. **主图指标不能有输出语句**（只能用绘图函数）
6. **动态引用必须用`BARSLAST`+`REF`组合**
7. **中间变量不能直接引用**（会漂移，必须用`REF`锁定）

## 历史错误记录

- **2026-05-05**：变量名超长（`BEAR_OB_HIGH_ACTIVE`）→ 缩短为`BEAR_OB_H_ACT`
- **2026-05-05**：变量名与函数名冲突（`TR`）→ 改名为`TR_VAL`
- **2026-05-05**：订单块区间引用错误（`REF(H,LAST_BULL_N+1)`）→ 修正引用逻辑
- **2026-05-05**：FVG色块漂移（中间变量`BFVG_TOP`）→ 直接引用K线数据

这些错误已写入永久记忆（`AGENTS.md`和`MEMORY.md`），强化P0铁规。