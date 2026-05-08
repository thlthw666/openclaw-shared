---
name: "tongdaxin-indicator-development-and-smc-debugging"
description: "通达信指标开发与SMC聪明钱理论指标调试技能。适用于：编写通达信公式、修复指标显示问题、理解`:` vs `:=`语法、实现订单块(Order Block)和FVG(Fair Value Gap)可视化、调试STICKLINE绘图、解决指标重复显示或不显示问题、基于第一性原理设计交易信号、优化指标性能和可读性。当用户提到'通达信'、'公式编写'、'指标不显示'、'订单块'、'FVG'、'SMC理论'、'BOS突破'、'聪明钱'、'缠论指标'、'STICKLINE'、'DRAWICON'、'条件选股'、'画线指标'或描述类似需求时触发此技能。"
metadata: { "openclaw": { "emoji": "📊" } }
---

# 通达信指标开发与SMC聪明钱理论指标调试

帮助你编写、调试和优化通达信公式，特别是实现SMC聪明钱理论的订单块和FVG可视化，避免常见语法陷阱和显示问题。

## 适用场景

- 编写通达信技术指标或条件选股公式
- 修复指标显示异常（不显示、重复显示、遮挡K线）
- 实现SMC理论的订单块(Order Block)和FVG(Fair Value Gap)
- 理解和纠正`:` vs `:=`的语法错误
- 优化指标性能和可读性
- 基于第一性原理设计交易逻辑

## 核心步骤

### 1. 理解通达信语法的根本规则

**关键区别（最常犯的错误）**：

| 符号 | 名称 | 作用 | 示例 |
|------|------|------|------|
| `:=` | 赋值语句 | 仅赋值，**不输出显示** | `MA5:=MA(C,5);` |
| `:` | 输出语句 | 赋值 + **输出显示** | `MA5:MA(C,5);` |

**为什么重要**：
- 条件选股公式必须有且仅有1个输出语句（单冒号`:`）
- 画线指标想显示几条线，就用几个输出语句
- 中间变量用赋值语句（双冒号`:=`）节省算力

**常见错误**：
```tdx
❌ 错误：条件选股全用 :=，结果一个输出都没有
XG:=CROSS(C,MA10);

✅ 正确：最终结果用 :
MA10:=MA(C,10);
XG:CROSS(C,MA10);
```

### 2. 实现SMC订单块和FVG的第一性原理

**订单块(Order Block)的本质**：
- 机构在反转前留下的最后一笔订单
- 表现为反转前的**最后一根阴线/阳线**
- 验证逻辑：回调测试 + 突破确认

**FVG(Fair Value Gap)的本质**：
- 价格快速移动留下的缺口
- 表现为三根K线之间的空白区域
- 验证逻辑：形成即有效，填充后失效

**关键实现步骤**：

```tdx
{1. 识别高低点突破}
IS_BULL_BAR:=C>O;
IS_BEAR_BAR:=C<O;
LAST_HIGH_N:=BARSLAST(H=HHV(H,60))+1;
LAST_LOW_N:=BARSLAST(L=LLV(L,60))+1;
BREAK_HIGH:=H>REF(HHV(H,60),1);
BREAK_LOW:=L<REF(LLV(L,60),1);

{2. 订单块：锁定BOS/BMS之前的那根K线}
LAST_BOS_N:=BARSLAST(BREAK_HIGH)+1;
BEAR_BEFORE_BOS:=REF(IS_BEAR_BAR,LAST_BOS_N+1);
BULL_OB_HIGH:=IF(BEAR_BEFORE_BOS,REF(H,LAST_BOS_N+1),0);
BULL_OB_LOW:=IF(BEAR_BEFORE_BOS,REF(L,LAST_BOS_N+1),0);
BULL_OB_VALID:=LAST_BOS_N<=30 AND BULL_OB_HIGH>0;

{3. FVG：三根K线缺口识别}
K1_H:=REF(H,2);
K1_L:=REF(L,2);
K3_H:=H;
K3_L:=L;
BULL_FVG:=K3_L>K1_H AND (K3_L-K1_H)/(K1_H+0.001)>0.005;
LAST_BFVG_N:=BARSLAST(BULL_FVG)+1;
ACT_BFVG_TOP:=REF(K3_L,LAST_BFVG_N);
ACT_BFVG_BOT:=REF(K1_H,LAST_BFVG_N);
BFVG_FILLED:=LLV(L,MIN(LAST_BFVG_N,30))<ACT_BFVG_BOT;
BFVG_ACTIVE:=LAST_BFVG_N<=30 AND NOT(BFVG_FILLED);

{4. 可视化：订单块实心，FVG空心}
STICKLINE(BULL_OB_VALID,BULL_OB_HIGH,BULL_OB_LOW,5,1),COLOR0055FF;
STICKLINE(BFVG_ACTIVE,ACT_BFVG_TOP,ACT_BFVG_BOT,4,0),COLORAA44FF;
```

**为什么这样设计**：
- `BARSLAST(...)+1`：动态周期，找到最近满足条件的K线
- `REF(...,LAST_BOS_N+1)`：引用BOS之前的那根K线，而不是"最近的阴线"
- `MIN(...,30)`：限制有效期，避免历史信号堆积
- `STICKLINE(...,5,1)` vs `STICKLINE(...,4,0)`：实心vs空心，视觉区分

### 3. 调试显示问题的系统方法

**问题诊断流程**：

1. **不显示** → 检查输出语句
   ```tdx
   ❌ BULL_OB:=BULL_OB_VALID; // 赋值语句，不显示
   ✅ STICKLINE(BULL_OB_VALID,...); // 绘图函数，会显示
   ```

2. **显示过多** → 检查条件逻辑
   ```tdx
   ❌ BULL_OB_VALID:=LAST_BEARBAR_N<=120; // 每根阴线都满足
   ✅ BULL_OB_VALID:=LAST_BOS_N<=30 AND BULL_OB_HIGH>0; // 只在BOS后30天内
   ```

3. **重复显示** → 检查是否每根K线都重新计算
   ```tdx
   ❌ LAST_BEARBAR_N:=BARSLAST(IS_BEAR_BAR)+1; // 找最近的阴线
   ✅ LAST_BOS_N:=BARSLAST(BREAK_HIGH)+1; // 找最近的BOS
   ```

4. **遮挡K线** → 调整绘图位置和透明度
   ```tdx
   ❌ STICKLINE(...,10,1),COLOR0055FF; // 10px太宽
   ✅ STICKLINE(...,5,1),COLOR0055FF; // 5px适中
   ```

### 4. 使用自检清单验证公式

**P0级（必须通过）**：
- [ ] 条件选股有且仅有1个输出语句（单冒号`:`）
- [ ] 变量名长度≤15字符
- [ ] 括号匹配，分号结束
- [ ] 无语法错误

**P1级（强烈建议）**：
- [ ] 使用动态周期（`BARSLAST(...)+1`）
- [ ] 防除零（`分子/(分母+0.001)`）
- [ ] 信号过滤（`FILTER(条件,N)`）
- [ ] 有效性验证（`MIN(...,60)`限制回溯）

**P3级（必须执行）**：
- [ ] 在通达信中编译通过
- [ ] 在实际K线图上测试显示效果
- [ ] 验证逻辑符合第一性原理

## 常见陷阱与解决方案

### 陷阱1：`:` 和 `:=` 用反了

❌ **错误现象**：条件选股报错"输出不能超过1个"，但实际一个输出都没有

**原因**：全用了`:=`赋值语句，没有输出

✅ **解决方案**：
```tdx
// 中间变量用 :=
MA10:=MA(C,10);
MA20:=MA(C,20);
// 最终结果用 :
XG:CROSS(MA10,MA20);
```

### 陷阱2：订单块显示过多，铺满整个图表

❌ **错误逻辑**：
```tdx
LAST_BEARBAR_N:=BARSLAST(IS_BEAR_BAR)+1;
BULL_OB_VALID:=LAST_BEARBAR_N<=120;
```

**原因**：每根K线都找"最近的阴线"，导致每根阴线都被标记

✅ **正确逻辑**：
```tdx
LAST_BOS_N:=BARSLAST(BREAK_HIGH)+1;
BEAR_BEFORE_BOS:=REF(IS_BEAR_BAR,LAST_BOS_N+1);
BULL_OB_VALID:=LAST_BOS_N<=30 AND BEAR_BEFORE_BOS;
```

**原因**：只在BOS发生时标记一次，锁定反转前的那根K线

### 陷阱3：订单块和FVG混淆

❌ **错误理解**：把"最近的阴线"当作订单块

**第一性原理差异**：
- **订单块**：反转前的最后一根阴线/阳线，需要回调测试+突破验证
- **FVG**：三根K线形成的价格缺口，形成即有效，填充后失效

✅ **正确实现**：
```tdx
// 订单块：只在BOS/BMS发生时标记
LAST_BOS_N:=BARSLAST(BREAK_HIGH)+1;
BULL_OB_HIGH:=IF(REF(IS_BEAR_BAR,LAST_BOS_N+1),REF(H,LAST_BOS_N+1),0);

// FVG：三根K线缺口，缺口阈值0.5%
BULL_FVG:=K3_L>K1_H AND (K3_L-K1_H)/(K1_H+0.001)>0.005;
```

### 陷阱4：历史信号堆积，遮挡K线

❌ **错误设置**：有效期120天，导致屏幕堆积大量历史信号

✅ **解决方案**：
```tdx
// 缩短有效期到30天
BULL_OB_VALID:=LAST_BOS_N<=30 AND BULL_OB_HIGH>0;
BFVG_ACTIVE:=LAST_BFVG_N<=30 AND NOT(BFVG_FILLED);

// 调整绘图宽度和样式
STICKLINE(BULL_OB_VALID,...,5,1),COLOR0055FF; // 5px实心
STICKLINE(BFVG_ACTIVE,...,4,0),COLORAA44FF; // 4px空心
```

## 核心函数速查表

| 函数 | 作用 | 示例 | 注意事项 |
|------|------|------|----------|
| `REF(数据,N)` | 引用N周期前的数据 | `REF(C,1)` = 昨收 | N必须≥0 |
| `BARSLAST(条件)` | 最近满足条件的K线距离 | `BARSLAST(C>O)` | 返回值≥0 |
| `HHV(数据,N)` | N周期内最高值 | `HHV(H,60)` | N建议≤120 |
| `LLV(数据,N)` | N周期内最低值 | `LLV(L,60)` | N建议≤120 |
| `FILTER(条件,N)` | N周期内只触发一次 | `FILTER(CROSS(C,MA10),5)` | 避免连续信号 |
| `MIN(A,B)` | 取较小值 | `MIN(BARSLAST(...),60)` | 限制回溯周期 |
| `CROSS(A,B)` | A上穿B | `CROSS(C,MA10)` | 只在穿越瞬间=1 |
| `NOT(条件)` | 逻辑非 | `NOT(BFVG_FILLED)` | 取反 |
| `STICKLINE(条件,价1,价2,宽度,类型)` | 绘制柱状线 | `STICKLINE(1,H,L,5,1)` | 类型0=空心,1=实心 |
| `DRAWICON(条件,价格,图标)` | 绘制图标 | `DRAWICON(XG,L,1)` | 图标1-11 |

## 环境与前置条件

- 通达信软件（支持自定义公式）
- 理解K线基础知识
- 了解SMC聪明钱理论（可选，但有助于理解订单块和FVG逻辑）

## 配套文件

- `references/SMC-V4-完整函数分析.md` — SMC V4指标逐行分析，包含10个核心函数详解和4大设计模式
- `references/通达信公式自检清单.md` — 五级自检清单（P0-P4），包含自动化检查脚本

## 关键设计模式

### 1. 动态周期模式
```tdx
// 找到最近满足条件的K线
LAST_N:=BARSLAST(条件)+1;
// 引用那根K线的数据
VALUE:=REF(数据,LAST_N);
```

### 2. 防除零模式
```tdx
// 避免分母为0导致错误
RATIO:=分子/(分母+0.001);
```

### 3. 信号过滤模式
```tdx
// N周期内只触发一次，避免连续信号
SIGNAL:=FILTER(条件,N);
```

### 4. 有效性验证模式
```tdx
// 限制最大回溯周期，避免性能问题
VALID:=LAST_N<=60 AND VALUE>0;
```

## 版本迭代经验

**SMC指标修复历程**（V5→V9）：

- **V5**：原始版本，订单块条件包含BOS要求，但不显示
- **V6**：简化条件，导致显示过多（每根阴线都被标记）
- **V7**：收紧条件，但仍找"最近的阴线"，未解决根本问题
- **V8**：尝试加入反转验证，但逻辑错误导致重复显示
- **V9**：**最终版本**，锁定BOS/BMS之前的那根K线，解决所有问题

**关键教训**：
1. 第一性原理比经验规则更可靠
2. 显示问题往往源于逻辑问题，而非绘图问题
3. 每次修改都要在实际K线图上验证
4. 用户反馈是最好的测试用例

## 快速开始示例

**场景**：在缠论指标基础上添加SMC订单块和FVG

```tdx
{=== 在缠论代码末尾添加 ===}

{SMC聪明钱理论 - 订单块和FVG}
IS_BULL_BAR:=C>O;
IS_BEAR_BAR:=C<O;

{高低点识别}
LAST_HIGH_N:=BARSLAST(H=HHV(H,60))+1;
LAST_LOW_N:=BARSLAST(L=LLV(L,60))+1;
BREAK_HIGH:=H>REF(HHV(H,60),1);
BREAK_LOW:=L<REF(LLV(L,60),1);

{看涨订单块}
LAST_BOS_N:=BARSLAST(BREAK_HIGH)+1;
BEAR_BEFORE_BOS:=REF(IS_BEAR_BAR,LAST_BOS_N+1);
BULL_OB_HIGH:=IF(BEAR_BEFORE_BOS,REF(H,LAST_BOS_N+1),0);
BULL_OB_LOW:=IF(BEAR_BEFORE_BOS,REF(L,LAST_BOS_N+1),0);
BULL_OB_VALID:=LAST_BOS_N<=30 AND BULL_OB_HIGH>0;
STICKLINE(BULL_OB_VALID,BULL_OB_HIGH,BULL_OB_LOW,5,1),COLOR0055FF;

{看涨FVG}
K1_H:=REF(H,2);
K1_L:=REF(L,2);
K3_H:=H;
K3_L:=L;
BULL_FVG:=K3_L>K1_H AND (K3_L-K1_H)/(K1_H+0.001)>0.005;
LAST_BFVG_N:=BARSLAST(BULL_FVG)+1;
ACT_BFVG_TOP:=REF(K3_L,LAST_BFVG_N);
ACT_BFVG_BOT:=REF(K1_H,LAST_BFVG_N);
BFVG_FILLED:=LLV(L,MIN(LAST_BFVG_N,30))<ACT_BFVG_BOT;
BFVG_ACTIVE:=LAST_BFVG_N<=30 AND NOT(BFVG_FILLED);
STICKLINE(BFVG_ACTIVE,ACT_BFVG_TOP,ACT_BFVG_BOT,4,0),COLORAA44FF;

{高低点线}
DRAWLINE(LAST_HIGH_N<=60,REF(H,LAST_HIGH_N),1,REF(H,LAST_HIGH_N),0),COLORRED,LINETHICK3;
DRAWLINE(LAST_LOW_N<=60,REF(L,LAST_LOW_N),1,REF(L,LAST_LOW_N),0),COLORGREEN,LINETHICK3;
```

**效果**：
- 蓝色实心方框 = 看涨订单块（5px）
- 紫色空心方框 = 看涨FVG（4px）
- 红色水平线 = 最近高点
- 绿色水平线 = 最近低点