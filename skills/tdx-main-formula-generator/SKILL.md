---
description: 根据提示词、Python/Pine 指标片段或策略描述，生成通达信主图、副图、选股或预警公式，并附带参数、假设、未来函数风险与不支持边界。适用于“把这个策略改成通达信公式”“做一个副图/选股/预警公式”“把
  Python 或 Pine 片段改写成通达信公式”等请求。优先处理受约束子集，不负责完整回测、交易执行、DLL 扩展或复杂多周期脚本。
metadata: {}
name: tdx-main-formula-generator
---



# tdx-main-formula-generator

兼容旧 skill 名称，但当前能力已从“主图 MVP”扩到 **主图 / 副图 / 选股 / 预警** 四类公式。

先把用户请求归入下面四个维度：
- **输入模式**：prompt / python / pine / strategy-description
- **公式类型**：main_chart / sub_chart / screener / alert
- **模式族**：价格惯性 / 均线趋势 / 区间突破
- **风险等级**：exact / approximate / unsupported


## 输出格式

### 执行前准备

在执行核心功能前，先读取必要的上下文：
1. 检查相关配置文件
2. 读取用户偏好设置
3. 确认依赖项可用性



返回结构化结果，包含：
- 执行状态（成功/失败）
- 关键数据（根据具体功能而定）
- 错误信息（如有）
- 下一步建议（可选）


## 默认工作流

1. 先判断用户要的是主图、副图、选股还是预警；没明说时按关键词自动推断。
2. 读取 `references/contract.md`，按输入输出 contract 组织结果。
3. 读取 `references/support-matrix.md`，确认是否命中当前已支持模式。
4. 需要确定性生成时，直接运行：
   - `python3 skills/tdx-main-formula-generator/scripts/generate_tdx_formula.py --prompt '做一个20日突破选股公式' --json`
   - `python3 skills/tdx-main-formula-generator/scripts/generate_tdx_formula.py --source-file /path/to/demo.py --mode python --json`
   - `python3 skills/tdx-main-formula-generator/scripts/generate_tdx_formula.py --source-file /path/to/demo.pine --mode pine --json`
5. 如果用户明确指定公式类型，可加：
   - `--formula-type main_chart|sub_chart|screener|alert`
6. 用 `scripts/run_smoke.py` 或 `--json` 输出检查：
   - 是否命中目标 `formula_type`
   - 是否含未来函数
   - 是否有样本保护
   - 条件公式是否错误混入绘图语句
7. 交付时默认包含：
   - 可直接粘贴的通达信公式
   - 公式类型与参数说明
   - 假设 / 近似说明
   - 风险与未支持边界
8. 如果用户反馈“编辑器报错 / 通达信不认”：
   - 先按报错句做根因定位，不要拍脑袋重写全公式
   - 修改后**必须回完整可复制版**，不要只回局部 diff
   - 首先排查兼容性高风险项：裸 `NOT X`、变量名撞内置函数（如 `TR` / `LN`）、跨标的引用、动态窗口/伪分时重置
   - 用户已经贴出报错句时，优先修正该报错对应的根因；不要一边猜一边扩写更多新变量

## 交付规则

- **不要**把主图/副图公式伪装成回测策略。
- 对无法等价实现的 Pine / Python 语义，明确写“近似”或“不支持”。
- 对选股/预警公式，默认输出条件终端（如 `XG:` / `ALERT:`），不要混入主图锚点绘制语句。
- 遇到以下情况，优先打回并说明原因，而不是硬生成：
  - 循环、数组、对象、类、复杂函数定义
  - 盘中实时 VWAP / `security()` / 多周期拉取 / DLL 调用
  - 明显未来函数或未来数据依赖
  - 用户要的是交易系统收益统计而不是公式展示/条件输出

## 通达信兼容性经验（2026-03-26 新增，2026-03-30 重要更新）

真实编辑器报错优先级，高于本地静态 validator。

以后默认遵守：
- **首版优先保守兼容子集**：固定窗口 `SUM/MA/EMA/SMA/HHV/LLV/REF/COUNT/CROSS` + `DRAWICON/DRAWTEXT`
- **少用高风险语法**：
  - 裸 `NOT X` -> 优先改写成 `NOT(X)` 或更保守的 `X=0`
  - 避免变量名撞系统函数/保留名：如 `TR`, `MA`, `STD`, `SAR`
  - 跨标的引用、动态窗口、伪分时重置，不作为首版默认输出
- **一旦用户反馈报错**：修改后直接回一份**完整可复制全版**，不要只给局部 patch

### ⚠️ 输出行语法铁律（2026-03-30 实战验证）

**标准格式：`标签名:表达式,线型,颜色;`**（线型在前，颜色在后）

```
{正确}
个股资金线:MA(C,1)/MA(REF(C,18),18)*100,LINETHICK2,COLOR00FFFF;
资金生命线:MA(FORCAST(个股资金线,20),6),LINETHICK2,COLORMAGENTA;
UB:UBV,DOTLINE,COLORRED;
ZERO:0,DOTLINE,COLORGRAY;

{错误 — 颜色在线型前，导致"未知字符串"报错}
UB:UBV,COLORRED,DOTLINE;   ← 颜色在前必报错
```

**三条铁律：**
1. **线型在前，颜色在后**：`LINETHICK2,COLOR...` 或 `DOTLINE,COLOR...`
2. **虚线用 `DOTLINE`**，不是 `LINEDOT`（后者不存在）
3. **颜色安全用法**：内置名（`COLORRED/COLORGREEN/COLORYELLOW/COLORCYAN/COLORMAGENTA/COLORGRAY`）或六位大写十六进制（`COLOR00FFFF`）；`COLORWHITE` 及任何白色写法不稳定，改用 `COLORGRAY`

## 当前支持的子集

当前脚本优先支持：
- 价格惯性 / VWAP 偏离类
- 均线趋势 / 金叉死叉类
- 区间突破 / 通道突破类
- 受限 Python 子集到上述模式的映射
- 受限 Pine 子集到上述模式的映射
- 同一状态机派生四类公式：主图 / 副图 / 选股 / 预警

详细边界见：
- `references/support-matrix.md`
- `references/contract.md`
- `references/workflow.md`
- `references/tdx-function-reference.md` ← **函数完整参考手册，生成公式前必读**
- `references/tdx-checklist.md` ← **正负面清单+创新亮点，每次生成后必过检查清单**
- `references/tdx-complex-engineering.md` ← **复杂指标工程化方法论（LIJINZ五层架构+5步工作流）**
- `references/ma-convergence-template.md` ← **均线收敛交叉模板，用于快速构建均线类公式**
- `references/tdx-best-practices.md` ← **通达信最佳实践：正负面清单与常用模式**

## 最小验证

生成后至少做一次：
```bash
python3 skills/tdx-main-formula-generator/scripts/run_smoke.py
```

如需查看结构化结果：
```bash
python3 skills/tdx-main-formula-generator/scripts/generate_tdx_formula.py \
  --prompt '生成一个5/20均线金叉副图，带买卖信号' --json
```



## 延伸阅读：Wiki 知识库

本技能配备了持续进化的知识库，详见 [wiki/index.md](wiki/index.md)。

**核心内容**：
- [Concepts](wiki/compiled/concepts/): 13 条
- [Patterns](wiki/compiled/patterns/): 12 条
- [Anti-Patterns](wiki/compiled/anti-patterns/): 10 条
- [Best-Practices](wiki/compiled/best-practices/): 12 条

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.