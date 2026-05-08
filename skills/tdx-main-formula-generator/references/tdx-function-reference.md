# 通达信公式函数完整参考手册

> 整理自通达信公式编辑器内置函数体系，覆盖主图/副图/选股/预警四类公式。
> ⚠️ 标注的函数存在版本兼容性风险或未来函数风险，生成公式时优先避免或明确标注。
> 🚫 标注的为保留名/禁用变量名，自定义变量名不能与之重名。

---

## 一、数学运算函数

| 函数 | 语法 | 说明 |
|------|------|------|
| ABS | ABS(X) | 绝对值 |
| SQRT | SQRT(X) | 平方根 |
| MAX | MAX(A,B) | 两值取大 |
| MIN | MIN(A,B) | 两值取小 |
| MOD | MOD(M,N) | M除以N的余数 |
| INTPART | INTPART(X) | 取整数部分 |
| FRACPART | FRACPART(X) | 取小数部分 |
| CEILING | CEILING(X) | 向上取整 |
| FLOOR | FLOOR(X) | 向下取整 |
| ROUND | ROUND(X,N) | 四舍五入到N位小数 |
| SIGN | SIGN(X) | 符号函数，正=1负=-1零=0 |
| LOG | LOG(X) | 以10为底对数 |
| LN | LN(X) | 自然对数 |
| EXP | EXP(X) | e的X次方 |
| POW | POW(X,N) | X的N次方 |
| SIN | SIN(X) | 正弦（弧度） |
| COS | COS(X) | 余弦（弧度） |
| TAN | TAN(X) | 正切（弧度） |
| ASIN | ASIN(X) | 反正弦 |
| ACOS | ACOS(X) | 反余弦 |
| ATAN | ATAN(X) | 反正切 |

---

## 二、引用函数（时间序列）

| 函数 | 语法 | 说明 | 风险 |
|------|------|------|------|
| REF | REF(X,N) | 引用N期前的X值 | ✅ |
| REFV | REFV(X,N) | 同REF | ✅ |
| HHVBARS | HHVBARS(X,N) | X在N周期内最高值距今bar数 | ✅ |
| LLVBARS | LLVBARS(X,N) | X在N周期内最低值距今bar数 | ✅ |
| BARSLAST | BARSLAST(X) | 上一次X为真距今bar数 | ✅ |
| BARSLASTCOUNT | BARSLASTCOUNT(X) | X连续为真的bar数 | ✅ 新版 |
| BARSCOUNT | BARSCOUNT(X) | X有效值的总bar数 | ✅ |
| BARSSINCE | BARSSINCE(X) | 同BARSLAST | ✅ |
| FUTURE | FUTURE(X,N) | 引用N期后数据 | ⚠️ 未来函数禁用 |

---

## 三、统计函数

| 函数 | 语法 | 说明 | 风险 |
|------|------|------|------|
| SUM | SUM(X,N) | N周期X之和，N=0为全历史 | ✅ |
| COUNT | COUNT(X,N) | N周期内X为真的次数 | ✅ |
| HHV | HHV(X,N) | N周期内X最大值 | ✅ |
| LLV | LLV(X,N) | N周期内X最小值 | ✅ |
| SUMBARS | SUMBARS(X,A) | X从当前向前累加到>=A所需bar数 | ✅ |
| FILTER | FILTER(X,N) | X满足后N周期内不再触发 | ✅ |
| FILTERX | FILTERX(X,N) | 从左到右过滤（同FILTER方向相反） | ⚠️ 部分版本 |
| EVERY | EVERY(X,N) | N周期内X每次都为真 | ✅ |
| EXIST | EXIST(X,N) | N周期内X至少一次为真 | ✅ |
| LAST | LAST(X,A,B) | A到B周期前X是否持续为真 | ✅ |
| STDP | STDP(X,N) | N周期X标准差（总体） | ✅ |
| STD | STD(X,N) | N周期X标准差（样本） | 🚫 STD为保留名，变量名禁用 |
| VAR | VAR(X,N) | N周期X方差（样本） | ✅ |
| VARP | VARP(X,N) | N周期X方差（总体） | ✅ |
| COVAR | COVAR(X,Y,N) | N周期X与Y协方差 | ✅ 新版 |
| CORREL | CORREL(X,Y,N) | N周期X与Y相关系数 | ✅ 新版 |
| SLOPE | SLOPE(X,N) | N周期X的线性回归斜率 | ✅ 新版 |
| FORCAST | FORCAST(X,N) | N周期线性回归预测值（末端） | ✅ |
| DEVSQ | DEVSQ(X,N) | N周期X离差平方和 | ✅ |

---

## 四、均线/平滑函数

| 函数 | 语法 | 说明 | 风险 |
|------|------|------|------|
| MA | MA(X,N) | N周期简单均线 | 🚫 MA为保留名，变量名禁用 |
| EMA | EMA(X,N) | N周期指数移动均线（权重递减） | ✅ |
| SMA | SMA(X,N,M) | N周期加权均线，权重M（Wilder式） | ✅ |
| WMA | WMA(X,N) | N周期线性加权移动均线 | ✅ |
| DMA | DMA(X,A) | 动态均线，A为平滑系数(0<A<1) | ✅ |
| EXPMA | EXPMA(X,N) | 同EMA | ✅ |
| MEMA | MEMA(X,N) | 平滑移动均线（修正EMA） | ✅ |
| TMA | TMA(X,N,M) | 三重平滑均线 | ✅ 新版 |

---

## 五、逻辑/条件函数

| 函数 | 语法 | 说明 | 风险 |
|------|------|------|------|
| IF | IF(X,A,B) | X为真返回A，否则B | ✅ |
| IFF | IFF(X,A,B) | 同IF | ✅ |
| IFAND | IFAND(A,B,X,Y) | A且B为真返回X，否则Y | ✅ |
| IFOR | IFOR(A,B,X,Y) | A或B为真返回X，否则Y | ✅ |
| AND | A AND B | 逻辑与 | ✅ |
| OR | A OR B | 逻辑或 | ✅ |
| NOT | NOT(X) | 逻辑非，必须加括号 | ⚠️ 裸NOT X报错，必须写NOT(X) |
| CROSS | CROSS(A,B) | A从下向上穿越B（金叉） | ✅ |
| LONGCROSS | LONGCROSS(A,B,N) | A持续N周期低于B后上穿 | ✅ |
| UPNDAY | UPNDAY(X,N) | X连续N天上涨 | ✅ |
| DOWNNDAY | DOWNNDAY(X,N) | X连续N天下跌 | ✅ |
| NDAY | NDAY(X,Y,N) | X连续N天大于Y | ✅ |

---

## 六、K线基础变量

| 变量 | 说明 | 备注 |
|------|------|------|
| OPEN / O | 开盘价 | ✅ |
| HIGH / H | 最高价 | ✅ |
| LOW / L | 最低价 | ✅ |
| CLOSE / C | 收盘价 | ✅ |
| VOL / V | 成交量（股） | ✅ |
| AMOUNT | 成交额（元） | ✅ |
| VOLR | 量比 | ✅ |
| ADVANCE | 上涨家数（大盘指数用） | ✅ |
| DECLINE | 下跌家数（大盘指数用） | ✅ |
| CAPITAL | 流通股本 | ✅ |
| TOTCAP | 总股本 | ✅ |

---

## 七、绘图函数

| 函数 | 语法 | 说明 | 风险 |
|------|------|------|------|
| DRAWLINE | DRAWLINE(C1,V1,C2,V2,EX) | 两点连线，EX=1延伸 | ⚠️ 未来函数风险，BACKSET相关 |
| DRAWICON | DRAWICON(C,P,T) | 条件C时在P位置画图标T（1~n） | ✅ 必须三参数独立调用 |
| DRAWTEXT | DRAWTEXT(C,P,'TXT') | 条件C时在P位置写文字 | ✅ |
| DRAWNUMBER | DRAWNUMBER(C,P,N) | 条件C时在P位置写数字N | ✅ |
| DRAWBAND | DRAWBAND(H,CH,L,CL) | 画带状区域 | ✅ |
| STICKLINE | STICKLINE(C,P1,P2,W,E) | 条件C时画P1~P2间宽W竖线，E=0不空心 | ✅ |
| POLYLINE | POLYLINE(C,P) | 满足C的K线位置P值逐点连线 | ✅ |
| FILLRGN | FILLRGN(C,L1,L2) | L1>L2时填色 | ✅ 新版 |
| DRAWKLINE | DRAWKLINE(H,O,L,C) | 画自定义K线 | ✅ |
| BACKSET | BACKSET(C,N) | ⚠️ 条件C满足时向前N根K线置真 | ⚠️ 未来函数风险 |

### 绘图属性关键字（接在输出行末）

```
COLORWHITE / COLORRED / COLORGREEN / COLORBLUE
COLORYELLOW / COLORCYAN / COLORMAGENTA / COLORGRAY
COLOR+6位十六进制  如：COLORFFAA00
COLORRGB(R,G,B)   如：COLORRGB(255,128,0)
LINETHICK1 ~ LINETHICK7
DOTLINE（虚线）
DASHLINE（破折线）
NODRAW（不绘制，仅计算）
NOFRAME（不显示在图例）
DRAWNULL（该点无效不绘制）
```

### 项目级安全约定（高优先级，覆盖通用语法）

1. **输出行标准格式固定为**：`标签名:表达式或变量,线型,颜色;`
2. **属性顺序必须是“线型在前，颜色在后”**，不要写反
3. `LINEDOT` 不是合法关键字，虚线统一使用 `DOTLINE`
4. `COLORWHITE` 兼容性差，项目内默认用 `COLORGRAY / COLORYELLOW / COLORCYAN` 等安全色替代
5. 区间填充项目内默认优先 `STICKLINE`，不要把 `FILLRGN/FILLRGB` 当成首选
6. 分段着色优先用 `IF(COND,VAL,DRAWNULL)`，不要为了配色引入未来函数

---

## 八、技术指标内置函数（保留名警告）

以下均为通达信内置计算函数，**同时也是保留名，自定义变量不能与之同名**：

| 函数/保留名 | 说明 | 风险 |
|------------|------|------|
| RSI(X,N) | N周期RSI | 🚫 RSI为保留名 |
| MA(X,N) | N周期简单均线 | 🚫 MA为保留名 |
| MACD(S,L,M) | MACD指标 | 🚫 MACD为保留名 |
| KDJ(N,M1,M2) | KDJ随机指标 | 🚫 KDJ为保留名 |
| BOLL(N,P) | 布林带 | 🚫 BOLL为保留名 |
| TR | 真实波幅（=MAX(H-L, ABS(H-REF(C,1)), ABS(L-REF(C,1)))） | 🚫 TR为保留名，自定义变量改用TRX/ATR_X等 |
| ATR(N) | N周期平均真实波幅 | 🚫 ATR为保留名 |
| SAR(N,S,M) | 抛物线转向指标 | 🚫 SAR为保留名 |
| CCI(N) | 顺势指标 | 🚫 CCI为保留名 |
| WR(N) | 威廉指标 | 🚫 WR为保留名 |
| BIAS(N) | 乖离率 | 🚫 BIAS为保留名 |
| DMI | 趋向指标 | 🚫 DMI为保留名 |
| OBV | 能量潮 | 🚫 OBV为保留名 |
| STD | 标准差函数 | 🚫 STD为保留名 |

---

## 九、选股/预警公式规范

### 选股公式

```
{格式：条件表达式赋值给XG}
XG: 买入条件表达式;

{示例：5日均线上穿20日均线}
XG: CROSS(MA(C,5), MA(C,20));
```

### 预警公式

```
{格式：条件表达式赋值给ALERT或直接写条件}
ALERT: 条件表达式;

{示例：价格突破20日最高}
ALERT: C > REF(HHV(H,20),1);
```

**注意事项：**
- 选股/预警公式中不能包含主图绘图语句（DRAWLINE/STICKLINE等）
- XG和ALERT结果只能是0或1（布尔值）
- 不支持动态窗口、跨标的引用、实时tick数据

---

## 十、高风险函数清单（生成时默认避免）

| 函数 | 风险原因 | 替代方案 |
|------|---------|----------|
| BACKSET(C,N) | 未来函数，向前赋值 | 改用BARSLAST或状态机 |
| DRAWLINE(C1,V1,C2,V2,1) | EX=1时延伸到未来，有未来函数风险 | EX=0或改用POLYLINE |
| FUTURE(X,N) | 直接引用未来数据 | 禁用 |
| ZIG(K,N) | 转折点函数，重绘型未来函数 | 禁用，改用分型状态机 |
| ZIGZAG(N) | 同ZIG | 禁用 |
| TOPBOTTOM | 顶底判断，重绘型 | 禁用 |
| NOT X（裸写法） | 部分版本报错 | 必须改为NOT(X)或X=0 |
| TR（作变量名） | 与内置真实波幅保留名冲突 | 改用TRX/ATRX/TRVAL等 |
| MA/RSI/ATR/STD/OBV（作变量名） | 与内置函数保留名冲突 | 加后缀区分如MA5X/RSIX |

---

## 十一、版本兼容性对照

| 函数 | 老版本（2010以前） | 新版本（2015+） | 备注 |
|------|-----------------|----------------|------|
| CORREL/COVAR/SLOPE | 不支持 | ✅ 支持 | 需新版 |
| BARSLASTCOUNT | 不支持 | ✅ 支持 | 需新版 |
| FILTERX | 部分支持 | ✅ 支持 | 建议测试 |
| FILLRGN | 不支持 | ✅ 支持 | 需新版 |
| TMA/TEMA/DEMA | 不支持 | ✅ 支持 | 需新版 |
| DRAWRECTREL | 不支持 | ✅ 支持 | 需新版 |
| POLYLINE | ✅ 支持 | ✅ 支持 | 全版本 |
| SUMBARS | ✅ 支持 | ✅ 支持 | 全版本 |
| DRAWICON/DRAWTEXT | ✅ 支持 | ✅ 支持 | 全版本 |

**首版公式默认只用全版本支持函数，新版函数需在假设说明中标注。**

---

## 十二、常见报错与修复

| 报错信息 | 根因 | 修复方法 |
|---------|------|----------|
| 函数带的参数太少，至少要有N个参数 | DRAWICON/DRAWTEXT参数不足或嵌套在IF里 | 改为独立三参数写法 |
| 某个操作数没有相应的操作符匹配 | 裸NOT X写法 | 改为NOT(X)或X=0 |
| 变量XXX与函数名重复 | 自定义变量名与保留名冲突 | 加后缀区分 |
| 公式有未来函数 | 使用了BACKSET/ZIG/DRAWLINE延伸等 | 替换为无未来函数写法 |
| 绘图语句出现在选股公式 | 选股公式混入了DRAWLINE等 | 删除所有绘图语句 |