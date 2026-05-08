### 均线粘合状态因子标准模板 (MA Convergence Factor)

**1. 定义层 (Definitions)**
- **Pairwise Gap (成对距离)**: 任意两条均线之间的绝对距离之和。相比极差，它更能反映整体的“拧巴”程度。
- **Slope Score (斜率得分)**: 统计窗口内均线的方向一致性。用于排除“急涨/急跌中的交叉（伪粘合）”。
- **Relative Percentile (相对分位数)**: 使用 120 日滚动分位数（建议 20% 位）来定义个股自身的“压缩”。

**2. 通达信量化实现 (TDX Implementation)**
```tdx
{均线压缩状态判定}
MA5:=MA(C,5);
MA10:=MA(C,10);
MA20:=MA(C,20);
MA30:=MA(C,30);

{计算离散度 - 极差比法}
MAX_MA:=MAX(MAX(MA5,MA10),MAX(MA20,MA30));
MIN_MA:=MIN(MIN(MA5,MA10),MIN(MA20,MA30));
SPREAD:=(MAX_MA-MIN_MA)/MIN_MA*100;

{自适应阈值：120日内 SPREAD 的 20% 分位数}
THRESHOLD:=EMA(LLV(SPREAD,120),5)*1.2;

{斜率过滤：均线必须处于走平状态，不能是大斜率交叉}
SLOPE_CHECK:=ABS(MA30/REF(MA30,5)-1)*100 < 1;

{粘合状态判定}
IS_CONVERGED: SPREAD < THRESHOLD AND SLOPE_CHECK, NODRAW, COLORGRAY;

{绘图：在副图显示粘合强度}
STICKLINE(IS_CONVERGED, 0, SPREAD, 2, 0), COLOR888888;
压缩线: SPREAD, COLORGRAY;
压缩门限: THRESHOLD, DOTLINE, COLORRED;
```

**3. 工程避坑 (Gotchas)**
- **属性顺序**: 线型在前 (DOTLINE)，颜色在后 (COLORRED)。
- **白色禁忌**: 统一使用 COLORGRAY 或十六进制色值。
- **状态识别**: 粘合是“状态”，变盘是“动作”；必须配合成交量或价格突破作为触发信号。