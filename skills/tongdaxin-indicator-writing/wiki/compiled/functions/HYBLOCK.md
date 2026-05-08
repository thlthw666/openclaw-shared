# HYBLOCK - 行业板块函数

## 定义
返回当前股票所属的行业板块名称（字符串）。

## 语法
```tdx
HYBLOCK
```

## 参数
无参数。

## 返回值
- 类型：字符串
- 内容：行业板块名称（如"电子信息"、"医药制造"等）

## 示例

### 示例1：显示行业板块
```tdx
DRAWTEXT_FIX(ISLASTBAR,0,0,0,'行业板块:'),COLORYELLOW;
DRAWTEXT_FIX(ISLASTBAR,0.04,0,0,HYBLOCK),COLORYELLOW;
```
**说明**：在图表左上角显示"行业板块：电子信息"

### 示例2：字符串拼接
```tdx
DRAWTEXT_FIX(1,0.00,0.1,0,STRCAT('所属行业:',HYBLOCK));
```
**说明**：使用 STRCAT 拼接字符串，显示"所属行业：电子信息"

### 示例3：条件显示
```tdx
DRAWTEXT_FIX(ISLASTBAR AND HYBLOCK='电子信息',0,0,0,'电子板块'),COLORRED;
```
**说明**：只在电子信息板块股票上显示红色文字

### 示例4：板块联动分析
```tdx
同板块强势:=COUNT(INDEXC>REF(INDEXC,1),5)>=3;
DRAWTEXT_FIX(同板块强势,0,0.05,0,STRCAT(HYBLOCK,'板块强势')),COLORRED;
```
**说明**：当行业指数连续5天有3天上涨时，显示"XX板块强势"

## 常见错误

### 错误1：尝试比较板块名称
```tdx
❌ 错误：XG:HYBLOCK='电子信息';
✅ 正确：XG:STRFIND(HYBLOCK,'电子',1)>0;
```
**原因**：字符串比较需要使用 STRFIND 函数

### 错误2：尝试赋值
```tdx
❌ 错误：板块:=HYBLOCK;
✅ 正确：直接使用 HYBLOCK，不需要赋值
```
**原因**：HYBLOCK 返回字符串，不能赋值给数值变量

## 实战应用

### 应用1：板块信息面板
```tdx
DRAWTEXT_FIX(ISLASTBAR,0,0,0,'行业板块:'),COLORYELLOW;
DRAWTEXT_FIX(ISLASTBAR,0.04,0,0,HYBLOCK),COLORYELLOW;
DRAWTEXT_FIX(ISLASTBAR,0.1,0,0,'地域板块:'),COLORYELLOW;
DRAWTEXT_FIX(ISLASTBAR,0.14,0,0,DYBLOCK),COLORYELLOW;
DRAWTEXT_FIX(ISLASTBAR,0.2,0,0,'概念板块:'),COLORYELLOW;
DRAWTEXT_FIX(ISLASTBAR,0.24,0,0,GNBLOCK),COLORYELLOW;
```
**说明**：在图表上显示完整的板块信息面板

### 应用2：板块轮动监控
```tdx
板块指数:=INDEXC;
板块强度:=(板块指数-REF(板块指数,5))/REF(板块指数,5)*100;
DRAWTEXT_FIX(板块强度>5,0,0,0,STRCAT(HYBLOCK,'强势+',VAR2STR(板块强度,2),'%')),COLORRED;
```
**说明**：显示板块5日涨幅，超过5%时标红

## 技巧

### 技巧1：固定位置显示
使用 `DRAWTEXT_FIX` 而非 `DRAWTEXT`，避免文字随K线移动。

### 技巧2：字符串拼接
使用 `STRCAT` 拼接板块名称和其他信息，提高可读性。

### 技巧3：条件显示
使用 `ISLASTBAR` 只在最后一根K线显示，避免重复显示。

### 技巧4：板块联动
结合 `INDEXC` 函数，分析板块指数与个股的联动关系。

## 性能优化
- HYBLOCK 是轻量级函数，无需优化
- 避免在循环中重复调用（虽然通达信不支持循环）

## 相关函数
- `DYBLOCK`：地域板块
- `GNBLOCK`：概念板块
- `FGBLOCK`：风格板块
- `INDEXC`：板块指数收盘价
- `STRCAT`：字符串拼接
- `DRAWTEXT_FIX`：固定位置显示文字

## 反向链接
- [[板块信息显示]]
- [[字符串拼接]]
- [[板块联动分析]]
