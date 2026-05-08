# Governor 工程纪律补丁（借鉴 Superpowers）

> 日期：2026-04-16
> 定位：不是照搬 Superpowers，而是把其最值钱的工程纪律抽象成 Governor 可执行护栏。

## 一、目标

把复杂任务从“AI 会做”升级为“AI 按工程流程做”。

核心不是增加更多技能，而是增加 **门禁、颗粒度、验收、验证、收口** 五类纪律。

---

## 二、适用范围

当任务满足任一条件时，Governor 应启用本补丁：
- 多技能任务
- 需要结构化交付
- 预计 >5 个工具调用
- 需要验证/审查/复盘
- 长任务、代码任务、复杂文档任务、调研任务

---

## 三、七条工程纪律

### 1. Plan Gate（先计划再执行）
复杂任务若没有：
- goal
- success_criteria
- failure_conditions
- recommended_path

则不进入执行。

### 2. Task Slice Discipline（小颗粒任务切片）
复杂任务必须拆成小检查点。
建议粒度：2–5 分钟可完成的子步。

### 3. Verification Before Completion（先验收再宣称完成）
完成 ≠ 说完成。
至少验证：
- 目标是否完成
- 证据是否存在
- 交付是否可打开/可运行/可读

### 4. Fault Classification Before Fix（先归因再修）
禁止一上来盲改。
优先区分：
- skill_fault
- routing_fault
- tool_fault
- delivery_fault
- requirement_ambiguity

### 5. Progress Visibility（进度可见）
超过 15 秒、多步、外部写入或技术路径切换时，必须给用户进度反馈。

### 6. Two-Stage Acceptance（两阶段验收）
对复杂任务，区分：
- 执行通过
- 交付通过

代码能跑 != 任务闭环。
文档写完 != 用户可用。

### 7. Stop Hook（退出前收口）
退出前必须检查：
- success_criteria 是否满足
- deliverable 是否送达
- 是否需要进入 Reflect / Evolve

---

## 四、对 Governor 的具体补丁建议

### 对 Meta-Gate 的补丁
新增判定：
- 若任务复杂且无 plan → 强制 algorithmic
- 若任务高风险且无验证路径 → 强制 guarded

### 对 Route Task 的补丁
route 输出中补充：
- checkpoints
- verification_steps
- acceptance_levels

### 对 Ledger 的补丁
每条复杂任务建议补记录：
- planned: true/false
- verified: true/false
- delivered: true/false
- phase_count

### 对 Reflect 的补丁
reflect 不只看成败，还应看：
- 是否跳过计划
- 是否跳过验证
- 是否跳过收口
- 是否提前宣称完成

### 对 Evolve 的补丁
自动写回时优先沉淀：
- 稳定成功流程
- 高频失败模式
- 用户明确纠偏点

---

## 五、不要照搬的部分

以下部分不建议照搬 Superpowers：
- 编程中心主义
- 技能数量崇拜
- 对所有任务强行 TDD 化

Governor 应做的是：
**把“工程纪律”泛化到代码、调研、文档、长任务。**

---

## 六、最终原则

Superpowers 最值得借鉴的，不是它有多少技能，而是它敢于把“先想、再做、先验、再交付”变成硬护栏。

Governor 的工程纪律补丁，应该做同样的事：

**不是让系统更复杂，而是让系统更不容易乱来。**
