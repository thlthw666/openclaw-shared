# 通达信指标编写正负面清单 + 创新亮点使用清单

> 基于量化知识库三篇实战笔记提炼：ARIMA近似副图、三重RSI副图、OFI订单流副图
> 结合历史报错经验与兼容性教训整理。

---

## 一、正面清单（推荐写法）

### 变量命名
- 自定义变量名加后缀区分：TRX / RSIX / MA200 / ATRVX（避免与保留名冲突）
- 中间变量用全大写+下划线：OBV_UP / OBV_DN / HLRNG / JOINTSM
- 条件变量用 COND+序号：COND1 / COND2 / BUYSIG / SELLSIG
- **单个标识符最长不超过 15 个字符**（通达信硬约束）；变量名/输出线名都按这个限制命名，如 `NONRS_LINE`、`HYPE_SCORE`，不要写 `NON_RESONANCE_LINE`
- **不要偷懒用超短高风险名**：`LN`、`TR`、`MA`、`STD` 这类虽然短，但极易与系统函数/保留名冲突；优先改成 `LN1 / TRX / MA5X / STDX`

### 信号标记
- DRAWICON 必须独立三参数：DRAWICON(条件, 价格位置, 图标编号)
- DRAWTEXT 同理独立调用：DRAWTEXT(条件, 价格位置, '文字')
- 不嵌套在 IF 表达式里

### 逻辑条件
- NOT 必须加括号：NOT(X) 或改用 X=0
- 多条件用 AND 连接：COND1 AND COND2 AND COND3
- 穿越用 CROSS(A,B)：上穿，CROSS(B,A) = 下穿

### 防除零保护
- 分母加小量：VOL+1 / H-L+0.001
- 示例：OFIRAW:=(OBV_UP-OBV_DN)/(VOL+1)

### 平滑处理
- 原始信号先用 EMA 平滑再输出：JOINTSM:=EMA(JOINT,5)
- 降噪优先用 EMA，窗口 3~5

### 副图输出规范
- 主线优先用 `LINETHICK2,COLORYELLOW` / `LINETHICK2,COLORCYAN` / `LINETHICK2,COLORMAGENTA`
- 辅助线优先用 `DOTLINE,COLORGRAY`
- 零轴优先用 `DOTLINE,COLORGRAY` 或 `LINETHICK1,COLORGRAY`
- 阈值线优先用 `DOTLINE,COLORRED` / `DOTLINE,COLORGREEN`
- **属性顺序固定**：`标签:表达式,线型,颜色;`，不要写成颜色在前
- **白色默认禁用**：`COLORWHITE` 兼容性差，除非用户实测本机版本稳定

### 参数平稳性
- AR 系数之和必须 < 1（φ1+φ2 < 1），避免发散
- 示例：φ1=0.6, φ2=0.3，φ1+φ2=0.9 < 1 ✅

---

## 二、负面清单（禁止/高风险写法）

### 🚫 保留名变量（绝对禁用）
| 禁用变量名 | 原因 | 替代写法 |
|-----------|------|----------|
| TR | 内置真实波幅 | TRX / TRVAL |
| MA | 内置均线函数 | MA200 / MAX |
| RSI | 内置RSI函数 | RSI5 / RSIX |
| ATR | 内置ATR函数 | ATRVX / ATRX |
| STD | 内置标准差 | STDX / STDVAL |
| OBV | 内置能量潮 | OBVX / OBV_UP |
| MACD | 内置MACD | MACDX |
| KDJ | 内置KDJ | KDJX |
| BOLL | 内置布林带 | BOLLX |
| SAR | 内置SAR | SARX |
| CCI | 内置CCI | CCIX |
| LN | 内置自然对数函数 | LN1 / LNN / LOW_N |
| LOG | 内置对数函数 | LOGX / LOGV |
| EXP | 内置指数函数 | EXPX / EXPV |

### 🚫 未来函数（绝对禁用）
| 函数 | 风险 |
|------|------|
| BACKSET(C,N) | 向前赋值，重绘 |
| ZIG(K,N) | 转折点，重绘 |
| FUTURE(X,N) | 直接引用未来 |
| DRAWLINE(...,EX=1) | 延伸到未来 |
| TOPBOTTOM | 顶底判断，重绘 |

### 🚫 错误写法
| 错误 | 正确 |
|------|------|
| NOT X（裸写） | NOT(X) 或 X=0 |
| IF(C,P,DRAWICON(1)) | DRAWICON(C,P,1) 独立写 |
| SIG:IF(X,Y,DRAWNULL),DRAWICON(1) | 拆分为独立行 |
| 分母不加保护 | 加 +1 或 +0.001 |
| AR系数之和>=1 | 确保φ1+φ2 < 1 |

### ⚠️ 版本风险函数（需标注）
| 函数 | 风险 |
|------|------|
| FILTERX | 部分老版本不支持 |
| CORREL/COVAR/SLOPE | 需新版通达信 |
| FILLRGN | 需新版通达信 |
| BARSLASTCOUNT | 需新版通达信 |

---

## 三、创新亮点使用清单

### 亮点1：统计学思想近似
**来源**：ARIMA近似副图指标
**用法**：把无法在通达信直接实现的统计模型（ARIMA/GARCH等），拆解为可实现的核心组件
```
{ARIMA近似核心模式}
DF1:=C-REF(C,1);              {差分 d=1}
ARV:=φ1*DF1+φ2*REF(DF1,1);  {AR自回归惯性}
RS1:=DF1-ARV;                  {MA残差冲击}
MAV:=θ1*RS1+θ2*REF(RS1,1);  {MA衰减项}
SIGNAL:=EMA(ARV+MAV,5);       {综合平滑输出}
```
**适用**：时间序列预测类指标、惯性+冲击分解

### 亮点2：多条件分层验证
**来源**：三重RSI副图
**用法**：把复杂买入条件拆成独立 COND 变量，最后 AND 合并
```
COND1:=RSI5<30;                                    {超卖}
COND2:=RSI5<REF(RSI5,1) AND REF(RSI5,1)<REF(RSI5,2); {连续走低}
COND3:=REF(RSI5,3)<60;                             {近期有过中性状态}
COND4:=CLOSE>MA(CLOSE,200);                        {趋势过滤}
BUYSIG:=COND1 AND COND2 AND COND3 AND COND4;       {四重确认}
```
**适用**：多因子共振信号、高精度低频信号

### 亮点3：论文级理论近似
**来源**：OFI订单流副图
**用法**：从学术论文提取核心状态变量，用K线数据近似
```
{价格位置 Y（论文核心状态变量）}
HLRNG:=H-L+0.001;
YVAL:=(C-L)/HLRNG;            {归一化到[0,1]}

{订单流失衡 OFI}
OBV_UP:=VOL*(C>=O);
OBV_DN:=VOL*(C<O);
OFIRAW:=(OBV_UP-OBV_DN)/(VOL+1);

{联合信号：失衡×价格位置}
JOINT:=OFIRAW*(2*YVAL-1);     {正=买压+偏上，负=卖压+偏下}
```

### 亮点4：穷举法突破硬约束
**来源**：压缩图（CAN）指标（2026-04-22）
**核心问题**：通达信 `STICKLINE` 的 `WIDTH` 参数只能在 1-10 之间，且不能动态计算
**破解思路**：
1. 计算量能相对强度：`VOL/MA(VOL,20)*100`
2. 用非线性映射压缩到 1-10 区间：`MIN(10, MAX(1, ROUND(SQRT(相对强度/100)*10/2)))`
3. 用穷举法为每个宽度档位写一条 `STICKLINE` 语句

**核心代码模式**：
```
{量能归一化}
LIJINV:=VOL/MA(VOL,20)*100;

{宽度映射：平方根压缩极端值}
LIJINZ:=MIN(10,MAX(1,ROUND(SQRT(LIJINV/100)*10/2)));

{穷举法实现动态宽度（涨跌分别处理）}
STICKLINE(C>=O&&LIJINZ>=1&&LIJINZ<2,C,O,1,1),COLORRED;
STICKLINE(C>=O&&LIJINZ>=2&&LIJINZ<3,C,O,2,1),COLORRED;
STICKLINE(C>=O&&LIJINZ>=3&&LIJINZ<4,C,O,3,1),COLORRED;
...
STICKLINE(C>=O&&LIJINZ>=9,C,O,10,0),COLORRED;  {宽度≥6用空心柱}

STICKLINE(C<O&&LIJINZ>=1&&LIJINZ<2,C,O,1,1),COLORCYAN;
...
```

**关键技术点**：
| 技术 | 说明 | 适用场景 |
|------|------|----------|
| **平方根映射** | `SQRT(x)` 压缩极端值 | 成交量、波动率等右偏分布 |
| **区间归一化** | `(x-min)/(max-min)` 或 `x/MA(x,N)` | 自适应不同股票基准 |
| **穷举法** | 为每个档位写独立条件分支 | 突破函数参数硬约束 |
| **空心/实心切换** | 宽度≥6 用 `EMPTY=0`（空心） | 增强视觉冲击 |

**适用场景**：
- 需要动态调整K线宽度/颜色深度的可视化指标
- 需要根据数据强度调整显示效果的场景
- 任何需要突破通达信固定参数限制的情况

**工程化建议**：
- 映射函数优先用 `SQRT`（压缩适中），极端情况用 `LOG`
- 穷举法档位数建议 8-10 档（太少区分度不够，太多代码冗长）
- 涨跌分别处理时注意档位边界一致性（原文有bug：阴线跳过了 `>=3&&<4` 档位）
**适用**：将学术信号理论转化为可用指标

### 亮点4：ATR归一化
**用法**：用 ATR 对信号做归一化，消除个股价格量级差异
```
ATRVX:=EMA(MAX(MAX(H-L,ABS(H-REF(C,1))),ABS(L-REF(C,1))),14);
SIGNAL_NORM:=SIGNAL/ATRVX;    {归一化后跨股票可比}
```
**适用**：跨股票通用指标、自适应阈值

### 亮点5：双线副图（主辅分离）
**来源**：OFI副图
**用法**：副图同时输出核心信号线+辅助确认线，颜色区分
```
JOINT_L:JOINTSM,LINETHICK2,COLORYELLOW;  {主线：联合信号}
OFI_L:OFISM,LINETHICK1,COLORFFAA00;      {辅线：纯失衡率}
ZEROL:0,LINETHICK1,COLORGRAY;            {零轴}
UPL:0.15,DOTLINE,COLORRED;               {上阈值}
DNL:-0.15,DOTLINE,COLOR00FF00;           {下阈值}
```
**适用**：需要同时看信号强度和原始成分的副图

### 亮点6：CROSS+阈值信号
**用法**：用 CROSS 替代简单的 > < 判断，只在穿越时触发，避免频繁标记
```
BULLSIG:=CROSS(SIGNAL,0.15);   {上穿阈值触发}
BEARSIG:=CROSS(-0.15,SIGNAL);  {下穿负阈值触发}
DRAWICON(BULLSIG,SIGNAL,1);
DRAWICON(BEARSIG,SIGNAL,2);
```
**适用**：降低信号频率，只标记方向转变时刻

---

## 四、2026-03-31 新增：从“均线偏离度V形区域特征公式”提炼出的工程手法

### 手法1：模块化拼装，不要把“一个题目”误写成“一个公式”
**模式**：底部环境模块 + 短线触发模块 + 中周期资格模块 + 相对强弱模块 + 最终去重模块。

```text
ENV_OK   := 底部环境是否成立
TRIG_OK  := 短线拐点是否触发
QUAL_OK  := 更大周期是否给资格
REL_OK   := 相对指数位置是否足够低
FINAL_OK := ENV_OK AND TRIG_OK AND QUAL_OK AND REL_OK
```

**适用**：抄底、反转、共振、波段起爆类指标。

### 手法2：`COUNT(...,N)=1` 做“信号新鲜度控制”
**作用**：避免同一条件连续多根K线为真时反复打点。

```text
X1:=CROSS(A,B);
X2:=COUNT(X1,3)=1;   {最近3根里只接受第一次触发}
```

**适用**：买卖点、预警点、共振点、首次放量/首次拐点。

### 手法3：相对指数归一化，把“绝对跌幅”升级成“相对弱势分位”
**作用**：不只看个股跌得深不深，还看它相对指数是否已经跌到长期低位区。

```text
REL_C:=1000*C/INDEXC;
REL_POS:=(REL_C-LLV(REL_C,250))/(HHV(REL_C,250)-LLV(REL_C,250)+0.001)*100;
REL_LOW:=REL_POS<20;
```

**适用**：左侧抄底、弱转强、低位修复类指标。

### 手法4：多周期加权偏离，而不是单一均线乖离
**作用**：把 6/12/24 等不同周期偏离按主次权重组合，避免单周期噪音。

```text
BIAS_S:=(C-MA(C,6))/MA(C,6)*100;
BIAS_M:=(C-MA(C,12))/MA(C,12)*100;
BIAS_L:=(C-MA(C,24))/MA(C,24)*100;
BIAS_MIX:=(BIAS_S*2+BIAS_M*1+BIAS_L*3)/6;
```

**适用**：超跌深度、趋势过热、离均值程度评估。

### 手法5：研究层复杂，展示层克制
**原则**：中间变量可以很多，但最终图上只画“用户真正需要看的东西”。

```text
{研究层}
INTERNAL_A:=...;
INTERNAL_B:=...;
INTERNAL_C:=...;

{展示层}
主输出:FINAL_VAL,LINETHICK2,COLORYELLOW;
辅助线:REF_VAL,DOTLINE,COLORGRAY;
DRAWICON(FINAL_SIG,PRICE_POS,25);
```

**适用**：复杂共振指标、教学型指标、长期维护型指标。

### 手法6：趋势中轴优先于单点价判断（2026-04-08 新增）
**来源**：微信公众号《多空线＋市场心理：趋势斜率主力情绪量化模型指标》提炼
**核心思想**：不要直接问“今天涨没涨”，而是先定义一个**趋势参照轴**，再判断价格围绕这条轴的运行状态。

```text
PRICE_CENTER := 代表价格/加权价格
TREND_AXIS   := EMA(PRICE_CENTER + 斜率增强项, N)
ABOVE_AXIS   := C > TREND_AXIS
```

**适用**：趋势跟随、副图状态线、主图持有状态、强弱切换判断。
**工程价值**：把“主观盘感”升级成“结构化参照系”，后续可继续统计站上率、停留率、偏离度、回踩有效性。

### 手法7：用 `COUNT(...,N)/N*100` 把“盘感”量化成占比状态
**来源**：同上
**核心思想**：最近 N 根里，满足某条件的比例，比单根金叉/死叉更稳。

```text
BULL_RATIO := COUNT(C>TREND_AXIS,N)/N*100;
VOL_RATIO  := COUNT(V>MA(V,5),N)/N*100;
HOLD_RATIO := COUNT(C>MA(C,20),N)/N*100;
```

**适用**：
- 价格是否持续压在趋势轴上方
- 放量是否持续存在
- 某种状态是否已成为主导，而不是偶发

**原则**：
- 单点触发回答“有没有发生”
- 占比状态回答“最近一段时间是谁在主导”

### 手法8：位置指标负责解释状态，不负责单独发号施令
**来源**：同上（原文用 63 周期区间位置/威廉类指标配合趋势占比）
**正确用法**：
- 趋势轴/站上率 负责判断“趋势是否被占领”
- 区间位置 负责解释“当前是启动中，还是高位拥挤”

```text
RANGE_POS := (C-LLV(L,63))/(HHV(H,63)-LLV(L,63)+0.001)*100;
HOT_ZONE  := RANGE_POS>95;
COLD_ZONE := RANGE_POS<5;
```

**工程原则**：位置指标优先做“状态解释层/过滤层”，不要脱离趋势结构单独神化成买卖信号。

### 手法9：`SLOPE` / 斜率类信号必须优先考虑归一化
**来源**：同上（原文存在 `SLOPE(...)*20` 的经验放大项）
**吸收结论**：
- `SLOPE*固定常数` 可以暂时增强灵敏度
- 但跨个股、跨价位、跨波动环境不稳
- 正式工程化时，优先改成“斜率 ÷ 波动率/价格基准”

```text
ATRX:=EMA(MAX(MAX(H-L,ABS(H-REF(C,1))),ABS(L-REF(C,1))),14);
SLOPE_NORM:=SLOPE(PRICE_CENTER,N)/MAX(ATRX,0.01);
TREND_AXIS:=EMA(PRICE_CENTER+SLOPE_NORM*K,N);
```

**优先级**：
1. 斜率归一化
2. 再考虑放大倍数
3. 最后再调阈值

不要反过来只靠魔法常数硬调。

### 手法10：阈值优先走“历史分位数”，少走硬编码 95/5/7
**来源**：同上（原文使用 95、5、7 作为固定阈值）
**结论**：固定阈值能用，但更适合演示，不适合正式研究层。

```text
STATE_VAL := COUNT(C>TREND_AXIS,N)/N*100;
HI_REF    := HHV(STATE_VAL,250);
LO_REF    := LLV(STATE_VAL,250);
STATE_POS := (STATE_VAL-LO_REF)/(HI_REF-LO_REF+0.001)*100;
OVERHEAT  := STATE_POS>90;
OVERSOLD  := STATE_POS<10;
```

**适用**：不同波动风格、不同价位股票的统一口径比较。

### 手法11：变量名必须表达业务语义，不要再交付 `LIJINZ1..14`
**来源**：同上
**结论**：原文思路可取，但命名不可照抄。以后默认按“原料层 → 特征层 → 状态层 → 触发层”命名。

```text
PRICE_CENTER
PRICE_DELTA
TREND_AXIS
BULL_RATIO
RANGE_POS
OVERHEAT_FLAG
REVIVE_SIGNAL
```

**原则**：
- 能用业务含义命名，就不要用作者前缀+编号
- 复杂指标允许有层级，但不允许失去可维护性

```text
{研究层}
A1:=...;
A2:=...;
A3:=...;
A4:=...;

{展示层}
DRAWICON(FINAL_OK,PRICE_POS,25);
```

**适用**：复杂共振指标、教学型指标、长期维护型指标。

---

## 五、画线实现代码：项目级稳定写法（2026-03-31 收敛）

### 1）标准输出行模板
```text
主线:表达式,LINETHICK2,COLORYELLOW;
辅助线:表达式,DOTLINE,COLORGRAY;
零轴:0,DOTLINE,COLORGRAY;
```

### 2）区间填充统一用 `STICKLINE`
```text
STICKLINE(COND,上边界,下边界,0.5,1),COLORCYAN;
```
- `0.5`：尽量细，减少遮挡
- `1`：空心/细带，更适合主图低遮挡表达
- **不要默认用 `FILLRGN/FILLRGB`**，跨版本和跨平台迁移最容易出问题

### 3）状态分段着色用 `IF(...,值,DRAWNULL)`
```text
上升段:IF(SIG>=REF(SIG,1),SIG,DRAWNULL),LINETHICK2,COLORRED;
下降段:IF(SIG<REF(SIG,1),SIG,DRAWNULL),LINETHICK2,COLORCYAN;
```
**作用**：同一条线分段上色，不用未来函数，也不必强行拆成多根线互相覆盖。

### 4）水平参考线优先简化
```text
零轴:0,DOTLINE,COLORGRAY;
阈值上:20,DOTLINE,COLORRED;
阈值下:-20,DOTLINE,COLORGREEN;
```
**规则**：先确保“能编译 + 能看懂”，不要为了好看去冒白色/特殊线型风险。

### 5）信号标记独立写，不嵌套
```text
DRAWICON(B1,LOW*0.98,1);
DRAWTEXT(B1,LOW*0.96,'B');
DRAWICON(S1,HIGH*1.02,2);
DRAWTEXT(S1,HIGH*1.04,'S');
```
**不要写**：`IF(B1,DRAWICON(...),DRAWNULL)`

### 6）内部计算可 `NODRAW`，图上只保留必要输出
```text
动量核:MOMX,NODRAW;
信号线:EMA(MOMX,5),LINETHICK2,COLORYELLOW;
```
**作用**：保留可引用变量，但不让图面过载。

### 7）主图/副图的默认画线取向
- **主图**：少线条、少填充、少大色块，优先价格不被遮挡
- **副图**：可以用柱 + 线 + 参考线的组合，把状态讲清楚
- 如果二选一，默认把复杂状态机优先做成**副图**，主图只保留最关键执行线

---

## 六、生成公式检查清单（每次必过）

- [ ] 变量名无保留名冲突（TR/MA/RSI/ATR/STD/OBV/LN/LOG/EXP等）
- [ ] 所有标识符（变量名/输出线名）长度 <= 15 个字符
- [ ] 选股公式额外排查超短变量名，避免与系统函数撞名（如 `LN`）
- [ ] DRAWICON/DRAWTEXT 独立三参数，不嵌套在IF里
- [ ] NOT 全部加括号 NOT(X)
- [ ] 分母全部加防除零保护
- [ ] 无 BACKSET/ZIG/FUTURE 等未来函数
- [ ] 选股/预警公式无绘图语句
- [ ] AR系数之和 < 1（如有）
- [ ] 新版函数已标注版本要求
- [ ] 若用户提供了明确报错句，先对报错句做根因修正，不拍脑袋整段重写
- [ ] 用户一旦反馈编译错误，必须直接回完整可复制修正版，不只给局部diff

## 2026-04-10 新增：今天这轮错误的收口规则

### 规则1：策略正确 ≠ 交付正确
- 通达信公式交付完成的标准，不是“逻辑通了”，而是：
  1. 能复制
  2. 能编译
  3. 能显示/能选股
  4. 能和用户报错句对上根因
- 以后默认把“平台兼容”与“策略逻辑”并列成两条独立验收线。

### 规则2：变量命名要走“安全命名”，不要赌系统不重名
- 尤其在选股公式里，短变量最容易踩雷。
- 默认禁用高风险超短名：`LN / TR / MA / STD / RSI / ATR / OBV`
- 推荐模板：
```text
HN1 / LN1 / TRX / ATRX / RSI6X / STDX / OBVX
```
- 原则：**短可以，但必须安全；语义可以弱一点，不能撞系统函数。**

### 规则3：用户报错后，不允许沉默等待
- 用户一旦给出：
  - 报错句
  - 错误位置
  - 错误信息
- 默认处理顺序必须是：
  1. 先承认根因
  2. 再定位是哪一类兼容问题
  3. 直接回一份完整可复制修正版
- 不允许只回“把这一行改掉试试”。

### 规则4：选股公式优先保守，不追求花哨简写
- 选股公式只保留条件链，不混绘图，不玩复杂展示语法。
- 优先使用：
```text
COND1 / COND2 / XG
```
- 少用容易撞名的单字母/双字母短变量。

### 规则5：发送前必须过“今天这类坑”的三项快检
```text
1. 有没有变量撞内置函数名
2. 有没有标识符超过15字符
3. 如果是用户报错后的修正，回复是不是完整终版
```

## 颜色兼容性（2026-03-30 教训）

### 白色写法兼容性问题

**问题现象**：`MID50:50,COLORWHITE,LINEDOT` 和 `MID50:50,COLORFFFFFF,LINEDOT` 均报"未知字符串"错误。

**根因**：不同版本通达信对颜色支持不一致：
- `COLORWHITE` —— 部分版本不支持英文颜色名
- `COLORffffff` / `COLORFFFFFF` —— 部分版本不支持十六进制白色
- 经验：**白色是通达信兼容性最差的颜色**，各版本表现不一致

**安全颜色清单**（实测稳定）：
- `COLORRED` / `COLORGREEN` / `COLORBLUE` / `COLORYELLOW` / `COLORCYAN` / `COLORMAGENTA` / `COLORGRAY`
- 十六进制非白色：`COLOR999999` / `COLORFFAA00` / `COLOR00FF00` / `COLORFF4444`
- **白色慎用**：任何形式的白色均有兼容风险

**常数水平线颜色降级策略（优先级顺序）**：
1. 用安全颜色替代白色（如 `COLORGRAY` 代替 `COLORWHITE`）
2. 若仍报错，去掉颜色属性只保留线型：`MID50:50,DOTLINE;`
3. 绝不用 `COLORWHITE` / `COLORffffff` / `COLORFFFFFF` 做水平线颜色

**正确写法**：
```
MID50:50,DOTLINE;           {最安全，系统默认色}
MID50:50,DOTLINE,COLORGRAY; {次选，灰色替代白色}
ZEROL:0,LINETHICK1,COLORGRAY; {零轴标准写法}
```

---

## 线型关键字拼写（2026-03-30 教训）

**永久规则：虚线关键字是 `DOTLINE`，不是 `LINEDOT`。**

| 线型 | 正确关键字 | 错误写法 |
|------|-----------|----------|
| 虚线 | `DOTLINE` | ~~`LINEDOT`~~ |
| 实线粗细 | `LINETHICK1`~`LINETHICK7` | - |

`LINEDOT` 在所有版本通达信中均不存在，会报"未知字符串"。

---

## 输出行实现铁律（2026-03-30~31 收敛版）

**问题现象**：`UB:BOLL+2*STD(R,242),COLORRED,LINEDOT` 报错，容易被误判成“输出行不能含运算表达式”。

**真实根因拆解**：
1. `LINEDOT` 是错误关键字，正确写法是 `DOTLINE`
2. 属性顺序写反了：**必须先线型，后颜色**
3. 某些白色/异常颜色写法会放大报错概率

**当前项目级规则（永久）**：
- 输出行标准格式：`标签名:表达式或变量,线型,颜色;`
- **表达式可以直接写在冒号右边**，不是必须先拆成中间变量
- 但当表达式过长、需复用、或要单独调试时，**推荐**先 `:=` 再输出，提升可读性与排错效率
- 线型只用稳定集合：`LINETHICK1~7` / `DOTLINE`
- 颜色优先用安全色：`COLORRED/COLORGREEN/COLORBLUE/COLORYELLOW/COLORCYAN/COLORMAGENTA/COLORGRAY`

**错误写法**：
```
UB:BOLL+2*STD(R,242),COLORRED,LINEDOT;
```

**正确写法（直接表达式版）**：
```
UB:BOLL+2*STD(R,242),DOTLINE,COLORRED;
```

**正确写法（中间变量版，推荐复杂场景）**：
```
UBV:=BOLL+2*STD(R,242);
UB:UBV,DOTLINE,COLORRED;
```

---

## 区间填充函数兼容性（2026-03-28 教训）

**永久规则：通达信两线之间填充颜色，一律用 STICKLINE，绝不用 FILLRGN/FILLRGB。**

| 平台 | 区间填充函数 |
|------|------------|
| 文华软件 | FILLRGN |
| 同花顺 | FILLRGN |
| 通达信 | **STICKLINE**（无专用填充函数）|

正确写法：
```
STICKLINE(条件, 线1, 线2, 0.5, 1), 颜色;  {宽度0.5极细+半透明=近似填充效果}
```

错误来源：从文华/同花顺公式移植时，FILLRGN直接复制会导致「括号前不是函数」报错。

## 主图价格线条显示规则（2026-03-28 教训）

**永久规则：通达信主图不能用「变量名:价格值」直接输出价格绝对值线条。**

### 问题根因
通达信主图的独立输出线（如 `RESIST:LAST_HIGH_P`）会因Y轴范围问题导致：
- 线条超出可视范围不显示
- 被K线覆盖
- 显示为价格轴上的静态值而非图形线条

### 正确方案：STICKLINE极细色条模拟水平线
```
{错误写法}
RESIST:LAST_HIGH_P,COLORFF4444,DOTLINE;  {主图直接输出价格值 = 不显示}

{正确写法}
STICKLINE(1,LAST_HIGH_P,LAST_HIGH_P*(1-0.0001),3,0),COLORFF4444;  {极细色条贯穿每根K线}
```

### 适用场景
- 支撑压力水平线
- 订单块OB上下沿
- FVG缺口上下沿
- 任何需要在主图显示固定价格水平线的场景

## 通达信高级编写技巧（2026-03-28 从实战指标提炼）

### 技巧一：分层命名法（前缀+序号）

适用场景：复杂指标（>10个中间变量）

```
{命名约定}
XXX1:=1;              {常数/开关层}
XXX2:=LLV(LOW,8);    {原料层 - 基础数据}
XXX5:=SMA(...);       {特征层 - 中间计算}
XXX6:=3*XXX5-...;    {信号层 - 核心逻辑}
XXX7:XXX6*XXX1,...   {输出层 - 绘图}
```

优点：层次清晰，调试时能快速定位问题层；避免命名冲突；统一前缀方便搜索替换。

### 技巧二：常数开关作全局比例控制

```
SCALE:=1;  {全局比例开关，改这一个数字影响所有乘了它的输出线}
LINE1:=(10-SIGNAL)*SCALE*6, COLOR...;
LINE2:=SIGNAL*SCALE*3, COLOR...;
```

优点：调整显示比例时只改一个变量，不用逐行找系数。

### 技巧三：DRAWTEXT_FIX相对坐标固定文字

```
{坐标格式：DRAWTEXT_FIX(条件, X相对位置0~1, Y相对位置0~1, 对齐, '文字')}
DRAWTEXT_FIX(1, 0.0, 0.8, 0, '【操作说明文字】'), COLOR0080FF;
```

优点：文字位置固定在图表特定比例位置，不受价格轴影响，永远可见。
比DRAWTEXT锚定到价格值更稳定。

### 技巧四：三层相对强弱联动框架模板

```
{可复用模板}
MKT_CHG:=(大盘指数-REF(大盘指数,1))/REF(大盘指数,1)*100;  {大盘涨跌}
SEC_CHG:=HY_INDEXC变化率;                                   {板块涨跌}
STK_CHG:=(C-REF(C,1))/REF(C,1)*100;                         {个股涨跌}

{四象限判断}
STRONG_BOTH:=STK_CHG>=SEC_CHG AND SEC_CHG>=MKT_CHG;  {板强股强}
STRONG_SEC:=STK_CHG<SEC_CHG AND SEC_CHG>=MKT_CHG;    {板强股弱}
STRONG_STK:=STK_CHG>=SEC_CHG AND SEC_CHG<MKT_CHG;    {板弱股强}
WEAK_BOTH:=STK_CHG<SEC_CHG AND SEC_CHG<MKT_CHG;      {板弱股弱}
```

### 技巧五：INBLOCK自动识别市场选对应指数

```
{根据当前股票自动选对标指数，无需手动切换}
IN_CYB:=INBLOCK('创业板');
IN_ZXB:=INBLOCK('中小板');
IN_SHA:=INBLOCK('上证Ａ股');

BENCHMARK:=IF(IN_ZXB=1,'399005$C',
           IF(IN_CYB=1,'399006$C',
           IF(IN_SHA=1,'999999$C','399001$C')));
```

适用：任何需要对标指数/板块的相对强弱指标。

### 技巧六：数值仪表盘显示（文字+数值+单位分段）

```
{三段组合，精确控制颜色和位置}
DRAWTEXT_FIX(CURRBARSCOUNT=1, 0.06, 0.01, 0, '■指标名称：'), COLORYELLOW;
DRAWNUMBER_FIX(CURRBARSCOUNT=1, 0.12, 0.01, 0, 数值变量), COLORRED;
DRAWTEXT_FIX(CURRBARSCOUNT=1, 0.145, 0.01, 0, '单位'), COLORFFCC99;
```

优点：文字/数值/单位各自独立颜色，视觉层次分明；比拼接字符串更灵活。
CURRBARSCOUNT=1表示只在最后一根K线触发（等同于ISLASTBAR）。

### 综合应用优先级

| 技巧 | 推荐使用场景 |
|------|------------|
| 分层命名 | 变量数>10的复杂副图 |
| 常数开关 | 需要统一调整显示比例 |
| DRAWTEXT_FIX相对坐标 | 固定位置的说明文字/状态标注 |
| 三层强弱框架 | 个股/板块/大盘对比类指标 |
| INBLOCK自动选指数 | 对标指数/板块涨幅比较 |
| 数值仪表盘 | 在图表角落显示关键实时数值 |

## 多板块对比类指标构建五课（2026-03-28 从板块轮动指标提炼）

### 第一课：跨标的外部数据引用

```
{语法：\"代码$字段名\"}
\"880952$ADVANCE\"   {板块上涨家数}
\"880952$DECLINE\"   {板块下跌家数}
\"000300$C\"         {沪深300收盘价}
\"SH000016$C\"       {上证50收盘价}
```

工程要点：指标输入不必局限于当前标的OHLCV，可引入板块/指数/其他股票数据。
注意：$ADVANCE/$DECLINE需要通达信本地完整日线数据，仅电脑端支持。

### 第二课：比值归一化——统一量纲

```
{占比归一化：适合家数/次数类数据}
RATIO:=ADVANCE/(ADVANCE+DECLINE+0.001);

{区间归一化：适合价格/指标类数据，输出0~1}
NORM:=(X-LLV(X,N))/(HHV(X,N)-LLV(X,N)+0.001);

{Z-score近似：适合需要偏离度的场景}
ZSCORE:=(X-MA(X,N))/(STD(X,N)+0.001);
```

工程要点：多数据叠加显示前必须归一化，否则量纲不同无法比较。

### 第三课：SUM平滑——噪音变趋势

```
{标准三步走}
RAW_SIGNAL:=每根K线的原始计算值;
SMOOTH:=SUM(RAW_SIGNAL,N);   {N=5~20，越大越平滑}
OUTPUT:SMOOTH,COLOR...;       {输出趋势线}

{SUM vs EMA vs SMA对比}
SUM  = 累积和，放大趋势，适合家数/次数类
EMA  = 指数平滑，近期权重大，适合价格类
SMA(X,N,M) = 加权平滑，M控制权重衰减
```

### 第四课：颜色聚类——视觉编码原则

```
{按产业链/属性分组着色}
科技/TMT      → COLORLIBLUE / COLOR0000FF
上游周期/资源  → COLORFF0000
中游制造       → COLORFFFF00
大消费/医药    → COLOR00FF00
金融/地产      → COLORGRAY
基础设施/公用  → COLORFF8000

{基准线/参考线 → 中性色+加粗}
BASELINE:N/2,LINETHICK5,COLORGRAY;
```

工程要点：
- 同类别用同色系，不同类别用对比色
- 基准线优先用灰/黄等安全色 + LINETHICK3-5，视觉上有层次感
- 100条线叠加时颜色比标签更快被眼睛识别

### 第五课：基准线设计——给相对信号绝对锚点

```
{三种基准线设计}
ZERO:0,LINETHICK2,COLORGRAY;            {零轴：判断正负}
MID:50,LINETHICK2,COLORGRAY;            {50轴：判断强弱中枢}
DYN:MA(SIGNAL,N),LINETHICK2,COLORYELLOW;{动态均线：判断偏离}
```

工程要点：副图指标必须有基准线，否则用户无法客观判断


## 多板块对比类指标构建五课（2026-03-28 从板块轮动指标提炼）

### 第一课：跨标的外部数据引用

通达信支持在公式里引用其他标的的特定字段，语法："代码$字段名"

常用外部数据源：
- "880952$ADVANCE"  板块上涨家数
- "880952$DECLINE"  板块下跌家数
- "000300$C"        沪深300收盘价
- "SH000016$C"      上证50收盘价
- HY_INDEXC         当前股票所属行业指数收盘价

注意：$ADVANCE/$DECLINE需要通达信本地完整日线数据，仅电脑端支持。

### 第二课：比值归一化——统一量纲

多数据叠加显示前必须归一化，否则量纲不同无法比较。

三种归一化方案：

占比归一化（适合家数/次数类）：
RATIO:=ADVANCE/(ADVANCE+DECLINE+0.001);

区间归一化（适合价格/指标类，输出0~1）：
NORM:=(X-LLV(X,N))/(HHV(X,N)-LLV(X,N)+0.001);

Z-score近似（适合偏离度场景）：
ZSCORE:=(X-MA(X,N))/(STD(X,N)+0.001);

### 第三课：SUM平滑——噪音变趋势

标准三步走：
RAW_SIGNAL:=每根K线的原始计算值;
SMOOTH:=SUM(RAW_SIGNAL,N);  {N=5~20，越大越平滑}
OUTPUT:SMOOTH,COLOR...;      {输出趋势线}

三种平滑函数对比：
- SUM   累积和，放大趋势，适合家数/次数类
- EMA   指数平滑，近期权重大，适合价格类
- SMA(X,N,M)  加权平滑，M控制权重衰减

### 第四课：颜色聚类——视觉编码原则

按产业链/属性分组着色：
- 科技/TMT      COLORLIBLUE / COLOR0000FF
- 上游周期/资源  COLORFF0000
- 中游制造       COLORFFFF00
- 大消费/医药    COLOR00FF00
- 金融/地产      COLORFFFFFF
- 基础设施/公用  COLORFF8000

基准线/参考线用中性色+加粗：
BASELINE:N/2,LINETHICK5,COLORGRAY;

工程要点：
- 同类别用同色系，不同类别用对比色
- 基准线优先用灰/黄等安全色 + LINETHICK3-5，视觉有层次感
- 100条线叠加时颜色比标签更快被眼睛识别

### 第五课：基准线设计——给相对信号绝对锚点

三种基准线设计：
- ZERO:0,LINETHICK2,COLORGRAY;              零轴：判断正负
- MID:50,LINETHICK2,COLORGRAY;              50轴：判断强弱中枢
- DYN:MA(SIGNAL,N),LINETHICK2,COLORYELLOW;  动态均线：判断偏离

工程要点：副图指标必须有基准线，否则用户无法客观判断线条高低的含义。

### 综合：多板块对比类副图指标通用骨架

步骤一：定义数据源（跨标的引用）
RAW_A:="板块A$ADVANCE"/("板块A$ADVANCE"+"板块A$DECLINE"+0.001);

步骤二：归一化（家数比值已在0~1，无需额外处理）

步骤三：平滑
N:=5;
SMOOTH_A:=SUM(RAW_A,N);

步骤四：分组着色输出
板块A:SMOOTH_A,LINETHICK1,COLOR0000FF;

步骤五：基准线
中枢线:N/2,LINETHICK3,COLORGRAY;

## 首板打板选股指标构建技巧（2026-03-28 从LIJINN系列提炼）

来源：https://mp.weixin.qq.com/s/adYrDUniDqNasNoxzXGydQ

### 创新一：主力净量公式 NET_VOL（最核心原创）

```
NET_VOL:=(C-O)/(H-L+0.001)*V;
```

拆解：
- (C-O)/(H-L+0.001) = 收盘相对开盘在全日振幅占比（方向强度，范围-1~+1）
- 乘以V = 方向强度 x 成交量 = 主力净量估算
- 正值=主动净买量大，负值=主动净卖量大

优势：一个变量同时编码"方向"和"力度"，比单纯看量或涨跌更有信息量。
可直接用作其他指标的"主力介入强度"通用代理变量。

衍生应用：
```
NET_VOL_MA:=MA(NET_VOL,5);                         {5日净量均线作基准}
NET_VOL_SURGE:=NET_VOL>NET_VOL_MA*1.5 AND NET_VOL>0; {当日净量异动}
NET_VOL_TREND:=SUM(NET_VOL,3)>SUM(REF(NET_VOL,3),3)*1.3; {近3日净量加速}
```

### 创新二：双时间框架RSI区间过滤

```
RSI6:=SMA(MAX(C-REF(C,1),0),6,1)/SMA(ABS(C-REF(C,1)),6,1)*100;
RSI12:=SMA(MAX(C-REF(C,1),0),12,1)/SMA(ABS(C-REF(C,1)),12,1)*100;
RSI_OK:=RSI6>55 AND RSI6<75 AND RSI12>50 AND RSI12<70;
```

关键设计：设定上下界区间，不是单纯RSI>50。
- 下界（>55/50）：确保趋势向上
- 上界（<75/70）：避免短期超买追高
- 双周期联动：短期（6日）强势，中期（12日）健康

通用模板：任何需要"强势但未超买"判断的场景都可套用此结构。

### 创新三：双信号OR系统（强信号+次强信号）

```
SIG_STRONG:=条件A1 AND 条件A2 AND 条件A3;  {严格条件组}
SIG_NORMAL:=条件B1 AND 条件B2 AND 条件B3;  {宽松条件组}
SIG_ANY:=SIG_STRONG OR SIG_NORMAL;          {满足其一即入池}

XG:SIG_ANY AND 确认条件1 AND 确认条件2;     {最终选股}
```

设计哲学：
- 不是非此即彼，而是两套不同严格程度的条件并行
- 严格版保证高质量，宽松版保证覆盖面
- 最终XG再加公共确认条件，两级过滤
- 适合：涨停选股、突破选股、量能异动选股等场景

### 创新四：量能三重验证体系

```
VOL_ABS:=V>MA(V,20)*2;           {绝对放量：是20日均量2倍}
VOL_REL:=V>REF(V,1)*1.5;        {相对放量：是昨日1.5倍}
VOL_NET:=NET_VOL>REF(NET_VOL,1)*2 AND NET_VOL>0;  {净量加速：方向净量是昨日2倍}
VOL_CONFIRM:=VOL_ABS AND VOL_REL AND VOL_NET;      {三重确认}
```

层层递进：
1. 绝对放量：排除低量骗线
2. 相对放量：确认量能在加速
3. 净量加速：确认主力在加速买入（非卖出）

三者缺一则不确认，大幅过滤假突破。

### 创新五：选股公式的标准输出格式

```
{选股公式标准结构}
{第一层：参数定义}
N1:=5; N2:=10; N3:=20;

{第二层：基础条件（价格/量/形态）}
COND_PRICE:=C>O AND C>MA(C,N1) AND C>MA(C,N2);
COND_VOL:=V>MA(V,N2)*1.5;
COND_RANGE:=H/L>1.06;

{第三层：核心指标计算}
NET_VOL:=(C-O)/(H-L+0.001)*V;
NET_MA:=MA(NET_VOL,N1);

{第四层：信号组合}
SIG_A:=COND_PRICE AND COND_VOL AND COND_RANGE;
SIG_B:=NET_VOL>NET_MA*1.5 AND NET_VOL>0;

{第五层：最终输出}
XG:SIG_A AND SIG_B;
```

规则：
- 用XG:作为选股输出（不是DRAWICON，不是数值线）
- 条件全为中间变量（:=），最后一行才是XG输出
- 分层命名，层次清晰
- 不能混入主图绘制语句（DRAWTEXT/DRAWICON不能在选股公式里）

### 综合应用：NET_VOL作为通用模块

NET_VOL是可以直接复用到其他指标的"乐高积木"：
- 在副图中：用NET_VOL替代普通成交量，显示有方向的量能
- 在选股中：用NET_VOL_SURGE作为主力异动过滤条件
- 在主图中：STICKLINE显示NET_VOL色柱，正值红色负值绿色
- 与RSI联动：NET_VOL>0 AND RSI在合理区间 = 主力介入+趋势健康双确认

## 复杂通达信指标构建规范（2026-03-28 从五个真实指标提炼）

来源指标：LIJINZ系列/LIJINN系列/LIJINXX系列/板块轮动/主力资金流

### 规范一：五层分离架构（必须遵守）

超过20个变量的指标，必须按以下五层组织代码：

层0 参数定义（顶部集中）：
  N1:=5; N2:=10; N3:=20;
  THRESH:=200;
  UNIT:=1;   {全局比例开关}

层1 市场环境识别：
  IS_SH:=CODELIKE('00')||CODELIKE('60');
  IS_CYB:=CODELIKE('30')||CODELIKE('68');
  ZTPCT:=IF(IS_SH,0.1,IF(IS_CYB,0.2,0.3));
  ZTP:=ZTPRICE(REF(C,1),ZTPCT);

层2 原始特征计算（原料层）：
  NET_VOL:=(C-O)/(H-L+0.001)*V;
  BODY_PCT:=ABS(C-O)/REF(C,1)*100;
  UPPER_PCT:=(H-MAX(C,O))/REF(C,1)*100;

层3 核心信号计算（加工层）：
  NET_MA:=MA(NET_VOL,N1);
  NET_SURGE:=NET_VOL>NET_MA*1.5 AND NET_VOL>0;
  RSI6:=SMA(MAX(C-REF(C,1),0),6,1)/SMA(ABS(C-REF(C,1)),6,1)*100;

层4 条件组合（决策层）：
  SIG_STRONG:=NET_SURGE AND RSI6>55 AND RSI6<75;
  VOL_OK:=V>MA(V,20)*2;

层5 绘图输出（表现层）：
  STICKLINE(NET_VOL>0,NET_VOL,0,3,0),COLORRED;
  DRAWICON(SIG_STRONG AND VOL_OK,NET_VOL,1);

核心规则：下层变量只向上传递，不能引用比自己更高层的变量。

### 规范二：命名三段式（前缀+语义+后缀）

命名格式：模块前缀_语义描述[_后缀]

模块前缀示例：
- FLOW_  资金流相关
- VOL_   量能相关
- SIG_   信号相关
- RSI_   RSI相关
- CHAN_  缠论相关

后缀约定：
- _N    归一化值
- _MA   均线值
- _OK   布尔条件
- _PCT  百分比值

示例：
FLOW_NET:=(C-O)/(H-L+0.001)*V;     {原始净量}
FLOW_NET_MA:=MA(FLOW_NET,5);        {净量均线}
FLOW_NET_OK:=FLOW_NET>FLOW_NET_MA*1.5 AND FLOW_NET>0;  {净量异动条件}
FLOW_NET_N:=FLOW_NET/MA(V,20)*100; {归一化净量}

禁用保留名（会导致编译错误）：
TR MA RSI ATR STD OBV OPEN HIGH LOW CLOSE VOLUME AMOUNT
HHV LLV REF SMA EMA WMA WINNER COST

### 规范三：全局参数开关设计

UNIT:=1;      {比例开关：改为2则全部放大2倍}
THRESH:=200;  {阈值：改一处全部生效}
PERIOD:=20;   {周期：改一处全部生效}

所有输出乘以UNIT，阈值引用THRESH，周期引用PERIOD。
禁止在代码中散落硬编码数字（如到处写*1.5、>200）。

### 规范四：双信号OR系统模板

适用场景：既要保证质量又要保证覆盖面的选股/信号指标

严格版（条件多精度高）：
SIG_STRONG:=条件A1 AND 条件A2 AND 条件A3 AND 条件A4;

宽松版（条件少覆盖广）：
SIG_NORMAL:=条件A1 AND 条件A2 AND RSI_ZONE;

合并候选池：
SIG_POOL:=SIG_STRONG OR SIG_NORMAL;

公共确认层（必须满足）：
SIG_CONFIRM:=V>MA(V,20)*2 AND NET_VOL>0;

最终输出：
XG:SIG_POOL AND SIG_CONFIRM;

### 规范五：量能三重验证标准模板

可直接复用的量能确认模块：

VOL_ABS:=V>MA(V,20)*2;                              {绝对放量}
VOL_REL:=V>REF(V,1)*1.5;                            {相对放量}
VOL_NET_ACC:=NET_VOL>REF(NET_VOL,1)*2 AND NET_VOL>0;{净量加速}
VOL_TRIPLE:=VOL_ABS AND VOL_REL AND VOL_NET_ACC;     {三重确认}

说明：
- 仅满足1-2项=可能假突破
- 三项全满足=主力真实加速进场，大幅过滤假信号

### 规范六：五类绘图输出各司其职

类型1 趋势线（连续输出）：
  LINE:SUM(NET_VOL,N2),LINETHICK2,COLORRED;

类型2 色柱（方向离散）：
  STICKLINE(VAL>0,VAL,0,3,0),COLORFF4444;
  STICKLINE(VAL<0,VAL,0,3,0),COLOR44BB44;

类型3 信号箭头（仅信号点，用BARSLAST=0确保只画最新）：
  DRAWICON(SIG AND BARSLAST(SIG)=0,VAL*1.05,1);
  DRAWICON(SIG AND BARSLAST(SIG)=0,VAL*0.95,2);

类型4 参考线/基准线（细线或虚线）：
  ZERO:0,LINETHICK1,COLORGRAY;
  STICKLINE(1,THRESH,THRESH,0.5,0),COLORGRAY;

类型5 仪表盘（DRAWTEXT_FIX+DRAWNUMBER_FIX固定坐标）：
  DRAWTEXT_FIX(CURRBARSCOUNT=1,0.02,0.05,0,'NET:'),COLORYELLOW;
  DRAWNUMBER_FIX(CURRBARSCOUNT=1,0.08,0.05,0,NET_VAL),COLORRED;

注意：DRAWTEXT_FIX坐标(x,y)是相对比例，0.0~1.0，与K线位置无关。

### 规范七：缠论回溯定位标准模板

核心函数：BARSLAST(条件) 返回上次条件为真距今多少根K线

涨停后回踩买点标准写法：
  ZT:=C=H AND C>=ZTPRICE(REF(C,1),0.1);       {涨停条件}
  LAST_ZT:=BARSLAST(ZT);                       {距最近涨停N根}
  ZT_MID:=(REF(C,LAST_ZT)+REF(O,LAST_ZT))/2;  {涨停K线中轴}
  ZT_PREV:=REF(BARSLAST(ZT),1);               {上上次涨停距今}
  BUY:=CROSS(C,ZT_MID)                         {突破涨停中轴}
       AND LAST_ZT>=2 AND LAST_ZT<=15           {时间窗口}
       AND C>MA(C,30);                           {均线过滤}

射线追踪（从信号点向右延伸N根）：
  DRAWSL(BUY,V,0,30,0),COLORMAGENTA;

### 规范八：全市场自适应涨跌停框架（必备模块）

适用所有含涨跌停判断的指标：

IS_SH:=CODELIKE('00')||CODELIKE('60');      {沪市主板}
IS_CYB:=CODELIKE('30')||CODELIKE('68');     {创业板+科创板}
IS_BJX:=CODELIKE('4')||CODELIKE('8');       {北交所}
ZT_PCT:=IF(IS_SH,0.1,IF(IS_CYB,0.2,IF(IS_BJX,0.3,0.1)));
DT_PCT:=0-ZT_PCT;
ZT_PRICE:=ZTPRICE(REF(C,1),ZT_PCT);        {涨停价}
DT_PRICE:=ZTPRICE(REF(C,1),DT_PCT);        {跌停价}
IS_ZT:=C=H AND C>=ZT_PRICE;                {涨停判断}
IS_DT:=C=L AND C<=DT_PRICE;                {跌停判断}

### 避坑速查表（从真实报错提炼）

禁用/替换对照：

| 错误写法 | 正确写法 | 原因 |
|---------|---------|------|
| FILLRGN(...) | STICKLINE(条件,高,低,0.5,1) | 函数不存在 |
| FILLRGB(...) | STICKLINE(条件,高,低,0.5,1) | 函数不存在 |
| DRAWTEXT(条件,Y,'文字') | DRAWICON(条件,Y,图标编号) | 引号粘贴变形 |
| TR:=H-L | TRX:=H-L | TR是保留名 |
| NOT X | NOT(X) 或 X=0 | 部分版本报错 |
| 主图VAR:价格 | STICKLINE(1,价格,价格*0.9999,3,0) | 主图不显示数值 |
| 选股公式含DRAWICON | 删除所有绘图语句，只保留XG: | 选股不支持绘图 |
| LJ1~LJ203递推数列 | 删除，没有任何输出价值 | 纯装饰无效代码 |
| `NAME:EXPR+运算,COLOR,线型` | 先`:=`赋中间变量，再单变量输出 | 输出行右边含运算时颜色被错误解析 |
| `LINEDOT` | `DOTLINE` | LINEDOT不存在，虚线唯一正确关键字是DOTLINE |
| `COLORWHITE`/`COLORffffff`/`COLORFFFFFF` | `COLORGRAY` 或去掉颜色 | 白色任何写法均不稳定，兼容性最差 |

### 输出行完整铁律（2026-03-30 实战总结）

```
{四条必须同时满足}

{1. 属性顺序：线型在前，颜色在后} ← 最常见错误根因
错误：UBV,COLORRED,DOTLINE
正确：UBV,LINETHICK1,COLORRED  或  UBV,DOTLINE,COLORRED

{2. 右边可以是表达式，也可以是单一变量，无限制}
正确：个股资金线:MA(C,1)/MA(REF(C,18),18)*100,LINETHICK2,COLOR00FFFF;
正确：UBV:=BOLL+2*STD(R,242); UB:UBV,DOTLINE,COLORRED;

{3. 虚线用DOTLINE，不是LINEDOT}
错误：MB:BOLL,DOTLINE,COLORGRAY,LINEDOT
正确：MB:BOLL,DOTLINE,COLORGRAY

{4. 颜色用内置安全名或六位十六进制（大写）}
安全内置名：COLORRED/COLORGREEN/COLORBLUE/COLORYELLOW/COLORCYAN/COLORMAGENTA/COLORGRAY
安全十六进制：COLOR00FFFF/COLORFFAA00（六位大写）
危险：COLORWHITE/COLORffffff/COLORFFFFFF（白色任何写法均不稳定）
```

**输出行标准格式**：
```
标签名:表达式或变量,线型,颜色;
```

---

## 八、2026-04-20 新增：从《ADX指标：动量指数优化版DMI》提炼的写法

> 素材：微信公众号《AI量化大局观》| 李婉铃 | 2026-04-19
> 原文核心：DMI/ADX 骨架 + 分层柱体 + 固定面板 + 若干额外拼接模块

### 核心判断

这篇文章最值得吸收的，不是“ADX改良版”这个命名，而是：

1. **DMI/ADX 的归一化方向强度骨架**
2. **趋势强弱做分层展示，而不是只画三条线**
3. **用 `DRAWTEXT_FIX` 把末端状态做成固定面板**

但必须明确：
- 它不是一套纯净的“ADX优化模型”
- 更像是 **DMI/ADX 主骨架 + CCI类偏离 + MACD片段 + 展示包装** 的拼装指标
- 不适合原样照抄

### 可吸收手法1：方向推力优先做波动归一化

```text
TRX:=EMA(MAX(MAX(H-L,ABS(H-REF(C,1))),ABS(L-REF(C,1))),14);
UPDM:=EMA(IF(H-REF(H,1)>0 AND H-REF(H,1)>REF(L,1)-L,H-REF(H,1),0),14);
DNDM:=EMA(IF(REF(L,1)-L>0 AND REF(L,1)-L>H-REF(H,1),REF(L,1)-L,0),14);
PDI_VAL:=UPDM*100/(TRX+0.001);
MDI_VAL:=DNDM*100/(TRX+0.001);
ADX_VAL:=EMA(ABS(PDI_VAL-MDI_VAL)/(PDI_VAL+MDI_VAL+0.001)*100,6);
```

**适用**：趋势强弱、副图推进力、多空状态评分。

**工程价值**：先算方向性推力，再除以真实波动，能降低不同价位、不同波动股票之间的不可比问题。

### 可吸收手法2：把 ADX 当“强度层”，不要当“方向层”

推荐职责拆分：

```text
DIR_DIFF := PDI_VAL - MDI_VAL;   {方向层：谁占优}
TREND_PWR:= ADX_VAL;             {强度层：趋势强不强}
TRIG_SIG := CROSS(PDI_VAL,MDI_VAL) AND ADX_VAL>REF(ADX_VAL,1); {触发层}
```

**规则**：
- `PDI/MDI` 决定方向
- `ADX` 决定趋势是否强化
- 信号判断要把“方向 / 强度 / 触发”拆开，不要糊成一条线

### 可吸收手法3：连续值分层，比单纯数值更适合展示

原文把 PDI 分成 20 / 40 / 60 等区间，本质是在做 **状态分层展示**。

可保留的工程化表达：

```text
STICKLINE(PDI_VAL>0,0,PDI_VAL,2,0),COLORGREEN;
STICKLINE(PDI_VAL>20,20,PDI_VAL,2,0),COLORMAGENTA;
STICKLINE(PDI_VAL>40,40,PDI_VAL,2,0),COLORRED;
STICKLINE(PDI_VAL>60,60,PDI_VAL,2,0),COLORYELLOW;
```

**用途**：
- 弱 / 中 / 强 / 极强 的肉眼识别
- 状态型副图、评分型副图、情绪强度副图

**注意**：
- 阈值不应神化；20/40/60 只是展示分层，不自动等于买卖阈值
- 更稳的版本应优先考虑历史分位数或归一化区间

### 可吸收手法4：`DRAWTEXT_FIX` 固定面板适合状态型副图

```text
DRAWTEXT_FIX(1,0.70,0.001,0,STRCAT('DI差值:',VAR2STR(DIR_DIFF,1))),COLORYELLOW;
DRAWTEXT_FIX(1,0.82,0.001,0,STRCAT('ADX强度:',VAR2STR(ADX_VAL,1))),COLORYELLOW;
DRAWTEXT_FIX(1,0.92,0.001,0,STRCAT('PDI:',VAR2STR(PDI_VAL,1))),COLORYELLOW;
```

**适用**：
- 情绪评分
- 趋势强弱
- 龙头评分
- 综合状态仪表盘

**价值**：
最后一根K线状态直接可读，减少用户来回用光标取值。

### 明确不吸收1：无语义变量名

原文大量使用 `LIJINZW1...LIJINZW33`。

项目级规则：
- 禁止照抄无语义编号变量
- 变量名必须体现业务含义：`TRX / PDI_VAL / MDI_VAL / ADX_VAL / DIR_DIFF`

### 明确不吸收2：伪多周期包装

原文中：

```text
A:=WEEKDAY;
B:=IF(WEEKDAY=A,HHV(H,6),0);
...
C:=DAY;
D:=IF(DAY=C,HHV(H,30),0);
```

这类写法右侧条件恒成立，本质只是 **固定窗口统计**，不是严格意义的周/月/跨周期逻辑。

项目级规则：
- 没有真正高周期数据，就不要包装成“多周期共振”
- 窗口统计就写窗口统计

### 明确不吸收3：主题不纯的拼盘化结构

标题讲 ADX，正文却混入：
- CCI类偏离模块
- MACD 片段
- 峰值定位片段
- 额外状态柱

项目级规则：
- 一个指标先保证主题纯
- 研究层可复杂，展示层必须交代“谁负责什么”
- 不要把多个无强耦合模块拼成“万能指标”

### 项目级沉淀

后续编写趋势强弱类通达信副图时，默认优先复用：

1. `方向推力 / 波动基准` 归一化骨架
2. `方向层 / 强度层 / 触发层` 三层拆分
3. `分层展示 + 固定面板` 的可读性交付方式

并默认规避：
- 无语义变量名
- 伪多周期叙事
- 魔法阈值堆砌
- 主题不纯的拼盘式拼接


## 七、2026-04-06 新增：从《MACD/ATR：一种基于双EMA差值的动量监测指标》提炼的写法

### 手法1：先把 MACD 变成“无量纲动量”，再谈阈值
```text
TRX:=MAX(H-L,MAX(ABS(H-REF(C,1)),ABS(L-REF(C,1))));
ATRX:=EMA(TRX,26);
MOMX:=(EMA(C,12)-EMA(C,26))/(ATRX+0.001);
SIGNAL:=EMA(MOMX,9);
HISTX:=2*(MOMX-SIGNAL);
```
- 核心思想：先用波动率归一化，再比较强弱；这样不同价位、不同波动股票之间更可比。
- 适用：MACD类、均线差值类、趋势强弱类副图。
- 注意：通达信里不要直接拿 `TR` 当自定义变量；统一改成 `TRX / ATRX / VOLN` 这类安全名。

### 手法2：副图优先用“四件套骨架”组织，而不是一根线说完全部信息
```text
主线:MOMX,LINETHICK1,COLORCYAN;
信号线:SIGNAL,DOTLINE,COLORGRAY;
柱体:HISTX,COLORSTICK;
确认线:MA(HISTX,5),LINETHICK2,COLORYELLOW;
```
- 四层分工：主线看方向、信号线看平滑中枢、柱体看加速度、确认线看节奏切换。
- 这类结构比“只给一条主线 + 若干图标”更利于调参和排错。

### 手法3：信号不要只看金叉死叉，要看“关系 + 斜率变化”
```text
弱势加深:=HISTX<0 AND HISTX<REF(HISTX,1);
转强修复:=MOMX>SIGNAL AND HISTX>REF(HISTX,1);
```
- 这篇真正可学的点，不是单纯 `CROSS`，而是把“位置关系”和“环比变化”一起用。
- 适用：底背离修复、二次起势、衰减预警。

### 手法4：两线之间的差，不一定再画一根线；可以直接表达成“带”
```text
DRAWBAND(MA(HISTX,5),RGB(0,255,0),HISTX,RGB(255,50,80));
```
- 如果版本支持，`DRAWBAND` 很适合表达“柱体与慢线之间的距离变化”。
- 若要兼容老版本，仍优先回退为 `STICKLINE` 细带，不把视觉效果绑死在单一函数上。

### 手法5：高亮段用 `IF(...,值,DRAWNULL)`，不要污染主输出
```text
强推段:IF(HISTX>MA(HISTX,5),HISTX,DRAWNULL),LINETHICK3,COLORYELLOW;
```
- 这类写法适合把“值得特别关注的区段”单独提亮，而不是改写主线定义。
- 优点：主逻辑与高亮逻辑分离，后续删减展示层时不会动到计算层。

### 手法6：吸收“展示骨架”，不要吸收“噪声变量”
- 文章原公式里夹了大量 `LIJINZ35/34/33...` 这类无业务含义变量；这部分**不要学**。
- 真正该吸收的是：
  1. `双EMA差值 / 波动率归一化`
  2. `主线 + 信号线 + 柱体 + 慢确认线`
  3. `关系判断 + 斜率判断` 双条件信号
  4. `高亮段 / 带状区域 / 参考轴` 的展示分层
- 反面教训：
  - 重复条件如 `A>REF(A,1) AND A>REF(A,1)` 说明代码未清洗；交付前必须去重。
  - 常数线 `2 / -2 / 1.5 / -1.5` 若无统计依据，必须标注为“经验阈值”，不要伪装成普适边界。
  - Python 原型和通达信最终版要做一致性清洗，防止出现“原型可读、成品混乱”的落差。

### 一个更适合正式交付的干净骨架
```text
TRX:=MAX(H-L,MAX(ABS(H-REF(C,1)),ABS(L-REF(C,1))));
ATRX:=EMA(TRX,26);
MOMX:=(EMA(C,12)-EMA(C,26))/(ATRX+0.001);
SIGNAL:EMA(MOMX,9),DOTLINE,COLORGRAY;
HISTX:=2*(MOMX-SIGNAL);
STICKLINE(HISTX>=0,0,HISTX,2,0),COLOR0000DD;
STICKLINE(HISTX<0,0,HISTX,2,0),COLORLIGREEN;
SLOWX:MA(HISTX,5),LINETHICK2,COLORYELLOW;
强推段:IF(HISTX>SLOWX,HISTX,DRAWNULL),LINETHICK3,COLORYELLOW;
零轴:0,DOTLINE,COLORGRAY;
转强修复:IF(MOMX>SIGNAL AND HISTX>REF(HISTX,1),HISTX,DRAWNULL),NODRAW;
```
- 这版保留原文的核心结构，但更适合后续稳定维护、参数化和再开发。

## 八、2026-04-07 新增：从《北京大学论炒股：教主看盘主图量化指标》提炼的写法

### 手法1：主图可以做“信息面板”，但要明确这是 UI 层，不是 alpha 层
```text
DRAWTEXT_FIX(1,0,0,0,DYBLOCK),COLORYELLOW;
DRAWTEXT_FIX(1,0.15,0,0,HYBLOCK),COLORYELLOW;
DRAWTEXT_FIX(1,0.10,0.0,0,'概念:'),COLORYELLOW;
DRAWTEXT_FIX(1,0.24,0,0,GNBLOCK),COLORYELLOW;
DRAWTEXT_FIX(1,0,0.04,0,'风格：'),COLORGREEN;
DRAWTEXT_FIX(1,0.08,0.04,0,FGBLOCK),COLORGREEN;
```
- 可学点：把行业/概念/风格/地域等信息固定在主图角落，提高看盘效率。
- 工程原则：**信息面板是展示增强，不是交易信号本体**；不要把 UI 层包装成“量化主图核心逻辑”。
- 适用：题材股观察、板块联动复盘、主图信息聚合。

### 手法2：动态文本面板用 `STRCAT + CON2STR + BARSLAST + FINANCE` 组合
```text
IS_ZT:=C>=ZTPRICE(REF(C,1),0.1) AND C=H;
ZT_CNT:=COUNT(IS_ZT,BARSSINCE(IS_ZT)+1);
TXT1:=STRCAT('共涨停:',CON2STR(ZT_CNT,0));
TXT2:=STRCAT('上市:',CON2STR(FINANCE(42),0));
TXT3:=STRCAT('距今:',CON2STR(CONST(BARSLAST(IS_ZT)),0));
PANEL:=STRCAT(STRCAT(TXT1,'次 '),STRCAT(TXT2,'天'));
DRAWTEXT_FIX(CURRBARSCOUNT=1,0,0.08,0,PANEL),COLORYELLOW;
```
- 可学点：把“行为统计”直接挂到主图，不必让用户自己心算。
- 适合展示：涨停次数、上市天数、最近异动距今、连阳/连阴天数、最近突破距今。
- 工程原则：**主图文本面板优先展示“状态”，不要直接承担买卖信号。**

### 手法3：把主观 K 线形态改写成“比例型条件”
```text
BODY:=MAX(ABS(O-C),0.01);
LOWER_SHADOW:=MIN(C,O)-L;
LOWER_SHADOW_RATIO:=LOWER_SHADOW/BODY;
```
- 可学点：不要只写“长下影”，而要写成 `下影线长度 / 实体长度` 这种可调、可测的比例定义。
- 适用：长下影针、上影抛压针、洗盘针、假跌破回收、冲高回落针。
- 工程原则：**主观形态必须先量化，才能进入技能资产。**

### 手法4：形态不够，必须叠加“位置过滤”
```text
LONG_LOWER_PIN:=LOWER_SHADOW_RATIO>=2.8 AND LOWER_SHADOW_RATIO<=4.2;
EXTREME_LOW:=L=LLV(L,25);
PIN_SIGNAL:=LONG_LOWER_PIN AND EXTREME_LOW;
```
- 可学点：不是所有长下影都算信号，只有发生在关键位置的长下影才值得看。
- 适用：底部反抽、低位承接、极值恐慌针。
- 工程原则：**形态 + 位置** 至少要同时满足，不能只凭单根 K 线形状。

### 手法5：主图里可以给“行为标签”，但要和买卖逻辑分开
- 该文把“涨停次数 / 距今最近涨停 / 上市天数”挂在主图上，思路是对的。
- 这类变量更适合作为：
  1. 标的画像
  2. 情绪属性标签
  3. 观察优先级排序
- 不应直接当作买卖信号；后续若要进入选股/预警，应先再加趋势、量能、位置确认层。

### 反面教训1：涨停/跌停阈值不要硬写 1.09 / 1.095
```text
{不推荐}
IS_ZT:=C/REF(C,1)>=1.095;

{推荐}
ZT_PRICE:=ZTPRICE(REF(C,1),0.1);
DT_PRICE:=DTPRICE(REF(C,1),0.1);
IS_ZT:=C>=ZT_PRICE AND C=H;
IS_DT:=C<=DT_PRICE AND C=L;
```
- 原因：主板 / ST / 创业板 / 科创板 / 北交所制度不同，硬编码比例不稳。
- 项目级规则：**凡涉及涨跌停判断，优先 `ZTPRICE / DTPRICE`。**

### 反面教训2：比例型因子必须做分母保护
```text
BODY:=MAX(ABS(O-C),0.01);
LOWER_SHADOW:=MIN(C,O)-L;
RATIO:=LOWER_SHADOW/BODY;
```
- 原因：十字星、小实体、极小波动日会导致比例爆炸。
- 项目级规则：**所有 `影线/实体`、`涨跌幅/振幅`、`净量/波动` 类比值都要做防除零保护。**

### 反面教训3：变量名要语义化，不要再引入 `LIJINZ1...17` 这类噪声命名
- 推荐写法：
```text
IS_LIMIT_UP
LIMIT_UP_COUNT
LIST_DAYS
DAYS_SINCE_LAST_LIMIT
BODY
LOWER_SHADOW
LOWER_SHADOW_RATIO
LONG_LOWER_PIN
```
- 原因：技能资产的核心不是“能跑”，而是“能维护、能复用、能继续演化”。

### 反面教训4：兼容性不明的特殊控制语句不要默认吸收
```text
{不建议作为技能默认模板吸收}
IFC(SIG=0,TESTSKIP(0),TESTSKIP(1));
```
- 原因：这类写法在不同版本/不同环境里兼容性不稳，也不利于新人理解。
- 项目级规则：默认优先 `DRAWICON / DRAWTEXT / IF(...,值,DRAWNULL)` 这些稳定表达。

### 一个更适合技能资产化的主图骨架
```text
MA3X:MA(C,3),LINETHICK1,COLORYELLOW;
DRAWTEXT_FIX(1,0,0,0,DYBLOCK),COLORYELLOW;
DRAWTEXT_FIX(1,0.12,0,0,HYBLOCK),COLORYELLOW;
DRAWTEXT_FIX(1,0.24,0,0,GNBLOCK),COLORYELLOW;
LIST_DAYS:=FINANCE(42);
IS_ZT:=C>=ZTPRICE(REF(C,1),0.1) AND C=H;
ZT_CNT:=COUNT(IS_ZT,BARSSINCE(IS_ZT)+1);
TXT:=STRCAT('上市:',CON2STR(LIST_DAYS,0));
TXT:=STRCAT(TXT,STRCAT(' 涨停:',CON2STR(ZT_CNT,0)));
DRAWTEXT_FIX(CURRBARSCOUNT=1,0,0.05,0,TXT),COLORGREEN;
BODY:=MAX(ABS(O-C),0.01);
LOWER_SHADOW:=MIN(C,O)-L;
LOWER_SHADOW_RATIO:=LOWER_SHADOW/BODY;
LOW_PIN:=LOWER_SHADOW_RATIO>=2.8 AND LOWER_SHADOW_RATIO<=4.2 AND L=LLV(L,25);
DRAWICON(LOW_PIN,L*0.98,9);
DRAWTEXT(LOW_PIN,H*1.06,'低位长下影');
STICKLINE(IS_ZT,O,C,2.7,0),COLORYELLOW;
```
- 这版保留原文真正可学的 3 个点：
  1. 主图信息面板
  2. 行为统计展示
  3. 形态比例 + 位置过滤
- 同时移除了：硬编码阈值混乱、噪声命名、特殊控制语句、无保护比例除法。

## 2026-04-10 新增：从《分时牛熊双线系统：玄机线+牛线交叉指标》提炼出的写法取舍

### 值得吸收1：斜率增强中轴——先把趋势速度折进价格，再做长周期平滑
原文核心：
```text
EMA(SLOPE(CLOSE,21)*20 + CLOSE,55)
```

这类写法真正有价值的地方，不是 `*20` 这个魔法数，而是：
- 先取价格斜率（速度）
- 再把“速度项”叠加回价格本体
- 最后用长周期 EMA 得到更有方向感的中轴

可吸收成工程模板：
```text
TRX:=MAX(H-L,MAX(ABS(H-REF(C,1)),ABS(L-REF(C,1))));
ATRX:=EMA(TRX,14);
SLOPE_N:=SLOPE(C,21)/MAX(ATRX,0.01);
TREND_AX:=EMA(C+SLOPE_N*ATRX*3,55);
```

工程结论：
- 这是“价格中轴 + 趋势速度补偿”的思路，适合主图趋势轴、强弱切换线、持有状态线。
- **正式工程化时优先做归一化**，不要直接照抄 `SLOPE*20`；否则跨价位、跨波动环境不稳。

### 值得吸收2：多周期成交额均价簇——比单条 EMA 更像真实成交平衡区
原文核心：
```text
EMA((EMA(C*V,3)/EMA(V,3)+EMA(C*V,6)/EMA(V,6)+EMA(C*V,12)/EMA(V,12)+EMA(C*V,24)/EMA(V,24))/4,13)
```

这段的价值很高。它本质上不是普通均线，而是：
- 用 `EMA(C*V)/EMA(V)` 近似“带量成交均价”
- 再把 3/6/12/24 四个速度层平均
- 最后再做 13 周期平滑

可吸收成模板：
```text
VW3:=EMA(C*V,3)/MAX(EMA(V,3),1);
VW6:=EMA(C*V,6)/MAX(EMA(V,6),1);
VW12:=EMA(C*V,12)/MAX(EMA(V,12),1);
VW24:=EMA(C*V,24)/MAX(EMA(V,24),1);
EQ_RAW:=(VW3+VW6+VW12+VW24)/4;
EQ_LINE:=EMA(EQ_RAW,13);
```

工程结论：
- 适合做“成本平衡线 / 主力均价线 / 多周期共识价”这类中轴。
- 比单一 `EMA(C,N)` 更能体现“量价耦合”的均衡位置。

### 值得吸收3：多尺度均衡线可以优先用 `(C+O)/2` 或 `AA` 这类中间价，而不只盯收盘价
原文用了：
```text
(CLOSE+OPEN)/2
(2*C+H+L)/4
```

这背后的工程意义是：
- 主图趋势轴不一定非要只用 `C`
- 用 `中间价 / 加权中间价` 往往比单纯收盘价更稳

推荐模板：
```text
MIDP:=(C+O)/2;
AA:=(2*C+H+L)/4;
EQ1:=EMA(MIDP,9);
EQ2:=EMA(AA,21);
```

工程结论：
- 适用于主图中轴、状态线、通道中心线。
- 优先级：先定义价格代表值，再做平滑，不要一上来就把 `CLOSE` 当唯一输入。

### 值得吸收4：高亮段用 `IF(...,主线,DRAWNULL)` 单独加粗，不要改写主线本体
原文这两段：
```text
IF(LIJINZ17>=LIJINZ19,LIJINZ14,DRAWNULL),LINETHICK3,COLORRED;
IF(C<=LIJINZ16,LIJINZ14,DRAWNULL),LINETHICK3,COLORGREEN;
```

这类写法值得保留。它的优点是：
- 主线仍然是主线
- 高亮条件只是额外覆盖显示层
- 后续删掉高亮，不会破坏主逻辑

推荐模板：
```text
MAIN_AX:TREND_AX,LINETHICK2,COLORYELLOW;
STRONG_SEG:IF(COND_STRONG,TREND_AX,DRAWNULL),LINETHICK3,COLORRED;
VALUE_SEG:IF(COND_VALUE,TREND_AX,DRAWNULL),LINETHICK3,COLORGREEN;
```

工程结论：
- 这是主图分段着色的稳定方案。
- 优先用于“趋势增强段 / 回踩承接段 / 风险段”这类状态表达。

### 反面教训1：不要照抄 `LIJINZ1..19` 这种噪声命名
这篇最不该吸收的，就是整串无语义编号变量。

以后默认改写成：
```text
TREND_AX
EQ_LINE
MIDP
SLOPE_N
STRONG_SEG
VALUE_SEG
```

项目级规则：
- **有业务语义就用业务语义**
- 不把作者前缀 + 编号 这种命名带进技能资产

### 反面教训2：手写 20 到 1 的线性加权和，极易漏项/写错
原文高低价加权写法里存在明显工程风险：
- 公式极长
- 难检查
- 非常容易漏掉某个 `REF`
- 后续维护成本极高

这类需求优先改写为：
```text
HIGH_W:=WMA(H,20);
LOW_W:=WMA(L,20);
```

如果环境不支持 `WMA`，也应通过脚本/模板生成，不要人工手敲长串权重。

### 反面教训3：不透明的非线性变换，若解释不清，不要默认纳入技能
原文：
```text
LIJINZ15:=LIJINZ14-((C-LIJINZ14)*C-LIJINZ14)/LIJINZ14;
```

问题：
- 业务含义不清
- 量纲解释弱
- 用户难以验证
- 后续很难调参数

项目级规则：
- 没有清晰金融语义的非线性变换，不默认吸收进技能模板。
- 除非能明确解释它在表达：偏离率、风险补偿、加速度、波动放大中的哪一种。

### 反面教训4：主图 `DRAWBAND(某线,颜色,0,颜色)` 要慎用
如果是主图叠加，把一条价格线和 `0` 轴直接做带状填充，容易带来：
- 视觉污染
- 不同价位股票下显示失真
- 主图被大色块占满

项目级规则：
- 主图填充优先做“线与线之间的窄带”
- 不要默认拿价格线去和零轴做大面积填充

### 一个更适合技能资产化的干净骨架
```text
MIDP:=(C+O)/2;
AA:=(2*C+H+L)/4;
TRX:=MAX(H-L,MAX(ABS(H-REF(C,1)),ABS(L-REF(C,1))));
ATRX:=EMA(TRX,14);
SLOPE_N:=SLOPE(C,21)/MAX(ATRX,0.01);
TREND_AX:EMA(C+SLOPE_N*ATRX*3,55),LINETHICK2,COLORYELLOW;
VW3:=EMA(C*V,3)/MAX(EMA(V,3),1);
VW6:=EMA(C*V,6)/MAX(EMA(V,6),1);
VW12:=EMA(C*V,12)/MAX(EMA(V,12),1);
VW24:=EMA(C*V,24)/MAX(EMA(V,24),1);
EQ_RAW:=(VW3+VW6+VW12+VW24)/4;
EQ_LINE:=EMA(EQ_RAW,13);
STRONG_SEG:IF(EQ_LINE>=REF(EQ_LINE,1) AND C>TREND_AX,TREND_AX,DRAWNULL),LINETHICK3,COLORRED;
VALUE_SEG:IF(C<=EMA(C*1.14,15),TREND_AX,DRAWNULL),LINETHICK3,COLORGREEN;
```

保留了真正可学的 4 个点：
1. 斜率增强中轴
2. 多周期成交额均价簇
3. 中间价作为输入
4. 主线 + 高亮段分层

同时去掉了：
- 噪声命名
- 人工长串权重
- 不透明非线性变换
- 主图大面积无意义填充

## 2026-04-08 新增：从《通达信120日天量突破追踪指标主图学习》提炼出的写法取舍

### 值得吸收1：用“历史事件锚点”追踪关键价位
该文最值得学的不是“120日天量”这个题材，而是这个写法：

```text
VOL_PEAK_BAR:=BARSLAST(V=HHV(V,120));
VOL_PEAK_HIGH:=REF(H,VOL_PEAK_BAR);
```

这属于典型的**事件锚点 + 参考价追踪**：
- 先定义有市场意义的事件（120日内最大成交量）
- 再取该事件对应的关键价位（当天高点）
- 后续把它当成压力/突破观察线

适用场景：
- 天量日高点追踪
- 涨停日中轴追踪
- 高量阴高点/低点追踪
- 长上影/长下影极值日追踪

工程含义：
- 参考价位优先锚定“真实发生过的市场行为”，不要只靠任意均线/固定窗口想象支撑阻力。

### 值得吸收2：主图可同时承载“事件线 + 均线体系”
该文把 `VOL_PEAK_HIGH` 和 MA5/10/20/60/120/250 放在同一张主图上，方向是对的：
- 均线负责趋势背景
- 事件追踪线负责行为锚点

更推荐的写法：
```text
VOL_PEAK_BAR:=BARSLAST(V=HHV(V,120));
VOL_PEAK_HIGH:REF(H,VOL_PEAK_BAR),DOTLINE,COLORGRAY;
MA5X:MA(C,5),COLORYELLOW;
MA10X:MA(C,10),COLORCYAN;
MA20X:MA(C,20),COLORMAGENTA;
```

### 值得吸收3：事件“首次变化”可用来打标记
原文用：
```text
NEW_VOL_PEAK:=NOT(REF(VOL_PEAK_HIGH,1)=VOL_PEAK_HIGH) AND IS_LIMIT_UP;
```

思路本身是好的：
- 不是每根都提示
- 只有当锚点发生切换时才标记

更稳的模板：
```text
NEW_EVENT:=VOL_PEAK_HIGH<>REF(VOL_PEAK_HIGH,1);
MARK_SIG:=NEW_EVENT AND IS_LIMIT_UP;
DRAWICON(MARK_SIG,L*1.002,9);
```

### 反面教训1：涨停判断不要硬写 `REF(C,1)*1.1-C<0.01`
原文：
```text
LIJINZW1:=REF(C,1)*1.1-C<0.01&&H=C;
```

问题：
- 主板/创业板/ST/北交所制度不同
- 0.01 的价格容忍在低价/高价股都不稳
- 逻辑可读性也差

推荐：
```text
ZT_PRICE:=ZTPRICE(REF(C,1),0.1);
IS_LIMIT_UP:=C>=ZT_PRICE AND H=C;
```

### 反面教训2：不要把无意义干扰变量一起带进技能资产
原文中大量出现：
```text
LJ33:=1;
LJ32:=LJ33*0.998-65.047;
...
LJ24:=LJ25*1.051-49.673;
```

这些变量：
- 不参与核心逻辑
- 无业务语义
- 只会污染阅读体验

项目级规则：
- **凡无业务含义、无输出用途、无复用价值的噪声变量，一律删除。**

### 反面教训3：主图默认不要用 `COLORWHITE`
原文：
```text
LIJINZW4:MA(CLOSE,5),COLORWHITE;
```

原因：
- 白线在不同背景色下可读性差
- 某些环境兼容也不稳定

更推荐：
```text
MA5X:MA(C,5),COLORYELLOW;
```

### 反面教训4：主图“行为提示”要克制，不要同时堆图标 + 文字 + 噪声常数
原文同时有：
- 事件线
- 多条均线
- 图标
- 文字
- 大量无意义中间变量

结果是：信息密度高，但有效信息密度并不高。

项目级建议：
- 主图最多保留：趋势线 + 1条事件线 + 1组图标/文字
- 图层职责清晰：趋势背景 / 事件锚点 / 行为标记 三层够用

### 更适合技能吸收的“120日天量突破追踪”骨架
```text
ZT_PRICE:=ZTPRICE(REF(C,1),0.1);
IS_LIMIT_UP:=C>=ZT_PRICE AND H=C;
VOL_PEAK_BAR:=BARSLAST(V=HHV(V,120));
VOL_PEAK_HIGH:REF(H,VOL_PEAK_BAR),DOTLINE,COLORGRAY;
NEW_PEAK:=VOL_PEAK_HIGH<>REF(VOL_PEAK_HIGH,1);
MARK_SIG:=NEW_PEAK AND IS_LIMIT_UP;
MA5X:MA(C,5),COLORYELLOW;
MA10X:MA(C,10),COLORCYAN;
MA20X:MA(C,20),COLORMAGENTA;
MA60X:MA(C,60),COLORGREEN;
DRAWICON(MARK_SIG,L*1.002,9);
```

这版保留了真正有价值的 3 个点：
1. 历史最大成交量事件锚点
2. 事件高点追踪线
3. 事件首次切换打标

同时去掉了：
- 噪声常数链
- 硬编码涨停判断
- 白线默认
- 冗余文字堆叠

## 2026-04-13 新增：从《涨停因子+EMA双轨突破：量化时代如何用算法指标突破重围》提炼的写法取舍

### 值得吸收1：事件标签层可以挂在主图，但它是“画像层”，不是买卖层
原文真正值得学的，不是“统计了涨停次数”本身，而是把**标的画像**直接做成主图固定面板：
- 涨停次数
- 上市天数
- 距今最近一次涨停的天数
- 板块/概念/风格标签

更稳的吸收方式：
```text
IS_ZT:=C>=ZTPRICE(REF(C,1),0.1) AND C=H;
ZT_EXIST:=COUNT(IS_ZT,BARSCOUNT(C))>0;
ZT_CNT:=IF(ZT_EXIST,COUNT(IS_ZT,BARSSINCE(IS_ZT)+1),0);
LIST_DAYS:=FINANCE(42);
DAYS_SINCE_ZT:=CONST(BARSLAST(IS_ZT));
TXT1:=STRCAT('涨停:',CON2STR(ZT_CNT,0));
TXT2:=STRCAT(' 上市:',CON2STR(LIST_DAYS,0));
TXT3:=STRCAT(' 距今:',CON2STR(DAYS_SINCE_ZT,0));
PANEL:=STRCAT(STRCAT(TXT1,TXT2),TXT3);
DRAWTEXT_FIX(CURRBARSCOUNT=1,0.02,0.10,0,PANEL),COLORYELLOW;
```

工程结论：
- 主图可以同时承载“价格结构 + 标的画像”。
- 但**画像层只负责提高看盘效率**，不要直接拿“涨停次数多”当买卖信号。

### 值得吸收2：快慢双 EMA 是骨架，事件高亮只是覆盖层
原文里真正稳定的结构是：
- `EMA(C,3)`：快线
- `EMA(C,5)`：慢线
- `EMA(EMA(C,5),5)`：更慢的确认线
- `DRAWBAND(快线,颜色,慢线,颜色)`：表达双轨区间
- `IF(...,主线,DRAWNULL)` 或 `STICKLINE(...)`：只在满足条件时高亮局部区段

可以吸收成更干净的模板：
```text
EMA3X:=EMA(C,3);
EMA5X:=EMA(C,5);
EMA55X:=EMA(EMA5X,5);
DRAWBAND(EMA3X,RGB(55,255,100),EMA5X,RGB(100,0,220));
FAST_AX:EMA3X,LINETHICK2,COLORRED;
SLOW_AX:EMA5X,LINETHICK2,COLORGREEN;
CONF_AX:EMA55X,LINETHICK1,COLORGRAY;
STRONG_BAR:=CROSS(EMA3X,EMA5X) AND C>EMA55X;
STICKLINE(STRONG_BAR,C,O,2.2,0),COLOR00FFFF;
```

工程结论：
- **主线定义** 与 **局部提亮** 必须分层。
- 以后生成主图时，优先保留“主骨架稳定，状态覆盖独立”的写法。

### 值得吸收3：`SQRT(HHV*LLV)` 属于“几何中轴过滤”，适合做区间位置筛选
原文这句虽然写得土，但思想有价值：
```text
SQRT(HHV(H,55)*LLV(L,55))
```
它本质是在做一个**几何均衡价**：
- 比单纯 `(HHV+LLV)/2` 更偏向比例尺度
- 可作为“价格是否脱离极端低位、是否回到均衡区上方”的过滤层

可吸收成：
```text
GEO_MID:=SQRT(HHV(H,55)*LLV(L,55));
MID_OK:=C>GEO_MID;
MID_UP:=GEO_MID>=REF(GEO_MID,1);
```

工程结论：
- 这类线更适合作为**过滤器/状态线**，不适合单独神化成买点。
- 以后遇到“极值区间回归”类主图，可以把它作为辅助中轴，而不是主信号本身。

### 值得吸收4：触发条件与位置过滤要拆开，不要写成一坨
原文这部分最值得留下的结构，不是参数，而是拆法：
```text
CROSS(EMA(C,3),EMA(C,5))
AND C<HHV(H,21)*0.8
AND C>SQRT(HHV(H,55)*LLV(L,55))
```

也就是：
1. 先有**触发器**（快线金叉慢线）
2. 再有**位置过滤**（不能太接近 21 日高位）
3. 再有**状态过滤**（收盘在几何中轴之上）

推荐模板：
```text
TRIG_UP:=CROSS(EMA3X,EMA5X);
POS_OK:=C<HHV(H,21)*0.8;
STATE_OK:=C>GEO_MID;
ENTRY_OK:=TRIG_UP AND POS_OK AND STATE_OK;
```

工程结论：
- 以后技能里凡是“金叉 + 附加限制”，都优先拆成 `触发 / 位置 / 状态` 三层。
- 这样方便后续接选股、预警、评分，不会越写越乱。

### 值得吸收5：主图事件着色可用 `STICKLINE` 分层叠色，而不是重写 K 线
原文对触发段做了多层 `STICKLINE` 叠色：
```text
STICKLINE(SIG,C,O,4,0),COLOR009999;
STICKLINE(SIG,C,O,3,0),COLOR00BBBB;
STICKLINE(SIG,C,O,1.5,0),COLOR00DDDD;
STICKLINE(SIG,C,O,0.3,0),COLOR00FFFF;
```

这招是可以保留的。因为它的作用不是改逻辑，而是：
- 把关键段从普通 K 线里提亮
- 让主图一眼能看到“这根很特殊”

工程结论：
- `STICKLINE` 叠色适合做“事件K线强化层”。
- 但默认只在**少量高价值事件**上使用，避免整图花掉。

### 反面教训1：涨停/跌停不要硬写 `1.095 / 0.909`
原文 Python 与公式都直接用比例阈值：
```text
C/REF(C,1)>=1.095
C/REF(C,1)<=0.909
```

这在 A 股不同板块制度下不稳。

统一改成：
```text
ZT_PRICE:=ZTPRICE(REF(C,1),0.1);
DT_PRICE:=DTPRICE(REF(C,1),0.1);
IS_ZT:=C>=ZT_PRICE AND C=H;
IS_DT:=C<=DT_PRICE AND C=L;
```

项目级规则：
- **凡涉及涨停/跌停判断，默认优先 `ZTPRICE / DTPRICE`。**

### 反面教训2：不要把“无效中间变量”冒充复杂度
原文里这几项：
- `cta2`
- `cta3`
- `hx`
- `xn`
- `el`
- `zz`

大多定义了却没有构成最终稳定输出，属于典型“看起来复杂，其实没闭环”。

项目级规则：
- **中间变量如果不进入最终信号、评分、展示，就不要留在正式交付版。**
- 技能资产收录时，优先保留“能闭环到输出”的变量链。

### 反面教训3：噪声命名 `LIJINZW1..24` 一律不吸收
这篇和之前多篇文章一样，最大问题之一就是命名不可维护。

默认改写原则：
```text
IS_ZT
ZT_CNT
EMA3X
EMA5X
GEO_MID
TRIG_UP
ENTRY_OK
EVENT_BAR
```

项目级规则：
- **变量名必须表达业务角色，不允许再把作者前缀+编号带进技能模板。**

### 反面教训4：`COLORWHITE` 继续保持禁用默认
原文：
```text
LIJINZW24:EMA(LIJINZW23,5),COLORWHITE,LINETHICK2;
IF(...,SQRT(...),DRAWNULL),LINETHICK2,COLORWHITE;
```

延续当前已验证经验：
- 白线可读性差
- 部分环境兼容性差

项目级规则：
- **主图/副图默认继续禁用 `COLORWHITE`，优先 `COLORGRAY / COLORYELLOW / COLORCYAN / COLORMAGENTA / COLORGREEN / COLORRED`。**

### 反面教训5：Python 原型可读性也要验收，不能只看公式能不能跑
原文 Python 存在明显工程问题：
- `elseNone` / `isnotNone` 这种粘连写法，本身就不可运行
- `days_since_last_up` 先被当索引、后被当标量，语义混乱
- 有些条件链定义了但没进入稳定信号输出

项目级规则：
- **以后从 Python/Pine 吸收思路时，不只看“意图”，还要检查原型是否真的自洽。**
- 原型不自洽时，只吸收结构思想，不照抄实现。

### 更适合技能资产化的“涨停因子 + EMA 双轨突破”干净骨架
```text
ZT_PRICE:=ZTPRICE(REF(C,1),0.1);
IS_ZT:=C>=ZT_PRICE AND C=H;
ZT_EXIST:=COUNT(IS_ZT,BARSCOUNT(C))>0;
ZT_CNT:=IF(ZT_EXIST,COUNT(IS_ZT,BARSSINCE(IS_ZT)+1),0);
EMA3X:=EMA(C,3);
EMA5X:=EMA(C,5);
EMA55X:=EMA(EMA5X,5);
GEO_MID:=SQRT(HHV(H,55)*LLV(L,55));
TRIG_UP:=CROSS(EMA3X,EMA5X);
POS_OK:=C<HHV(H,21)*0.8;
STATE_OK:=C>GEO_MID;
ENTRY_OK:=TRIG_UP AND POS_OK AND STATE_OK;
DRAWBAND(EMA3X,RGB(55,255,100),EMA5X,RGB(100,0,220));
FAST_AX:EMA3X,LINETHICK2,COLORRED;
SLOW_AX:EMA5X,LINETHICK2,COLORGREEN;
CONF_AX:EMA55X,LINETHICK1,COLORGRAY;
MID_AX:IF(C>GEO_MID AND GEO_MID>=REF(GEO_MID,1),GEO_MID,DRAWNULL),LINETHICK2,COLORMAGENTA;
STICKLINE(ENTRY_OK,C,O,2.2,0),COLOR00FFFF;
DRAWTEXT_FIX(CURRBARSCOUNT=1,0.02,0.10,0,STRCAT('涨停:',CON2STR(ZT_CNT,0))),COLORYELLOW;
```

这版保留了真正值得复用的 5 个点：
1. 事件画像层（涨停统计）
2. 双 EMA 主骨架
3. 慢确认线
4. 几何中轴过滤
5. 触发 / 位置 / 状态 分层

同时去掉了：
- 硬编码涨跌停比例
- 噪声变量链
- 未闭环条件
- 白线默认
- 公式与 Python 原型不一致的混乱部分

## 2026-04-13 新增：从《行业联合动量因子》提炼的写法取舍

### 值得吸收1：行业动量锚定个股的分解思想
原文最核心的价值不是"5个因子"本身，而是这个思想：
> 个股的涨跌幅需要分解为"行业带来的波动"和"个股自身带来的波动"。
> 强动量信号 = 行业在涨 AND 该股在行业内涨幅靠前

可吸收为通达信模板：
```text
INDMOM:=EMA(C/REF(C,20)-1,5)*100;  {行业代理动量}
STKMOM:=EMA(C/REF(C,20)-1,5)*100;   {个股自身动量}
EXCESS:=STKMOM-INDMOM;                 {超额收益（个股-行业）}
```

工程结论：
- 超额收益（EXCESS）是相对强弱信号，不是绝对动量。
- 以后做"个股 vs 板块/指数"类副图，优先输出 EXCESS 变量。

### 值得吸收2：联合动量的三重确认条件
原文给出：高置信买入信号 = 行业向上 AND 个股向上 AND 超额为正。

可吸收为：
```text
JOIN_BUY:=STKMOM>0 AND INDMOM>0 AND EXCESS>0;
WATCH_BUY:=STKMOM>0 AND INDMOM>0 AND EXCESS<=0;
```

工程结论：
- 三重确认比单一条件噪音低得多。
- 后续"共振类"指标，优先考虑多条件 AND 叠加。

### 值得吸收3：动量+反转可叠加为净信号
原文的 CMC = ICM - ICR，本质是把"行业的涨"和"行业的跌"作为两个不同方向的锚。

在通达信里等效为：
```text
POS_MOM:=MAX(STKMOM,0);        {提取正向动量}
NEG_MOM:=ABS(MIN(STKMOM,0));   {提取负向动量（取绝对值）}
NET_MOM:=POS_MOM-NEG_MOM;      {净动量}
```

工程结论：
- 不只输出总动量，还分别输出正向和负向成分。
- 方便后续对"涨势中的正能量"和"跌势中的负能量"分别做归一化。

### 值得吸收4：权重方向相反但共用同一排序数组
原文的 w_5 升序（0.5→1.0）和 w_15 降序（1.0→2^(-14/14)），方向相反但数组可以共用。

工程意义：
- 当你需要"正向用小权重、逆向用大权重"时，不要写两套数组，而是设计一个可对称复用的权重向量。

### 反面教训1：跨截面排序无法在单标的时序环境复现
原文核心方法论依赖"对全市场所有股票同一日收益率排序"。

通达信不支撑跨截面数据，这个方法论无法直接复现。

项目级规则：
- 遇到"需要全市场截面排序"的方法论，默认只吸收其"行业锚定个股"的思想，而不是具体计算公式。
- 把"思想"转化为"单标的可用近似"，而不是硬抄公式。

### 反面教训2：成交量加权版本（VICM/VICR）效果差，不应优先引入
作者明确说："乘上 volume 之后的三个因子都不太行。"

项目级规则：
- 在没有充分验证之前，量价乘积类因子不应作为主信号默认引入。
- 文中 IC 最高的 ICM 是不乘成交量的版本；乘完量之后反而变差。

### 反面教训3：ST股票混入可能严重影响结果
作者反思"对全市场所有标的进行测试，没有去掉 ST"是效果一般的原因之一。

项目级规则：
- 对 ST 股、停牌股、次新股，需要在公式外围加过滤，不应在公式内部引入它们的异常值。

### 更适合技能资产化的"行业联合动量"简化骨架
```text
{== 基础参数 ==}
N1:=20;         {动量周期}
N2:=5;          {平滑周期}

{== 行业代理动量（需手动替换代表ETF）==}
INDMOM:=EMA(C/REF(C,N1)-1,N2)*100;  {行业动量代理}

{== 个股自身动量 ==}
STKMOM:=EMA(C/REF(C,N1)-1,N2)*100;

{== 超额收益（个股相对行业）==}
EXCESS:=STKMOM-INDMOM;

{== 联合动量信号 ==}
POS_MOM:=MAX(STKMOM,0);
NEG_MOM:=ABS(MIN(STKMOM,0));
NET_MOM:=POS_MOM-NEG_MOM;
COMB_MOM:=EMA((STKMOM+INDMOM)/2+EXCESS*0.5,N2);

{== 买入条件 ==}
JOIN_BUY:=STKMOM>0 AND INDMOM>0 AND EXCESS>0;
WATCH_BUY:=STKMOM>0 AND INDMOM>0 AND EXCESS<=0;

{== 输出 ==}
INDMOM_L:INDMOM,LINETHICK1,COLORCYAN;
STKMOM_L:STKMOM,LINETHICK1,COLORYELLOW;
EXCESS_L:EXCESS,LINETHICK1,COLORMAGENTA;
COMB_L:COMB_MOM,LINETHICK2,COLORRED;
JOIN_BUY_L:IF(JOIN_BUY,COMB_MOM,DRAWNULL),LINETHICK2,COLORRED;
WATCH_BUY_L:IF(WATCH_BUY,COMB_MOM,DRAWNULL),LINETHICK2,COLORYELLOW;
```

注意事项：
- `INDMOM` 的计算需要替换成对应行业 ETF 或指数代码（原文用中信一级行业指数，TDX 里只能近似替代）。
- 超额收益（EXCESS）是整个框架最有价值的输出，优先观察。



---

## 《2026-04-20 从〈均线粘合突破指标：多头排列确认趋势方向〉提炼的写法》

> 素材：微信公众号《量化技术指标》| 2026-04-20
> 原文核心：多均线压缩（粘合）→ 同向上行（共振）→ 严格多头排列（三阶段趋势状态机）

### 核心判断

这篇文章最值得吸收的，不是“多头排列确认趋势方向”这句老话，而是：

1. **用多均线最大/最小比值表达均线压缩度**
2. **把趋势拆成“粘合 → 共振 → 多头排列”三阶段**
3. **用 `BARSLASTCOUNT` 表达状态持续性**

但必须明确：
- 它创新性一般，底层仍是经典均线趋势确认
- 它更适合做 **趋势背景板 / 状态机副图**
- 不适合单独神化成买卖点扳机

### 可吸收手法1：用 `MAX_MA / MIN_MA` 衡量均线离散度

```text
MA5X:=MA(C,5);
MA10X:=MA(C,10);
MA20X:=MA(C,20);
MA60X:=MA(C,60);
MAX_MA:=MAX(MAX(MA5X,MA10X),MAX(MA20X,MA60X));
MIN_MA:=MIN(MIN(MA5X,MA10X),MIN(MA20X,MA60X));
MA_GLU:=MAX_MA/(MIN_MA+0.001);
```

**价值**：
- 用相对比值，而不是绝对差值，表达均线收敛程度
- 更适合跨标的、跨价位粗比较

### 可吸收手法2：趋势系统优先拆成三状态，而不是一个信号

```text
GLU_OK:=MA_GLU<=THRESH;
RES_OK:=MA5X>REF(MA5X,1) AND MA10X>REF(MA10X,1) AND MA20X>REF(MA20X,1) AND MA60X>REF(MA60X,1);
ARR_OK:=MA5X>MA10X AND MA10X>MA20X AND MA20X>MA60X;
```

**解释**：
- `GLU_OK`：压缩阶段
- `RES_OK`：方向同步阶段
- `ARR_OK`：排序完成阶段

**项目级规则**：
- “压缩前夜”和“趋势成熟”不要混成一个触发点
- 优先输出状态层，而不是单点买卖信号

### 可吸收手法3：`BARSLASTCOUNT` 适合做状态持续期

```text
RES_DAYS:=BARSLASTCOUNT(RES_OK);
ARR_DAYS:=BARSLASTCOUNT(ARR_OK);
```

**用途**：
- 共振已持续多少天
- 多头排列已维持多少天
- 趋势成熟度判断

**注意**：
- `BARSLASTCOUNT` 属于版本风险函数，老版本需准备兼容写法

### 可吸收手法4：粘合阈值必须参数化，不得神化固定值 `1.1`

原文：

```text
粘合<=1.1
```

**项目级规则**：
- `1.1` 只能算经验默认值
- 后续生成公式时优先参数化
- 或改成历史分位阈值，不把固定数当普适边界

### 可吸收手法5：均线粘合类指标默认归入“趋势背景板/过滤层”

**项目级规则**：
- 若没有量能、结构、筹码、情绪的额外确认
- 均线粘合 / 共振 / 多头排列类指标只作为背景板
- 不应直接升级成独立买卖扳机

### 明确不吸收1：白色水平线默认禁用

原文：

```text
水平线:1.1,COLORWHITE;
```

**项目级规则**：
- `COLORWHITE` 默认禁用/慎用
- 优先改成 `COLORGRAY`

### 明确不吸收2：直接使用 5/10/20/60/120/250 严格排序做买点

**项目级规则**：
- MA120 / MA250 会显著拉迟信号
- 这类严格排序更适合“趋势成熟确认”，不适合“趋势早启动捕捉”

### 项目级沉淀

后续编写均线粘合类通达信副图时，默认优先复用：

1. `MAX_MA / MIN_MA` 表达粘合度
2. `粘合 → 共振 → 排列` 三状态模板
3. `BARSLASTCOUNT` 表达状态持续期（标注版本风险）
4. 阈值参数化
5. 定位为趋势背景板 / 过滤层

并默认规避：
- 把固定阈值神化成普适边界
- 把严格多头排列当成提前买点
- 只看均线系统，不做额外确认


## 《2026-04-20 从〈通达信指标：职业选手的每月最大可取资金计算器〉提炼的写法》

> 素材：微信公众号《李津大局观》| 李婉铃 | 2026-04-20
> 原文核心：账户权益 + 年化收益假设 + 提取折扣率 → 月度可取资金预算面板

### 核心判断

这篇文章最值得吸收的，不是“技术指标”包装，而是：

1. **通达信公式也可以服务于账户管理，而不只服务于行情判断**
2. **账户管理型公式优先用固定面板展示结果**
3. **年化 → 月度的换算可作为近似预算工具复用**

但必须明确：
- 它不是交易信号指标
- 它更适合归入 **工具面板 / 风险预算 / 账户管理** 子类
- 原文把“收益提取折扣率”说成“最大回撤容忍”有概念混淆，不能照抄口径

### 可吸收手法1：通达信公式可包含“账户管理型工具指标”

**项目级规则**：
- 不把公式能力只限制在主图 / 副图 / 选股 / 预警
- 允许显式扩展一类：**工具面板 / 账户管理 / 风险预算公式**

**适用**：
- 月度可取资金预算
- 单笔最大亏损金额
- 仓位上限面板
- 月度风险预算面板

### 可吸收手法2：工具型公式优先 `DRAWTEXT_FIX` 面板化输出

```text
DRAWTEXT_FIX(1,0.02,0.05,0,STRCAT('月度可取资金: ',STRCAT(VAR2STR(VAL,2),' 元'))),COLOR0080FF;
```

**规则**：
- 对账户管理类、预算类、评分/状态类公式，优先固定面板展示
- 不必强行伪装成振荡器/曲线信号

### 可吸收手法3：参数要显式，假设要写清

原文参数：
- 权益
- 年化回报
- 回撤容忍（实质更像收益提取折扣）

**项目级规则**：
- 账户管理类工具必须把关键参数显式化
- 必须标注：年化是假设值，不是保证值
- 输出结果是近似预算，不是现金流承诺

### 可吸收手法4：`POW(1+收益率,1/12)` 可作为“平滑复利近似换月度”模板

```text
MONTH_MUL:=POW(1+0.01*RET_Y,1/12);
MONTH_BUD:=EQUITY*CUT_RATE*(MONTH_MUL-1);
```

**适用**：
- 年化目标拆月度预算
- 风险预算 / 收益预算近似换算

**规则**：
- 必须标注“平滑复利近似”
- 不能把它当成真实收益路径预测

### 明确不吸收1：把收益提取折扣率直接包装成“最大回撤容忍”

原文说明存在概念混淆。

**项目级规则**：
- 若公式本体只是“你愿意从理论月收益里拿走多少比例”，就应表述为：
  - 收益提取折扣率
  - 收益保留比例
  - 月度提取预算折扣
- 不要直接混称“最大回撤控制”

### 明确不吸收2：把账户预算器包装成交易信号指标

**项目级规则**：
- 账户管理型公式不应伪装成择时指标
- 交付时必须明确：它不判断买卖点，不判断趋势，只服务账户层纪律

### 项目级沉淀

后续生成通达信“工具面板类”公式时，默认优先复用：

1. 参数显式化（权益 / 假设收益 / 折扣率）
2. `DRAWTEXT_FIX` 固定面板输出
3. 年化 → 月度的平滑复利近似换算
4. 风险提示和假设边界必须写清

并默认规避：
- 把预算器包装成行情信号指标
- 用不准确术语混淆回撤/提取比例/风险预算
- 暗示收益承诺


## 《2026-04-20 从〈一文读懂通达信筹码成本：从5%到95%，看透主力成本区〉提炼的写法》

> 素材：微信公众号《贝叶斯量化科技》| 于斯极 | 2026-04-20
> 原文核心：用 `WINNER(CLOSE)` + `COST(5/15/85/95)` + 一个简单集中度表达，搭建筹码状态面板

### 核心判断

这篇文章最值得吸收的，不是“主力成本区”这个包装，而是：

1. **把 `WINNER()` 当作盈利盘/拥挤度状态变量**
2. **把 `COST()` 当作成本带解释变量**
3. **把成本带宽度收缩/发散当作筹码集中度状态**

但必须明确：
- 它更适合做 **状态解释层**，不是单独的交易信号层
- 文章里的 Python 近似实现 **不严谨，不能照抄**
- `np.percentile(close)` **不等价于** 通达信 `COST()`

### 可吸收手法1：`WINNER()` 更适合作为盈利盘状态，不直接神化成买卖点

```text
PROFIT_RT:WINNER(CLOSE)*100,NODRAW;
```

**适用**：
- 盈利盘拥挤度
- 上方潜在兑现压力
- 趋势阶段解释

**规则**：
- `WINNER` 高 → 趋势强，但兑现盘也可能增加
- `WINNER` 低 → 套牢盘重，修复空间可能存在，但不能自动等于抄底点

### 可吸收手法2：用 `COST(15/85)` 或 `COST(5/95)` 做成本带，不把它神化成“主力成本”

```text
COST_L:=COST(15);
COST_H:=COST(85);
```

**用途**：
- 当前价格位于主要成本带之上 / 之中 / 之下
- 回踩是否接近主要筹码区
- 上方成本压力区、下方筹码支撑区解释

**规则**：
- `COST()` 更适合做成本带解释层
- 不要把 `COST(95)` 直接包装成“主力真实成本”

### 可吸收手法3：成本带宽度可转成“集中/发散”状态量

原文写法：

```text
CHIP_COND:=(COST(HIGH_P)-COST(LOW_P))/(COST(HIGH_P)+COST(LOW_P))*100;
```

更推荐工程口径：

```text
COST_H:=COST(95);
COST_L:=COST(5);
CHIP_WD:=(COST_H-COST_L)/(COST_H+COST_L+0.001)*100;
```

**适用**：
- 压缩末期识别
- 成本带发散/收敛
- 配合趋势突破、震荡平衡区识别

**规则**：
- 集中度/带宽适合作为状态量，不单独神化成买卖信号

### 可吸收手法4：筹码状态指标更适合做“背景板”，不适合独立做扳机

推荐分层：

```text
{状态层}
PROFIT_RT:=WINNER(CLOSE)*100;
COST_L:=COST(15);
COST_H:=COST(85);
CHIP_WD:=(COST_H-COST_L)/(COST_H+COST_L+0.001)*100;

{解释层}
IN_COST_ZONE:=C>=COST_L AND C<=COST_H;
ABOVE_COST:=C>COST_H;
BELOW_COST:=C<COST_L;

{信号层（需另配趋势/量能/结构）}
```

**项目级规则**：
- 筹码成本类变量优先做解释层/背景板
- 只有与趋势、量能、结构共振时，才允许进入信号层

### 明确不吸收1：`np.percentile(close)` 冒充 `COST()`

原文 Python：

```python
def cost(percentile, price_data):
    return np.percentile(price_data, percentile)
```

这是高风险误导。

**项目级规则**：
- 收盘价分位数 ≠ 筹码成本分位数
- 若 Python/回测版无法真实复刻 `COST()`，必须明确标注为“代理变量”，不能伪装成等价实现

### 明确不吸收2：随机数伪实现 `WINNER()`

原文 Python 出现：

```python
return np.random.uniform(0, 100)
```

**项目级规则**：
- 演示代码若未真实实现，不得在交付中当成可复现逻辑
- `WINNER()` 若不能精确复刻，就保持通达信原生解释口径，不要拿伪代码糊弄

### 项目级沉淀

后续编写筹码成本类通达信副图时，默认优先复用：

1. `WINNER()` → 盈利盘/拥挤度状态层
2. `COST(15/85)` / `COST(5/95)` → 成本带解释层
3. 成本带宽度 → 集中/发散状态量
4. 与趋势/量能/结构共振后再进入信号层

并默认规避：
- 把 `COST()` 神化成“主力成本真相”
- 用收盘价分位数冒充 `COST()`
- 用伪 Python 实现代替真实逻辑


## 《2026-04-17 从〈通达信热力图指标Heat Map〉提炼的写法》

> 素材：微信公众号《贝叶斯量化科技》| 于斯极 | 2026-04-17
> 原文：Pine Script 热力图指标（30周期动量颜色带）+ 直译通达信 STICKLINE 版

### 核心思想

用**颜色条带**表示当前收盘价相对于过去 N 根收盘价的高低（N=1~29）：
- 红色 = 上涨（CLOSE > REF(CLOSE,N)）
- 绿色 = 下跌（CLOSE ≤ REF(CLOSE,N)）

在垂直方向排列 29 个颜色条，形成"热力图"，直观呈现**多周期动量方向一致性**。

### Pine → 通达信 翻译关键差异

| Pine | 通达信 | 注意 |
|------|--------|------|
| `plot(N, color=a1)` 在独立刻度 | STICKLINE(start, end, ...) 的 Y 轴是价格轴 | 直译版 Y=1~29 会跑到极低价格区，主图叠加时仅对低价股有效 |
| `A?color.green:color.red` 三元表达式 | `IF(A, COLORRED, COLORGREEN)` | 完全对应 |
| `transp=0` 透明度 | TDX STICKLINE 无透明参数 | 直接去掉透明控制 |

### 原文 STICKLINE 直译版（58行）

```通达信
STICKLINE(CLOSE>REF(CLOSE,1),1,1.2,3,0),COLORRED;
STICKLINE(CLOSE<=REF(CLOSE,1),1,1.2,3,0),COLORGREEN;
STICKLINE(CLOSE>REF(CLOSE,2),2,2.2,3,0),COLORRED;
STICKLINE(CLOSE<=REF(CLOSE,2),2,2.2,3,0),COLORGREEN;
{... 共29组，每组2行 ...}
STICKLINE(CLOSE>REF(CLOSE,29),29,29.2,3,0),COLORRED;
STICKLINE(CLOSE<=REF(CLOSE,29),29,29.2,3,0),COLORGREEN;
```

⚠️ **局限性**：Y 轴 1~29 在主图是真实价格坐标，仅适合 10 元以下股票。ETF 和高价股会失效。

### 可落地的精简版工程写法（ETF/低价股主图叠加）

```通达信
{Heat Map 精简版 - 适合ETF和10元以下标的}
HN1:STICKLINE(CLOSE>REF(CLOSE,1),0.5,0.8,1,0),COLORRED;
HN1G:STICKLINE(CLOSE<=REF(CLOSE,1),0.5,0.8,1,0),COLORGREEN;
HN2:STICKLINE(CLOSE>REF(CLOSE,2),1.0,1.3,1,0),COLORRED;
HN2G:STICKLINE(CLOSE<=REF(CLOSE,2),1.0,1.3,1,0),COLORGREEN;
HN3:STICKLINE(CLOSE>REF(CLOSE,3),1.5,1.8,1,0),COLORRED;
HN3G:STICKLINE(CLOSE<=REF(CLOSE,3),1.5,1.8,1,0),COLORGREEN;
HN4:STICKLINE(CLOSE>REF(CLOSE,4),2.0,2.3,1,0),COLORRED;
HN4G:STICKLINE(CLOSE<=REF(CLOSE,4),2.0,2.3,1,0),COLORGREEN;
HN5:STICKLINE(CLOSE>REF(CLOSE,5),2.5,2.8,1,0),COLORRED;
HN5G:STICKLINE(CLOSE<=REF(CLOSE,5),2.5,2.8,1,0),COLORGREEN;
```

### 可扩展的四种变体

| 变体 | 颜色规则 | 用途 |
|------|---------|------|
| **量能热力图** | `VOL > REF(VOL,N)` → 红 / 绿 | 判断各周期量能方向一致性 |
| **波幅热力图** | `ATR(14) > REF(ATR(14),N)` → 红 / 绿 | 判断波动率扩张/收缩 |
| **RSI热力图** | `RSI(6) > 50` → 红 / 绿 | 判断短周期超买超卖 |
| **趋势热力图** | `CLOSE > MA(CLOSE,N)` 多周期 | 判断均线系统多空一致性 |

### 重要教训

1. **Pine 独立刻度 ≠ 通达信价格轴**：Pine 的 `plot(N)` 可以画在任意数值刻度上；通达信 STICKLINE/POLYLINE 必须在价格坐标轴上。这是 Pine → 通达信 翻译时最容易踩的坑。
2. **竖条宽度由 STICKLINE 第4参数控制**：`STICKLINE(cond, start, end, width, empty)` 的第4个参数（width）是线宽，非高度。条带"高度"实际上由 start-end 差值决定。
3. **该指标适合作为辅助参考层**，不是独立信号，不建议作为买卖决策依据。

## 《2026-04-21 从L2主力资金追踪指标报错提炼的写法》

### 核心教训：BIDVOL1~5 / ASKVOL1~5 不是通达信标准函数

**报错现象**：
```
错误句：买盘总量:=BIDVOL1+BIDVOL2+BIDVOL3+BIDVOL4+BIDVOL5
详细信息：未知字符串
错误起始位置：642；长度：7
```

**根因**：
- `BIDVOL1~5` 和 `ASKVOL1~5` 不是通达信内置函数
- 这是部分Level-2数据接口的专有函数，不是通达信公式系统原生支持
- 即使有L2数据，也无法在公式编辑器中直接使用这些函数名

**正确替代方案**：

| 原意图 | 错误写法 | 正确写法 |
|--------|---------|---------|
| 买盘集中度 | `BIDVOL1/(BIDVOL1+...+BIDVOL5)` | `BUYVOL/(BUYVOL+SELLVOL)` 主动买入占比 |
| 卖盘集中度 | `ASKVOL1/(ASKVOL1+...+ASKVOL5)` | `SELLVOL/(BUYVOL+SELLVOL)` 主动卖出占比 |
| 盘口压力 | `ASKVOL1~5` 五档卖盘 | 无直接替代，改用成交量/主动买卖盘推断 |

**通达信L2数据可用函数清单**：

✅ **确定可用**：
- `BUYVOL`：主动买入量（需L2）
- `SELLVOL`：主动卖出量（需L2）
- `WINNER(P)`：价格P以下的获利盘比例
- `COST(N)`：N%获利盘的成本价

⚠️ **版本风险**：
- `BIGORDER`：大单统计（部分版本不支持）
- `LARGEORDER`：特大单统计（部分版本不支持）

🚫 **不存在/不可用**：
- `BIDVOL1~5`：五档买盘（不是通达信函数）
- `ASKVOL1~5`：五档卖盘（不是通达信函数）
- `BIGBUYORDER`：大单买入（需新版，兼容性差）
- `BIGSELLORDER`：大单卖出（需新版，兼容性差）

**项目级规则**：
1. 生成L2相关指标前，必须先查验函数是否真实存在于通达信函数库
2. 不能因为"逻辑上应该有"就假设函数存在
3. 盘口集中度类需求，优先改用 `BUYVOL/SELLVOL` 主动买卖比例替代
4. 若用户明确要求五档盘口，必须先确认其通达信版本是否支持，或改用外部数据接口

**修复模板**：
```text
{错误写法}
买盘总量:=BIDVOL1+BIDVOL2+BIDVOL3+BIDVOL4+BIDVOL5;
买盘集中度:=BIDVOL1/买盘总量*100;

{正确写法}
主动买入量:=BUYVOL;
主动卖出量:=SELLVOL;
主动买入比例:=主动买入量/(主动买入量+主动卖出量+0.001)*100;
```

**适用场景**：
- 主力资金追踪
- 买卖盘力量对比
- 资金流向分析
- 盘口博弈强度

**不适用场景**：
- 真正的五档盘口深度分析（需外部接口）
- 大单逐笔追踪（需专业Level-2终端）

