# DRAWICON+DRAWTEXT组合标注

**分类**: patterns

**描述**: 用DRAWICON在K线上显示图标，用DRAWTEXT显示文字说明

**适用场景**: 需要在K线图上标注信号时，图标+文字组合更直观

**示例**:
```
DRAWICON(CROSS(启动线,主力线),L*1.002,23); DRAWTEXT(CROSS(启动线,主力线),LOW*1.01,' →主力关注'),COLORYELLOW
```

