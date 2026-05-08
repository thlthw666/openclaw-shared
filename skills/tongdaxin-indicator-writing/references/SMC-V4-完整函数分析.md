# SMC V4 指标完整函数分析

## 一、指标概览

**指标类型**：主图叠加指标
**输出数量**：0个输出变量（纯绘图）
**核心功能**：识别SMC理论的关键结构（BOS/BMS/订单块/FVG/流动性猎杀）

---

## 二、函数使用统计

### 2.1 使用频率统计

| 函数 | 使用次数 | 用途 |
|------|---------|------|
| `REF(X,N)` | 15次 | 引用历史数据 |
| `HHV(H,N)` | 5次 | 最高价 |
| `LLV(L,N)` | 5次 | 最低价 |
| `BARSLAST(X)` | 6次 | 距离计算 |
| `FILTER(X,N)` | 3次 | 信号过滤 |
| `MIN(A,B)` | 4次 | 取最小值 |
| `CROSS(A,B)` | 2次 | 上穿判断 |
| `NOT(X)` | 2次 | 逻辑非 |
| `STICKLINE(...)` | 6次 | 绘制柱状线 |
| `DRAWICON(...)` | 6次 | 绘制图标 |

---

## 三、逐行代码分析

### 3.1 局部高低点识别（第1-10行）

```tdx
LH_RAW:=REF(H,5)=HHV(H,11);
LOCAL_HIGH:=FILTER(LH_RAW,5);
LL_RAW:=REF(L,5)=LLV(L,11);
LOCAL_LOW:=FILTER(LL_RAW,5);
LAST_H_N:=BARSLAST(LOCAL_HIGH)+1;
LAST_L_N:=BARSLAST(LOCAL_LOW)+1;
LAST_HIGH_P:=REF(H,LAST_H_N);
LAST_LOW_P:=REF(L,LAST_L_N);
PREV_HIGH_P:=REF(HHV(H,20),LAST_H_N+1);
PREV_LOW_P:=REF(LLV(L,20),LAST_L_N+1);
```

**函数详解**：

#### `REF(X,N)` - 引用N周期前的数据
- **语法**：`REF(数据,周期数)`
- **作用**：获取历史数据
- **示例**：
  - `REF(H,5)` = 5天前的最高价
  - `REF(C,1)` = 昨日收盘价
- **SMC中的用法**：
  - `REF(H,5)=HHV(H,11)` → 判断5天前是否是11天内最高点
  - `REF(H,LAST_H_N)` → 动态引用最后一个高点的价格

#### `HHV(X,N)` / `LLV(X,N)` - 最高/最低值
- **语法**：`HHV(数据,周期数)` / `LLV(数据,周期数)`
- **作用**：计算N周期内的最高/最低值
- **示例**：
  - `HHV(H,11)` = 11天内最高价
  - `LLV(L,20)` = 20天内最低价
- **SMC中的用法**：
  - `REF(H,5)=HHV(H,11)` → 5天前是11天内最高点
  - `HHV(H,20)` → 用于判断前一个高点的位置

#### `FILTER(X,N)` - 信号过滤
- **语法**：`FILTER(条件,周期数)`
- **作用**：条件成立后,N周期内不再重复触发
- **示例**：
  - `FILTER(CROSS(C,MA5),5)` → 上穿后5天内不再触发
- **SMC中的用法**：
  - `FILTER(LH_RAW,5)` → 识别到高点后5天内不再识别
  - 避免连续多个K线都被识别为高点

#### `BARSLAST(X)` - 距离计算
- **语法**：`BARSLAST(条件)`
- **作用**：计算条件最后一次成立距今的天数
- **示例**：
  - `BARSLAST(C>O)` → 最后一个阳线距今天数
- **SMC中的用法**：
  - `BARSLAST(LOCAL_HIGH)+1` → 最后一个高点距今天数+1
  - `+1`是因为要包含当天

**核心逻辑**：
1. `REF(H,5)=HHV(H,11)` → 5天前是11天内最高点（摆动高点定义）
2. `FILTER(...,5)` → 过滤掉5天内的重复信号
3. `BARSLAST(...)+1` → 计算最后一个高点距今天数
4. `REF(H,LAST_H_N)` → 动态引用最后一个高点的价格

---

### 3.2 市场结构判断（第12-18行）

```tdx
HH_COND:=LAST_HIGH_P>PREV_HIGH_P;
HL_COND:=LAST_LOW_P>PREV_LOW_P;
LL_COND:=LAST_LOW_P<PREV_LOW_P;
LH_COND:=LAST_HIGH_P<PREV_HIGH_P;
BOS_BULL:=HH_COND AND HL_COND;
BMS_BEAR:=LL_COND AND LH_COND;
BREAK_HIGH:=CROSS(C,LAST_HIGH_P) AND BOS_BULL;
BREAK_LOW:=CROSS(LAST_LOW_P,C) AND BMS_BEAR;
```

**函数详解**：

#### `CROSS(A,B)` - 上穿判断
- **语法**：`CROSS(数据A,数据B)`
- **作用**：判断A是否上穿B（昨天A<B,今天A>B）
- **示例**：
  - `CROSS(C,MA5)` → 收盘价上穿5日线
  - `CROSS(MA5,MA10)` → 5日线上穿10日线
- **SMC中的用法**：
  - `CROSS(C,LAST_HIGH_P)` → 收盘价上穿最后一个高点
  - `CROSS(LAST_LOW_P,C)` → 最后一个低点上穿收盘价（即收盘价下穿低点）

**核心逻辑**：
- `HH+HL` = 上涨结构突破（BOS_BULL）
- `LL+LH` = 下跌结构突破（BMS_BEAR）
- `CROSS(C,LAST_HIGH_P)` = 突破最后一个高点

---

### 3.3 订单块识别（第20-30行）

```tdx
IS_BEAR_BAR:=C<O;
IS_BULL_BAR:=C>=O;
LAST_BEARBAR_N:=BARSLAST(IS_BEAR_BAR)+1;
BULL_OB_HIGH:=REF(H,LAST_BEARBAR_N);
BULL_OB_LOW:=REF(L,LAST_BEARBAR_N);
BULL_OB_VALID:=HHV(C,MIN(LAST_BEARBAR_N,60))>BULL_OB_HIGH AND BOS_BULL;
LAST_BULLBAR_N:=BARSLAST(IS_BULL_BAR)+1;
BEAR_OB_HIGH:=REF(H,LAST_BULLBAR_N);
BEAR_OB_LOW:=REF(L,LAST_BULLBAR_N);
BEAR_OB_VALID:=LLV(C,MIN(LAST_BULLBAR_N,60))<BEAR_OB_LOW AND BMS_BEAR;
IN_BULL_OB:=C<=BULL_OB_HIGH AND C>=BULL_OB_LOW AND BULL_OB_VALID;
IN_BEAR_OB:=C>=BEAR_OB_LOW AND C<=BEAR_OB_HIGH AND BEAR_OB_VALID;
```

**函数详解**：

#### `MIN(A,B)` - 取最小值
- **语法**：`MIN(数据A,数据B)`
- **作用**：返回A和B中的较小值
- **示例**：
  - `MIN(10,20)` = 10
  - `MIN(LAST_BEARBAR_N,60)` = 取"最后阴线距今天数"和"60"中的较小值
- **SMC中的用法**：
  - `MIN(LAST_BEARBAR_N,60)` → 限制最大回溯周期为60天
  - 避免距离太远的订单块失效

**核心逻辑**：
1. `BARSLAST(IS_BEAR_BAR)+1` → 找最后一个阴线距今天数
2. `REF(H,LAST_BEARBAR_N)` → 引用最后一个阴线的高点
3. `HHV(C,MIN(...,60))>BULL_OB_HIGH` → 后续价格突破该阴线高点
4. `C<=BULL_OB_HIGH AND C>=BULL_OB_LOW` → 当前价格回到订单块区域

---

### 3.4 FVG识别（第32-48行）

```tdx
K1_H:=REF(H,2);
K1_L:=REF(L,2);
BULL_FVG:=L>K1_H AND (L-K1_H)/(K1_H+0.001)>0.003;
BFVG_TOP:=L;
BFVG_BOT:=K1_H;
BEAR_FVG:=K1_L>H AND (K1_L-H)/(H+0.001)>0.003;
SFVG_TOP:=K1_L;
SFVG_BOT:=H;
LAST_BFVG_N:=BARSLAST(BULL_FVG)+1;
ACT_BFVG_TOP:=REF(BFVG_TOP,LAST_BFVG_N);
ACT_BFVG_BOT:=REF(BFVG_BOT,LAST_BFVG_N);
BFVG_FILLED:=LLV(L,MIN(LAST_BFVG_N,60))<ACT_BFVG_BOT;
BFVG_ACTIVE:=NOT(BFVG_FILLED);
LAST_SFVG_N:=BARSLAST(BEAR_FVG)+1;
ACT_SFVG_TOP:=REF(SFVG_TOP,LAST_SFVG_N);
ACT_SFVG_BOT:=REF(SFVG_BOT,LAST_SFVG_N);
SFVG_FILLED:=HHV(H,MIN(LAST_SFVG_N,60))>ACT_SFVG_TOP;
SFVG_ACTIVE:=NOT(SFVG_FILLED);
IN_BULL_FVG:=C<=ACT_BFVG_TOP AND C>=ACT_BFVG_BOT AND BFVG_ACTIVE;
IN_BEAR_FVG:=C>=ACT_SFVG_BOT AND C<=ACT_SFVG_TOP AND SFVG_ACTIVE;
```

**函数详解**：

#### `NOT(X)` - 逻辑非
- **语法**：`NOT(条件)`
- **作用**：条件取反
- **示例**：
  - `NOT(C>O)` = 不是阳线（即阴线或平盘）
- **SMC中的用法**：
  - `NOT(BFVG_FILLED)` → FVG未被填补
  - 用于判断FVG是否仍然有效

**核心逻辑**：
1. `L>K1_H` → 今日最低价 > 2天前最高价（出现缺口）
2. `(L-K1_H)/(K1_H+0.001)>0.003` → 缺口幅度>0.3%（过滤噪音）
3. `LLV(L,MIN(...,60))<ACT_BFVG_BOT` → 后续价格回补缺口
4. `NOT(BFVG_FILLED)` → FVG未被填补,仍然有效

**为什么加0.001？**
- 避免除以0导致错误
- 当`K1_H=0`时,`K1_H+0.001=0.001`,不会报错

---

### 3.5 流动性猎杀（第50-53行）

```tdx
LIQ_HIGH20:=HHV(H,20);
LIQ_LOW20:=LLV(L,20);
HUNT_HIGH:=H>REF(LIQ_HIGH20,1) AND C<REF(LIQ_HIGH20,1) AND C<O;
HUNT_LOW:=L<REF(LIQ_LOW20,1) AND C>REF(LIQ_LOW20,1) AND C>O;
```

**核心逻辑**：
1. `H>REF(LIQ_HIGH20,1)` → 今日最高价突破昨日20日高点
2. `C<REF(LIQ_HIGH20,1)` → 但收盘价回落到20日高点之下
3. `C<O` → 且收阴线
4. 这是典型的"假突破"或"流动性猎杀"

---

### 3.6 信号生成（第55-57行）

```tdx
COND_BUY:=BOS_BULL AND (IN_BULL_OB OR IN_BULL_FVG OR HUNT_LOW);
COND_SELL:=BMS_BEAR AND (IN_BEAR_OB OR IN_BEAR_FVG OR HUNT_HIGH);
BUY_SIG:=FILTER(COND_BUY,5);
SELL_SIG:=FILTER(COND_SELL,5);
```

**核心逻辑**：
- 买入信号 = 上涨结构 + (订单块 OR FVG OR 流动性猎杀)
- 卖出信号 = 下跌结构 + (订单块 OR FVG OR 流动性猎杀)
- `FILTER(...,5)` → 5天内不重复触发

---

### 3.7 绘图输出（第59-70行）

```tdx
STICKLINE(1,LAST_HIGH_P,LAST_HIGH_P*(1-0.0001),3,0),COLORFF4444;
STICKLINE(1,LAST_LOW_P,LAST_LOW_P*(1+0.0001),3,0),COLOR00FF00;
STICKLINE(BULL_OB_VALID,BULL_OB_HIGH,BULL_OB_LOW,5,1),COLOR0055FF;
STICKLINE(BEAR_OB_VALID,BEAR_OB_HIGH,BEAR_OB_LOW,5,1),COLORFF8800;
STICKLINE(BFVG_ACTIVE,ACT_BFVG_TOP,ACT_BFVG_BOT,4,1),COLORAA44FF;
STICKLINE(SFVG_ACTIVE,ACT_SFVG_TOP,ACT_SFVG_BOT,4,1),COLORFFAA00;
DRAWICON(BREAK_HIGH,L*0.995,3);
DRAWICON(BREAK_LOW,H*1.005,4);
DRAWICON(BUY_SIG,L*0.98,1);
DRAWICON(SELL_SIG,H*1.02,2);
DRAWICON(HUNT_LOW,L*0.97,1);
DRAWICON(HUNT_HIGH,H*1.03,2);
```

**函数详解**：

#### `STICKLINE(COND,P1,P2,W,T)` - 绘制柱状线
- **语法**：`STICKLINE(条件,价格1,价格2,宽度,类型)`
- **参数说明**：
  - `条件`：何时绘制
  - `价格1/价格2`：柱状线的起止价格
  - `宽度`：线宽（0-10）
  - `类型`：0=空心,1=实心
- **示例**：
  - `STICKLINE(C>O,O,C,3,1)` → 阳线时绘制实心柱
- **SMC中的用法**：
  - `STICKLINE(1,LAST_HIGH_P,LAST_HIGH_P*(1-0.0001),3,0)` → 始终绘制最后高点的横线
  - `STICKLINE(BULL_OB_VALID,BULL_OB_HIGH,BULL_OB_LOW,5,1)` → 订单块有效时绘制实心柱

#### `DRAWICON(COND,P,ICON)` - 绘制图标
- **语法**：`DRAWICON(条件,价格,图标编号)`
- **参数说明**：
  - `条件`：何时绘制
  - `价格`：图标位置
  - `图标编号`：1-12（不同图标）
- **示例**：
  - `DRAWICON(CROSS(C,MA5),L,1)` → 上穿时在最低价位置绘制图标1
- **SMC中的用法**：
  - `DRAWICON(BUY_SIG,L*0.98,1)` → 买入信号时在最低价下方2%位置绘制图标

**为什么用`L*0.98`？**
- 避免图标与K线重叠
- `L*0.98` = 最低价下方2%的位置

---

## 四、核心设计模式总结

### 4.1 动态周期模式

**模式**：`BARSLAST(...)+1` → `REF(...,BARSLAST(...)+1)`

**示例**：
```tdx
LAST_H_N:=BARSLAST(LOCAL_HIGH)+1;  // 最后高点距今天数
LAST_HIGH_P:=REF(H,LAST_H_N);      // 引用最后高点的价格
```

**优点**：
- 精确定位关键点位
- 不受固定周期限制

---

### 4.2 有效性验证模式

**模式**：识别 → 验证 → 失效判断

**示例**：
```tdx
// 1. 识别订单块
BULL_OB_HIGH:=REF(H,LAST_BEARBAR_N);

// 2. 验证有效性（后续价格突破）
BULL_OB_VALID:=HHV(C,MIN(LAST_BEARBAR_N,60))>BULL_OB_HIGH AND BOS_BULL;

// 3. 判断是否在订单块内
IN_BULL_OB:=C<=BULL_OB_HIGH AND C>=BULL_OB_LOW AND BULL_OB_VALID;
```

---

### 4.3 信号过滤模式

**模式**：`FILTER(条件,N)`

**示例**：
```tdx
BUY_SIG:=FILTER(COND_BUY,5);  // 5天内不重复触发
```

**优点**：
- 避免连续触发
- 减少噪音信号

---

### 4.4 防除零模式

**模式**：`分子/(分母+0.001)`

**示例**：
```tdx
BULL_FVG:=L>K1_H AND (L-K1_H)/(K1_H+0.001)>0.003;
```

**优点**：
- 避免除以0错误
- 不影响计算结果（0.001很小）

---

## 五、可复用代码片段

### 5.1 动态高低点识别

```tdx
// 识别摆动高点（11日窗口,5日过滤）
LH_RAW:=REF(H,5)=HHV(H,11);
LOCAL_HIGH:=FILTER(LH_RAW,5);
LAST_H_N:=BARSLAST(LOCAL_HIGH)+1;
LAST_HIGH_P:=REF(H,LAST_H_N);
```

### 5.2 订单块识别框架

```tdx
// 找最后一个反向K线
LAST_BEARBAR_N:=BARSLAST(C<O)+1;
OB_HIGH:=REF(H,LAST_BEARBAR_N);
OB_LOW:=REF(L,LAST_BEARBAR_N);

// 验证有效性（后续突破）
OB_VALID:=HHV(C,MIN(LAST_BEARBAR_N,60))>OB_HIGH;

// 判断是否回到订单块
IN_OB:=C<=OB_HIGH AND C>=OB_LOW AND OB_VALID;
```

### 5.3 FVG识别框架

```tdx
// 识别缺口
K1_H:=REF(H,2);
FVG:=L>K1_H AND (L-K1_H)/(K1_H+0.001)>0.003;

// 记录缺口位置
FVG_TOP:=L;
FVG_BOT:=K1_H;

// 判断是否被填补
LAST_FVG_N:=BARSLAST(FVG)+1;
ACT_FVG_TOP:=REF(FVG_TOP,LAST_FVG_N);
ACT_FVG_BOT:=REF(FVG_BOT,LAST_FVG_N);
FVG_FILLED:=LLV(L,MIN(LAST_FVG_N,60))<ACT_FVG_BOT;
FVG_ACTIVE:=NOT(FVG_FILLED);
```

---

## 六、完整函数速查表

| 函数 | 语法 | 作用 | 示例 |
|------|------|------|------|
| `REF(X,N)` | `REF(数据,周期)` | 引用N周期前的数据 | `REF(C,1)` = 昨日收盘价 |
| `HHV(X,N)` | `HHV(数据,周期)` | N周期内最高值 | `HHV(H,20)` = 20日最高价 |
| `LLV(X,N)` | `LLV(数据,周期)` | N周期内最低值 | `LLV(L,20)` = 20日最低价 |
| `BARSLAST(X)` | `BARSLAST(条件)` | 条件最后成立距今天数 | `BARSLAST(C>O)` = 最后阳线距今天数 |
| `FILTER(X,N)` | `FILTER(条件,周期)` | N周期内不重复触发 | `FILTER(信号,5)` = 5天内不重复 |
| `MIN(A,B)` | `MIN(数据A,数据B)` | 取最小值 | `MIN(10,20)` = 10 |
| `MAX(A,B)` | `MAX(数据A,数据B)` | 取最大值 | `MAX(10,20)` = 20 |
| `CROSS(A,B)` | `CROSS(数据A,数据B)` | A上穿B | `CROSS(C,MA5)` = 上穿5日线 |
| `NOT(X)` | `NOT(条件)` | 逻辑非 | `NOT(C>O)` = 不是阳线 |
| `STICKLINE(...)` | `STICKLINE(条件,P1,P2,W,T)` | 绘制柱状线 | 见上文详解 |
| `DRAWICON(...)` | `DRAWICON(条件,P,ICON)` | 绘制图标 | 见上文详解 |
| `MA(X,N)` | `MA(数据,周期)` | 简单移动平均 | `MA(C,5)` = 5日均线 |
| `EMA(X,N)` | `EMA(数据,周期)` | 指数移动平均 | `EMA(C,12)` = 12日EMA |
| `COUNT(X,N)` | `COUNT(条件,周期)` | N周期内条件成立次数 | `COUNT(C>O,10)` = 10日内阳线天数 |
| `IF(C,A,B)` | `IF(条件,值A,值B)` | 条件判断 | `IF(C>O,1,0)` = 阳线返回1 |
