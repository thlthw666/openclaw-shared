# GNBLOCK - 概念板块函数

## 定义
返回当前股票所属的概念板块名称（字符串）。

## 语法
```tdx
GNBLOCK
```

## 参数
无参数。

## 返回值
- 类型：字符串
- 内容：概念板块名称（如"人工智能"、"新能源汽车"等）

## 示例

### 示例1：显示概念板块
```tdx
DRAWTEXT_FIX(ISLASTBAR,0.2,0,0,'概念板块:'),COLORYELLOW;
DRAWTEXT_FIX(ISLASTBAR,0.24,0,0,GNBLOCK),COLORYELLOW;
```
**说明**：在图表上显示"概念板块：人工智能"

### 示例2：字符串拼接
```tdx
DRAWTEXT_FIX(1,0.00,0.2,0,STRCAT('所属概念:',GNBLOCK));
```
**说明**：显示"所属概念：人工智能"

### 示例3：概念热度监控
```tdx
概念指数:=INDEXC;
概念热度:=(概念指数-REF(概念指数,5))/REF(概念指数,5)*100;
DRAWTEXT_FIX(概念热度>10,0,0.05,0,STRCAT(GNBLOCK,'爆发')),COLORRED;
```
**说明**：当概念板块5日涨幅超过10%时，显示"XX爆发"

### 示例4：概念轮动识别
```tdx
概念强度:=COUNT(INDEXC>REF(INDEXC,1),10);
热门概念:=概念强度>=7;
DRAWTEXT_FIX(热门概念,0,0,0,STRCAT(GNBLOCK,'热门')),COLORYELLOW;
```
**说明**：当概念板块10天内有7天上涨时，标识为热门概念

## 常见错误

### 错误1：尝试比较概念名称
```tdx
❌ 错误：XG:GNBLOCK='人工智能';
✅ 正确：XG:STRFIND(GNBLOCK,'人工智能',1)>0;
```
**原因**：字符串比较需要使用 STRFIND 函数

### 错误2：尝试赋值给数值变量
```tdx
❌ 错误：概念:=GNBLOCK;
✅ 正确：直接使用 GNBLOCK，不需要赋值
```
**原因**：GNBLOCK 返回字符串，不能赋值给数值变量

## 实战应用

### 应用1：概念炒作监控
```tdx
DRAWTEXT_FIX(ISLASTBAR,0.2,0,0,'概念板块:'),COLORYELLOW;
DRAWTEXT_FIX(ISLASTBAR,0.24,0,0,GNBLOCK),COLORYELLOW;
概念涨幅:=(INDEXC-REF(INDEXC,10))/REF(INDEXC,10)*100;
DRAWTEXT_FIX(ISLASTBAR,0.3,0,0,STRCAT('10日涨幅:',VAR2STR(概念涨幅,2),'%')),COLORWHITE;
```
**说明**：显示概念板块及其10日涨幅，监控炒作热度

### 应用2：概念龙头识别
```tdx
概念强度:=(INDEXC-REF(INDEXC,5))/REF(INDEXC,5)*100;
个股强度:=(C-REF(C,5))/REF(C,5)*100;
龙头:=个股强度>概念强度*1.5;
DRAWTEXT_FIX(龙头,0,0,0,STRCAT(GNBLOCK,'龙头')),COLORRED;
```
**说明**：当个股涨幅超过概念板块涨幅1.5倍时，标识为龙头

### 应用3：概念题材跟踪
```tdx
题材爆发:=COUNT(INDEXC>REF(INDEXC,1)*1.03,5)>=2;
DRAWTEXT_FIX(题材爆发,0,0.05,0,STRCAT(GNBLOCK,'题材爆发')),COLORYELLOW;
```
**说明**：当概念板块5天内有2天涨幅超过3%时，标识为题材爆发

### 应用4：概念持续性判断
```tdx
概念持续:=COUNT(INDEXC>REF(INDEXC,1),20)>=12;
概念衰退:=COUNT(INDEXC<REF(INDEXC,1),10)>=7;
DRAWTEXT_FIX(概念持续,0,0,0,STRCAT(GNBLOCK,'持续')),COLORRED;
DRAWTEXT_FIX(概念衰退,0,0,0,STRCAT(GNBLOCK,'衰退')),COLORGREEN;
```
**说明**：判断概念板块的持续性和衰退信号

## 技巧

### 技巧1：概念轮动跟踪
跟踪不同概念板块的涨跌顺序，识别市场热点轮动。

### 技巧2：概念龙头挖掘
对比个股涨幅与概念板块涨幅，挖掘概念龙头股。

### 技巧3：概念炒作周期
概念炒作通常有3-5天的爆发期，可结合时间周期判断。

### 技巧4：概念题材叠加
一只股票可能属于多个概念，可结合 HYBLOCK、DYBLOCK 综合分析。

## 性能优化
- GNBLOCK 是轻量级函数，无需优化
- 避免在循环中重复调用（虽然通达信不支持循环）

## 相关函数
- `HYBLOCK`：行业板块
- `DYBLOCK`：地域板块
- `FGBLOCK`：风格板块
- `INDEXC`：板块指数收盘价
- `STRCAT`：字符串拼接
- `DRAWTEXT_FIX`：固定位置显示文字

## 反向链接
- [[板块信息显示]]
- [[概念轮动分析]]
- [[题材炒作监控]]
- [[龙头股识别]]
