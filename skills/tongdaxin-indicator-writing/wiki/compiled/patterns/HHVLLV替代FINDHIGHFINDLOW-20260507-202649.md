# HHV/LLV替代FINDHIGH/FINDLOW

**分类**: patterns

**描述**: 用HHV(C,N)和LLV(C,N)直接取最高/最低价，而非FINDHIGH/FINDLOW

**适用场景**: 需要取一段时间内的最高/最低价时，HHV/LLV更简洁高效

**示例**:
```
平台最高:=HHV(C,N); 平台最低:=LLV(C,N)
```

