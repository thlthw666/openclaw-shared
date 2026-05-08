# DRAWTEXT+DRAWICON组合信号

**分类**: patterns

**描述**: 用DRAWTEXT显示MACD金叉/死叉星号，用DRAWICON显示大盘情绪买卖信号

**适用场景**: 需要在量柱上叠加多个信号时，用文字+图标组合标注

**示例**:
```
DRAWTEXT(CROSS(DIF,DEA),V120*2,'★'),COLORRED; DRAWICON(XG1,V,34)
```

