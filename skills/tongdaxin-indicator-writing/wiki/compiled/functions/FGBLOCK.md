# FGBLOCK - 风格板块函数

## 定义
返回当前股票所属的风格板块名称（字符串）。

## 语法
```tdx
FGBLOCK
```

## 参数
无参数。

## 返回值
- 类型：字符串
- 内容：风格板块名称（如"大盘蓝筹"、"中小盘成长"等）

## 示例

### 示例1：显示风格板块
```tdx
DRAWTEXT_FIX(ISLASTBAR,0,0.05,0,'风格板块:'),COLORYELLOW;
DRAWTEXT_FIX(ISLASTBAR,0.04,0.05,0,FGBLOCK),COLORYELLOW;
```
**说明**：在图表上显示"风格板块：大盘蓝筹"

### 示例2：字符串拼接
```tdx
DRAWTEXT_FIX(1,0.00,0.25,0,STRCAT('投资风格:',FGBLOCK));
```
**说明**：显示"投资风格：大盘蓝筹"

### 示例3：风格轮动监控
```tdx
风格指数:=INDEXC;
风格强度:=(风格指数-REF(风格指数,10))/REF(风格指数,10)*100;
DRAWTEXT_FIX(风格强度>8,0,0.1,0,STRCAT(FGBLOCK,'强势')),COLORRED;
```
**说明**：当风格板块10日涨幅超过8%时，显示"XX强势"

### 示例4：风格切换识别
```tdx
风格活跃:=COUNT(INDEXC>REF(INDEXC,1),5)>=4;
风格低迷:=COUNT(INDEXC<REF(INDEXC,1),5)>=4;
DRAWTEXT_FIX(风格活跃,0,0,0,STRCAT(FGBLOCK,'活跃')),COLORRED;
DRAWTEXT_FIX(风格低迷,0,0,0,STRCAT(FGBLOCK,'低迷')),COLORGREEN;
```
**说明**：识别风格板块的活跃和低迷状态

## 常见错误

### 错误1：尝试比较风格名称
```tdx
❌ 错误：XG:FGBLOCK='大盘蓝筹';
✅ 正确：XG:STRFIND(FGBLOCK,'大盘',1)>0;
```
**原因**：字符串比较需要使用 STRFIND 函数

### 错误2：尝试赋值给数值变量
```tdx
❌ 错误：风格:=FGBLOCK;
✅ 正确：直接使用 FGBLOCK，不需要赋值
```
**原因**：FGBLOCK 返回字符串，不能赋值给数值变量

## 实战应用

### 应用1：风格轮动策略
```tdx
DRAWTEXT_FIX(ISLASTBAR,0,0.05,0,'风格板块:'),COLORYELLOW;
DRAWTEXT_FIX(ISLASTBAR,0.04,0.05,0,FGBLOCK),COLORYELLOW;
风格涨幅:=(INDEXC-REF(INDEXC,20))/REF(INDEXC,20)*100;
DRAWTEXT_FIX(ISLASTBAR,0.1,0.05,0,STRCAT('20日涨幅:',VAR2STR(风格涨幅,2),'%')),COLORWHITE;
```
**说明**：显示风格板块及其20日涨幅，跟踪风格轮动

### 应用2：大小盘切换
```tdx
大盘风格:=STRFIND(FGBLOCK,'大盘',1)>0;
小盘风格:=STRFIND(FGBLOCK,'小盘',1)>0;
风格强度:=(INDEXC-REF(INDEXC,10))/REF(INDEXC,10)*100;
DRAWTEXT_FIX(大盘风格 AND 风格强度>5,0,0,0,'大盘占优'),COLORRED;
DRAWTEXT_FIX(小盘风格 AND 风格强度>5,0,0,0,'小盘占优'),COLORYELLOW;
```
**说明**：识别大盘和小盘风格的切换

### 应用3：价值成长切换
```tdx
价值风格:=STRFIND(FGBLOCK,'价值',1)>0;
成长风格:=STRFIND(FGBLOCK,'成长',1)>0;
风格强度:=(INDEXC-REF(INDEXC,10))/REF(INDEXC,10)*100;
DRAWTEXT_FIX(价值风格 AND 风格强度>5,0,0,0,'价值占优'),COLORBLUE;
DRAWTEXT_FIX(成长风格 AND 风格强度>5,0,0,0,'成长占优'),COLORMAGENTA;
```
**说明**：识别价值和成长风格的切换

### 应用4：风格持续性判断
```tdx
风格持续:=COUNT(INDEXC>REF(INDEXC,1),30)>=18;
风格衰退:=COUNT(INDEXC<REF(INDEXC,1),10)>=7;
DRAWTEXT_FIX(风格持续,0,0,0,STRCAT(FGBLOCK,'持续')),COLORRED;
DRAWTEXT_FIX(风格衰退,0,0,0,STRCAT(FGBLOCK,'衰退')),COLORGREEN;
```
**说明**：判断风格板块的持续性和衰退信号

## 技巧

### 技巧1：风格轮动周期
风格轮动通常有3-6个月的周期，可结合长期均线判断。

### 技巧2：风格与市场环境
牛市偏好成长、小盘；熊市偏好价值、大盘。

### 技巧3：风格与政策导向
政策导向会影响风格轮动，如"稳增长"利好大盘蓝筹。

### 技巧4：风格与资金流向
大资金偏好大盘蓝筹，游资偏好小盘题材。

## 性能优化
- FGBLOCK 是轻量级函数，无需优化
- 避免在循环中重复调用（虽然通达信不支持循环）

## 相关函数
- `HYBLOCK`：行业板块
- `DYBLOCK`：地域板块
- `GNBLOCK`：概念板块
- `INDEXC`：板块指数收盘价
- `STRCAT`：字符串拼接
- `DRAWTEXT_FIX`：固定位置显示文字
- `STRFIND`：字符串查找

## 反向链接
- [[板块信息显示]]
- [[风格轮动分析]]
- [[大小盘切换]]
- [[价值成长切换]]
