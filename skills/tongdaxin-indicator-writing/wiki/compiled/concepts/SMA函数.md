# SMA函数

**分类**：核心函数  
**难度**：⭐⭐⭐  
**实战价值**：⭐⭐⭐⭐  
**学习来源**：多周期指标共振-深度学习报告.md（2026-05-04）

---

## 核心定义


**通达信语法**：
```tdx
SMA(X, N, M)
```

**数学公式**：
```
SMA[i] = (M * X[i] + (N - M) * SMA[i-1]) / N
```

**Python实现**：
```python
def sma(series, n, m):
    result = np.full(len(series), np.nan)
    first_valid = series.first_valid_index()
    result[first_valid] = series[first_valid]
    
    for i in r

---

## 实战应用

（待补充）

---

## 相关词条

（待补充）
