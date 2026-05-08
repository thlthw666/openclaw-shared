# 复杂通达信指标工程化编写规范

> 基于LIJINZ指标（32变量五层架构）深度拆解，提炼出编写长逻辑稳定通达信指标的工程方法论。

---

## 一、LIJINZ五层架构模式（核心设计原则）

LIJINZ把32个变量按功能严格分层，每层只做一件事：

- 第1层（原料层 1~7）：WINNER筹码、高低点区间参数
- 第2层（特征层 8~12）：SMA平滑位置、三重降噪
- 第3层（核心信号层 13~14）：主线=价格位置x筹码权重；ATAN角度=动量衰减
- 第4层（辅助信号层 15~31）：RSI/威廉/KDJ/EMA/回撤7重底部共振
- 第5层（输出层 32~33+）：STICKLINE/DRAWICON/水平线/CROSS信号

工程原则：每层输出只依赖上一层，不跨层引用，依赖关系清晰可追溯。

---

## 二、变量命名规范

- 短指标：功能名+X后缀，如 VOLX / RETX / KDJX
- 长复杂指标：统一前缀+序号，如 OFI1..OFI20
- 序号体现依赖顺序（小序号是大序号的原料）
- 禁用保留名：TR/MA/RSI/ATR/STD/OBV/KDJ/MACD/BOLL/SAR/CCI/WR
---

## 三、三大核心可复用模块

### 模块A：区间归一化

    HHVN:=HHV(H,75);
    LLVN:=LLV(L,75);
    RANGN:=(HHVN-LLVN)/100+0.001;
    NORMC:=SMA((C-LLVN)/RANGN,20,1);
    SMOOTHC:=3*NORMC-2*SMA(NORMC,15,1);

### 模块B：筹码权重调制（LIJINZ核心创新）

    CHIPW:=MA(WINNER(CLOSE*0.95)*100,3);
    MAIN_LINE:(RAW_SIGNAL-100)*CHIPW/100,COLORYELLOW;

物理含义：筹码密集区信号可靠度高，筹码稀少区信号打折。

### 模块C：ATAN角度动量衰减检测

    CHANGEX:=(MAIN-REF(MAIN,1))/(ABS(REF(MAIN,1))+0.001)*100;
    ANGLEX:=ATAN(CHANGEX)*180/3.1416;
    IF(MAIN<REF(MAIN,1),MAIN,DRAWNULL),COLORCYAN,LINETHICK2;
    IF(MAIN>=REF(MAIN,1) AND ANGLEX<-76,MAIN,DRAWNULL),COLORRED,LINETHICK2;

角度参考：>45度强势上涨；0~45度温和上涨；-45~0度动量衰减；<-76度顶部预警。

### 模块D：多重底部共振（7重AND）

    RSI_S:=SMA(MAX(C-REF(C,1),0),7,1)/SMA(ABS(C-REF(C,1)),7,1)*100;
    RSI_M:=SMA(MAX(C-REF(C,1),0),13,1)/SMA(ABS(C-REF(C,1)),13,1)*100;
    COND1:=RSI_S<22 AND RSI_M<28;
    WILLX:=(-200)*(HHV(H,60)-C)/(HHV(H,60)-LLV(L,60)+0.001)+100;
    COND2:=WILLX<-95;
    DD_TOP:=(HHV(H,30)-C)/(C+0.001)*100;
    COND3:=DD_TOP>20;
    KDJX:=(C-LLV(L,15))/(HHV(H,15)-LLV(L,15)+0.001)*100;
    KDJSM:=SMA((SMA(KDJX,4,1)-50)*2,3,1);
    COND4:=KDJSM<-30;
    EMA30X:=EMA(C,30);
    COND5:=EMA30X-C>=-0.25;
    COND6:=BARSCOUNT(C)>50;
    BOTTOM_SIG:=COND1 AND COND2 AND COND3 AND COND4 AND COND5 AND COND6;
    STICKLINE(BOTTOM_SIG,0,-80,5,0),COLORRED,LINETHICK3;
---

## 四、复杂指标标准工作流（5步法）

### Step 1：功能分层设计（写公式前先画架构）

    [输入] OHLCV原始数据
      下
    [第1层] 基础参数：均线/高低点/归一化分母
      下
    [第2层] 特征提取：各维度信号计算
      下
    [第3层] 核心融合：筹码调制/角度检测
      下
    [第4层] 辅助验证：多重条件AND
      下
    [第5层] 输出绘图：主线+方向色+水平线+DRAWICON

### Step 2：序号分配规划

- 变量1~9：第1层原料
- 变量10~19：第2层特征
- 变量20~29：第3/4层融合与辅助
- 变量30+：条件判断+输出控制

### Step 3：防御性编程（每层必做）

- 分母加0.001防除零
- 变量名加前缀/后缀避免保留名
- NOT必须加括号NOT(X)
- DRAWICON独立三参数，不嵌套在IF里

### Step 4：方向色切换（LIJINZ标志性技法）

    下降段:IF(MAIN<REF(MAIN,1),MAIN,DRAWNULL),LINETHICK2,COLORCYAN;
    顶背离段:IF(MAIN>=REF(MAIN,1) AND ANGLEX<-76,MAIN,DRAWNULL),LINETHICK2,COLORRED;
    主线:MAIN,LINETHICK1,COLORYELLOW;

同一条线，下降段青色，顶背离红色，正常段黄色。**项目内默认避免白色主线。**

### Step 5：验收检查清单

- 变量名无保留名冲突
- 所有除法分母已加防零保护
- DRAWICON独立三参数
- NOT全部加括号
- 无BACKSET/ZIG/FUTURE等未来函数
- 选股条件无绘图语句
- 分层架构清晰无跨层乱引用
- 信号只用CROSS而非简单>或<
- 修改后必须给完整可复制版，不只给局部diff

---

## 五、副图标准输出层模板

    主输出:OUTPUT_VAL,LINETHICK2,COLORYELLOW;
    下阈值:-100,LINETHICK2,COLORGREEN;
    零轴:0,LINETHICK1,COLORGRAY;
    辅助轴:-50,DOTLINE,COLORBLUE;
    DRAWICON(CROSS(OUTPUT_VAL,-90),-100,1);
    DRAWICON(CROSS(0,OUTPUT_VAL),0,2);
    DRAWICON(CROSS(OUTPUT_VAL,-100),-100,1);
    DRAWICON(CROSS(-10,OUTPUT_VAL),0,2);

---

## 六、LIJINZ工程化启示总结

1. 分层命名是可维护性的根基，不要把所有变量混在一起
2. 筹码调制让技术信号有了市场微观结构支撑
3. ATAN角度把斜率变化量化为直觉可读的角度值
4. 多重AND条件把误报率降到极低，代价是信号稀少
5. 方向色切换让一条线同时传递多层信息
6. CROSS替代简单>/<，只在状态切换时触发，避免频繁标记

---

## 七、2026-03-31 新增：复杂指标的三个新增工程原则

### 原则一：`COUNT(...,N)=1` 控制信号新鲜度

    RAW_SIG:=CROSS(A,B);
    FRESH_SIG:=COUNT(RAW_SIG,3)=1;

- 用途：避免同一个条件连续多根K线成立时反复打点
- 适用：首次金叉、首次放量、首次共振、首次开窗
- 核心原则：**状态持续不等于信号刷新**

### 原则二：相对指数归一化模块要会复用

    REL_C:=1000*C/INDEXC;
    REL_POS:=(REL_C-LLV(REL_C,250))/(HHV(REL_C,250)-LLV(REL_C,250)+0.001)*100;
    REL_LOW:=REL_POS<20;

- 作用：把“绝对低位”升级成“相对市场长期低位”
- 适用：左侧抄底、底部修复、弱转强

### 原则三：研究层复杂，展示层克制

    INTERNAL_A:VALA,NODRAW;
    INTERNAL_B:VALB,NODRAW;
    主输出:FINAL_VAL,LINETHICK2,COLORYELLOW;
    DRAWICON(FINAL_SIG,PRICE_POS,25);

- 中间变量用于研究和复用，不代表都要画到图上
- 默认交付只保留：主线 / 关键辅助线 / 参考线 / 少量信号图标

## 八、事件驱动选股指标的五条编写原则

> 来源：2026-03-29 对三均线高量阴突破+缩量回调指标的编写逻辑分析，提炼为通用选股指标编写原则。

### 原则一：事件锚点 + 时间窗口

用 BARSLAST(A) 找到有意义的市场行为事件（如高量阴、涨停、缩量回踩）的发生位置，后续所有条件以该事件为参照系（距离窗口、参考价位）。

- 比移动均线更精准：锚定的是真实发生的市场行为，而非任意平滑窗口
- 代码模式：AA:=BARSLAST(A); ... BETWEEN(AA, 25, 2) ...
- 通用原则：找到触发事件 → 以事件为坐标原点 → 在合理时间窗口内寻找跟进信号

### 原则二：多层过滤漏斗，各层职责分离

选股条件按四层分开写，每层只解决一个独立问题：

    [标的池过滤 TJ] → [趋势结构确认 ZBCL5] → [异常形态排除 PC] → [信号触发 A2] → [最终选股 XG]

- 各层独立可测试：调整一层不影响其他层
- 禁止把标的适配性和信号触发混写在同一个条件里
- 通用原则：标的筛选 / 结构确认 / 风险排除 / 信号触发 四层分离

### 原则三：用"异常排除"代替"条件堆叠"

PC层的写法是反向逻辑：不定义"要出现什么好信号"，而是排除"近期已知的有害模式"（炸板、一字板次日高开回落）。

    PC:=COUNT(ZZT,15)=0 AND COUNT(YZB,15)=0;

- 负向过滤比正向条件更难被过拟合："坏事没发生"是更稳健的边界
- 通用原则：风险过滤层优先用"排除已知有害模式"，不要试图精确定义"理想形态"

### 原则四：参考价位用实际成交数据，不用任意均线

用 REF((O+C)/2, AA) 作为支撑/压力参考位，该价位在市场上真实存在大量筹码，具有实际支撑含义。

- 均价（开收平均）> 任意周期均线：前者有筹码密集区含义，后者是平滑噪音
- 同类选择：成交均价、VWAP、量能加权价均优于 MA5/MA10
- 通用原则：参考价位尽量选有筹码密集区含义的计算方式

### 原则五：历史强势行为作为标的池准入条件

REF(COUNT(ZT,180)>0,1) 要求近180日内有涨停记录，筛掉从未被激活的僵尸股。

- 物理含义：该标的曾被市场证明具备被操作的条件（流动性、题材、筹码结构）
- 低成本高效的标的质量过滤器，比静态财务指标更贴近市场行为
- 通用原则：用历史上"曾经发生过的强势行为"作为准入门槛，而不只看当前静态指标

### 反面教材：参数堆叠与过拟合风险

BETWEEN(AA,25,2)、BETWEEN(A1,25,1) 等具体数值边界是历史拟合产物。

- 验证方法：参数 ±20% 后策略表现不应剧烈变化，否则说明在走钢丝
- 时间窗口边界要有市场逻辑支撑（如25日=一个月交易日有一定意义）
- 纯靠回测优化出的边界参数，上线前必须做参数敏感性测试
