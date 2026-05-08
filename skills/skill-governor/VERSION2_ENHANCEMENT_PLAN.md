# Skill-Governor 版本 2 完善方案

**日期**：2026-04-21  
**基于**：版本 2（45 个脚本）  
**原则**：立足 OpenClaw 功能 + 自知原则 + GitHub 最佳实践

---

## 一、GitHub 调研核心发现

### 1.1 AI Agent 编排框架（Top 10）

| 框架 | Stars | 核心能力 | 可借鉴点 |
|------|-------|---------|---------|
| **LangGraph** | 15k+ | 图编排、状态管理 | 状态机设计、图可视化 |
| **CrewAI** | 20k+ | 角色编排、协作原语 | 角色分工、任务委托 |
| **AutoGen** | 30k+ | 多代理对话、代码执行 | 对话模式、验收机制 |
| **AgentScope** | 5k+ | 可视化、多模态 | 可视化仪表盘、语音代理 |
| **OmAgent** | 3k+ | 图工作流、多模态 | 工作流引擎、上下文推理 |

**关键洞察**：
1. **图编排是主流**：LangGraph、OmAgent 都用图表示工作流
2. **角色分工是核心**：CrewAI 的角色编排模式被广泛采用
3. **可视化是刚需**：AgentScope 的可视化能力是差异化优势

### 1.2 成本优化工具（Top 5）

| 工具 | 核心能力 | 可借鉴点 |
|------|---------|---------|
| **LiteLLM** | 统一 API、成本追踪 | 模型路由、成本计算 |
| **PromptLayer** | Prompt 管理、成本监控 | Prompt 版本管理 |
| **Helicone** | 可观测性、成本分析 | 成本仪表盘 |
| **TokenCrush** | Token 压缩（30-90%） | 压缩算法 |
| **Tokuin** | Token 估算、成本控制 | CLI 工具设计 |

**关键洞察**：
1. **Token 压缩可达 30-90%**：TokenCrush 实测数据
2. **成本追踪是基础**：LiteLLM、Helicone 都有完整的成本追踪
3. **Prompt 管理是关键**：PromptLayer 的 Prompt 版本管理值得借鉴

### 1.3 监控诊断工具（Top 3）

| 工具 | 核心能力 | 可借鉴点 |
|------|---------|---------|
| **LangSmith** | 全链路追踪、调试 | 追踪可视化、调试工具 |
| **Weights & Biases** | 实验追踪、可视化 | 实验管理、对比分析 |
| **MLflow** | 模型管理、实验追踪 | 模型版本管理 |

**关键洞察**：
1. **全链路追踪是刚需**：LangSmith 的追踪能力是行业标准
2. **实验管理是核心**：W&B 的实验对比分析值得借鉴
3. **可视化是关键**：所有工具都强调可视化

---

## 二、OpenClaw 自知审计

### 2.1 已有能力（OpenClaw 内置）

| 能力 | 位置 | 状态 |
|------|------|------|
| **长任务技能** | `workspace-general-agent/skills/long-task-skill/` | ✅ 可用 |
| **Deputy 协调层** | OpenClaw 内核 | ✅ 可用 |
| **Trajectory Logger** | `/root/.openclaw/shared-python/trajectory_logger.py` | ✅ 可用 |
| **Auto-Dream v2** | 内置记忆系统 | ✅ 可用 |
| **P0-P4 记忆工作流** | AGENTS.md | ✅ 可用 |
| **Model Governor** | `workspace-general-agent/skills/openclaw-model-governor/` | ✅ 可用 |

### 2.2 已安装技能（可复用）

| 技能 | 路径 | 可复用能力 |
|------|------|-----------|
| **agent-evolution-ledger** | `/root/.openclaw/skills/agent-evolution-ledger/` | 进化记录、知识写回 |
| **baoyu-image-gen** | `/root/.openclaw/skills/baoyu-image-gen/` | 图片生成 |
| **memory-optimizer** | `/root/.openclaw/skills/memory-optimizer/` | 记忆压缩 |
| **moonkite-maliang** | `/root/.openclaw/skills/moonkite-maliang/` | Prompt 生成 |
| **ima-skill** | `/root/.openclaw/skills/ima-skill/` | 跨平台调度 |

### 2.3 系统集成（已打通）

| 系统 | 状态 | 可用能力 |
|------|------|---------|
| **Feishu** | ✅ 已集成 | 文档创建、任务管理、日历同步 |
| **Dinox** | ✅ 已集成 | 知识库管理 |
| **Context7** | ✅ 已集成 | 文档查询 |
| **Model Gateway** | ✅ 已集成 | 模型路由 |

### 2.4 边界识别（不重复造轮子）

| 能力 | 已有方案 | 是否需要重复 |
|------|---------|-------------|
| 任务队列调度 | 长任务技能 | ❌ 不需要 |
| 子代理管理 | Deputy 协调层 | ❌ 不需要 |
| 执行轨迹记录 | Trajectory Logger | ❌ 不需要 |
| 记忆压缩 | Auto-Dream v2 + memory-optimizer | ❌ 不需要 |
| 模型切换 | Model Governor | ❌ 不需要 |
| 知识写回 | agent-evolution-ledger | ❌ 不需要 |

---

## 三、版本 2 完善计划（基于调研 + 自知）

### 3.1 核心缺失能力（需补充）

#### 缺失 1：图编排引擎（借鉴 LangGraph）

**现状**：当前只有线性编排（meta_gate → decompose → optimize → orchestrate）  
**问题**：无法处理复杂依赖、并行执行、条件分支  
**方案**：
- 新增 `core/graph_engine.py`：图编排引擎
- 支持 DAG（有向无环图）
- 支持并行执行
- 支持条件分支

**示例**：
```python
# 定义任务图
graph = TaskGraph()
graph.add_node("task1", func=task1_fn)
graph.add_node("task2", func=task2_fn, depends_on=["task1"])
graph.add_node("task3", func=task3_fn, depends_on=["task1"])
graph.add_node("task4", func=task4_fn, depends_on=["task2", "task3"])

# 执行
result = graph.execute()
```

#### 缺失 2：成本追踪仪表盘（借鉴 Helicone）

**现状**：只有成本优化（optimize_cost.py），无成本追踪  
**问题**：无法实时查看成本、无法对比优化效果  
**方案**：
- 新增 `visualization/cost_dashboard.py`：成本仪表盘
- 实时显示成本
- 对比优化前后
- 导出成本报告

**示例**：
```bash
# 启动成本仪表盘
python3 scripts/visualization/cost_dashboard.py --port 8080

# 查看成本报告
python3 scripts/visualization/cost_dashboard.py --report --output cost_report.html
```

#### 缺失 3：Prompt 版本管理（借鉴 PromptLayer）

**现状**：无 Prompt 管理能力  
**问题**：Prompt 变更无追踪、无回滚  
**方案**：
- 新增 `quality/prompt_manager.py`：Prompt 版本管理
- Prompt 版本快照
- Prompt 对比
- Prompt 回滚

**示例**：
```bash
# 保存 Prompt 版本
python3 scripts/quality/prompt_manager.py save --name "task_decompose_v1" --prompt "..."

# 对比 Prompt
python3 scripts/quality/prompt_manager.py diff --v1 task_decompose_v1 --v2 task_decompose_v2

# 回滚 Prompt
python3 scripts/quality/prompt_manager.py rollback --name task_decompose --to v1
```

#### 缺失 4：全链路追踪（借鉴 LangSmith）

**现状**：只有 Trajectory Logger，无可视化追踪  
**问题**：调试困难、无法定位瓶颈  
**方案**：
- 新增 `runtime/monitoring/trace_viewer.py`：追踪可视化
- 全链路追踪
- 性能瓶颈识别
- 调试工具

**示例**：
```bash
# 启动追踪查看器
python3 scripts/runtime/monitoring/trace_viewer.py --port 8081

# 查看指定任务的追踪
python3 scripts/runtime/monitoring/trace_viewer.py --task-id task_001 --output trace.html
```

#### 缺失 5：实验管理（借鉴 W&B）

**现状**：无实验管理能力  
**问题**：无法对比不同策略、无法追踪实验结果  
**方案**：
- 新增 `quality/experiment_manager.py`：实验管理
- 实验记录
- 实验对比
- 实验报告

**示例**：
```bash
# 创建实验
python3 scripts/quality/experiment_manager.py create --name "token_compression_test"

# 记录实验结果
python3 scripts/quality/experiment_manager.py log --experiment token_compression_test --metric token_reduction --value 0.6

# 对比实验
python3 scripts/quality/experiment_manager.py compare --experiments exp1,exp2,exp3
```

---

### 3.2 完善后的目录结构（50 个脚本）

```
skill-governor/
├── scripts/
│   ├── core/                           # 核心功能（7 个，+1）
│   │   ├── meta_gate.py
│   │   ├── decompose_task.py
│   │   ├── orchestrate_execution.py
│   │   ├── compress_context.py
│   │   ├── optimize_cost.py
│   │   ├── manage_state.py
│   │   └── graph_engine.py             # 新增：图编排引擎
│   ├── lifecycle/                      # 任务生命周期（4 个）
│   ├── runtime/                        # 运行时治理（11 个，+1）
│   │   ├── monitoring/
│   │   │   ├── runtime_shim.py
│   │   │   ├── event_bridge.py
│   │   │   ├── shadow_metrics.py
│   │   │   ├── shadow_mode.py
│   │   │   └── trace_viewer.py         # 新增：追踪可视化
│   │   ├── optimization/
│   │   └── diagnostics/
│   ├── quality/                        # 质量保证（11 个，+2）
│   │   ├── testing/
│   │   ├── rules/
│   │   ├── prompt_manager.py           # 新增：Prompt 版本管理
│   │   └── experiment_manager.py       # 新增：实验管理
│   ├── integration/                    # 系统集成（8 个）
│   ├── evolution/                      # 进化学习（3 个）
│   ├── visualization/                  # 可视化监控（3 个，+1）
│   │   ├── dashboard.py
│   │   ├── three_dim_metrics.py
│   │   └── cost_dashboard.py           # 新增：成本仪表盘
│   ├── utils/                          # 辅助工具（2 个）
│   └── governor.py                     # 主入口（1 个）
```

**总计**：50 个脚本（45 + 5 个新增）

---

### 3.3 与 OpenClaw 生态的集成

#### 集成 1：复用 memory-optimizer

**方案**：`core/compress_context.py` 调用 `memory-optimizer` 技能

```python
# core/compress_context.py
import subprocess

def compress_checkpoint(checkpoint_data: dict) -> dict:
    # 调用 memory-optimizer
    result = subprocess.run([
        "python3", "/root/.openclaw/skills/memory-optimizer/compress.py",
        "--input", json.dumps(checkpoint_data)
    ], capture_output=True, text=True)
    
    return json.loads(result.stdout)
```

#### 集成 2：复用 agent-evolution-ledger

**方案**：`evolution/evolution_writeback.py` 调用 `agent-evolution-ledger`

```python
# evolution/evolution_writeback.py
import subprocess

def writeback_learnings(learnings: dict):
    # 调用 agent-evolution-ledger
    subprocess.run([
        "python3", "/root/.openclaw/skills/agent-evolution-ledger/writeback.py",
        "--learnings", json.dumps(learnings)
    ])
```

#### 集成 3：复用 Model Governor

**方案**：`core/optimize_cost.py` 调用 `openclaw-model-governor`

```python
# core/optimize_cost.py
import subprocess

def switch_model(model_name: str):
    # 调用 Model Governor
    subprocess.run([
        "python3", "/root/.openclaw/workspace-general-agent/skills/openclaw-model-governor/model_governor.py",
        "switch", "--model", model_name
    ])
```

---

### 3.4 执行计划（分 3 个阶段）

#### 阶段 1：补充核心缺失（1 周）

- [ ] 新增 `core/graph_engine.py`（图编排引擎）
- [ ] 新增 `visualization/cost_dashboard.py`（成本仪表盘）
- [ ] 新增 `runtime/monitoring/trace_viewer.py`（追踪可视化）
- [ ] 测试 3 个新脚本

#### 阶段 2：补充质量保证（1 周）

- [ ] 新增 `quality/prompt_manager.py`（Prompt 版本管理）
- [ ] 新增 `quality/experiment_manager.py`（实验管理）
- [ ] 测试 2 个新脚本

#### 阶段 3：集成 OpenClaw 生态（1 周）

- [ ] 集成 memory-optimizer
- [ ] 集成 agent-evolution-ledger
- [ ] 集成 Model Governor
- [ ] 全面测试

---

## 四、预期效果（完善后）

| 指标 | 版本 2（当前） | 版本 2（完善后） | 改善 |
|------|--------------|----------------|------|
| 脚本数量 | 45 | 50 | +5 |
| 图编排 | ❌ 无 | ✅ 有 | 新增 |
| 成本追踪 | ❌ 无 | ✅ 有 | 新增 |
| Prompt 管理 | ❌ 无 | ✅ 有 | 新增 |
| 全链路追踪 | ❌ 无 | ✅ 有 | 新增 |
| 实验管理 | ❌ 无 | ✅ 有 | 新增 |
| OpenClaw 集成 | 部分 | 完整 | ✅ |

---

## 五、立即可执行的第一步

### 5.1 创建图编排引擎（最高优先级）

**原因**：图编排是所有高级功能的基础

**执行**：
```bash
cd /root/.openclaw/workspace-tech-explorer-agent/skills/skill-governor/scripts
python3 -c "
import json

# 创建图编排引擎脚本
graph_engine_code = '''#!/usr/bin/env python3
\"\"\"
Graph Engine: 图编排引擎
职责: 支持 DAG、并行执行、条件分支
\"\"\"

import sys
import json
from typing import Dict, List, Callable, Any
from collections import defaultdict, deque

class TaskNode:
    def __init__(self, node_id: str, func: Callable, depends_on: List[str] = None):
        self.node_id = node_id
        self.func = func
        self.depends_on = depends_on or []
        self.result = None
        self.status = 'pending'  # pending/running/completed/failed

class TaskGraph:
    def __init__(self):
        self.nodes: Dict[str, TaskNode] = {}
        self.adjacency: Dict[str, List[str]] = defaultdict(list)
    
    def add_node(self, node_id: str, func: Callable, depends_on: List[str] = None):
        node = TaskNode(node_id, func, depends_on)
        self.nodes[node_id] = node
        
        if depends_on:
            for dep in depends_on:
                self.adjacency[dep].append(node_id)
    
    def topological_sort(self) -> List[str]:
        \"\"\"拓扑排序\"\"\"
        in_degree = {node_id: len(node.depends_on) for node_id, node in self.nodes.items()}
        queue = deque([node_id for node_id, degree in in_degree.items() if degree == 0])
        result = []
        
        while queue:
            node_id = queue.popleft()
            result.append(node_id)
            
            for neighbor in self.adjacency[node_id]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        if len(result) != len(self.nodes):
            raise ValueError(\"Graph has cycle\")
        
        return result
    
    def execute(self, parallel: bool = False) -> Dict[str, Any]:
        \"\"\"执行任务图\"\"\"
        execution_order = self.topological_sort()
        results = {}
        
        for node_id in execution_order:
            node = self.nodes[node_id]
            
            # 检查依赖是否完成
            for dep in node.depends_on:
                if self.nodes[dep].status != 'completed':
                    raise RuntimeError(f\"Dependency {dep} not completed\")
            
            # 执行节点
            try:
                node.status = 'running'
                node.result = node.func()
                node.status = 'completed'
                results[node_id] = node.result
            except Exception as e:
                node.status = 'failed'
                results[node_id] = {\"error\": str(e)}
        
        return results

def main():
    # 示例：创建简单任务图
    graph = TaskGraph()
    
    graph.add_node(\"task1\", lambda: {\"result\": \"task1 done\"})
    graph.add_node(\"task2\", lambda: {\"result\": \"task2 done\"}, depends_on=[\"task1\"])
    graph.add_node(\"task3\", lambda: {\"result\": \"task3 done\"}, depends_on=[\"task1\"])
    graph.add_node(\"task4\", lambda: {\"result\": \"task4 done\"}, depends_on=[\"task2\", \"task3\"])
    
    results = graph.execute()
    print(json.dumps(results, indent=2))

if __name__ == '__main__':
    main()
'''

with open('core/graph_engine.py', 'w') as f:
    f.write(graph_engine_code)

print('✅ 图编排引擎创建完成')
"
```

---

**准备开始执行完善计划，请确认！**
