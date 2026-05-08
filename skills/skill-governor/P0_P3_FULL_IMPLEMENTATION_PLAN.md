# Skill Wiki + P0-P3 完整落地总工单

**创建时间**: 2026-05-05 11:35  
**目标**: 推动 skill-wiki-evolver 完整落地 + P0-P3 全部实现  
**状态**: 🚀 开始执行

---

## 📊 当前状态评估

### skill-wiki-evolver 技能状态

| 组件 | 状态 | 说明 |
|------|------|------|
| SKILL.md | ✅ 完整 | 8535 字节，文档完善 |
| scripts/evolve.py | ✅ 完整 | 20255 字节，核心逻辑完整 |
| wiki/raw/ | ❌ 空 | 无投喂资料 |
| wiki/compiled/ | ❌ 空 | 无编译知识 |
| wiki/index.md | ❌ 缺失 | 无知识索引 |
| references/ | ✅ 部分 | 有基础文档 |
| metadata.json | ✅ 存在 | 但可能不完整 |

### P0-P3 当前状态

| 阶段 | 状态 | 说明 |
|------|------|------|
| P0 类型安全 | ⚠️ 部分 | evolution.json 存在但无 Pydantic 验证 |
| P1 YAML模板 | ❌ 未开始 | 无模板系统 |
| P2 技能图谱 | ⚠️ 部分 | skill-graph-auditor 存在但不完整 |
| P3 超图时空图 | ❌ 未开始 | 无实现 |

---

## 🎯 总目标

### 技能 Wiki 知识库（skill-wiki-evolver）

1. **立即可运行**: evolve.py 脚本完整，能处理投喂请求
2. **知识积累**: wiki/raw/ 有实际内容（至少 3-5 篇投喂）
3. **编译产出**: wiki/compiled/ 有结构化知识（至少 10+ 词条）
4. **索引完整**: wiki/index.md 存在且准确
5. **六代理共享**: 所有代理可读取和投喂

### P0 类型安全基础

1. **定义 SkillMetadata 和 SkillEvolution 类型**（Pydantic）
2. **实现 EvolutionMerger 增量合并逻辑**
3. **迁移现有 evolution.json 到强类型格式**
4. **添加自动验证脚本**

### P1 YAML 模板系统

1. **设计 YAML 模板格式**
2. **创建 10+ 核心模板**
3. **实现模板实例化工具**
4. **更新 skill-creator 支持模板**

### P2 技能关系图谱

1. **定义 SkillGraph 数据结构**（Pydantic）
2. **实现依赖关系自动提取**
3. **实现 Mermaid 可视化**
4. **集成到 skill-governor**

### P3 超图与时空图

1. **定义 TaskHypergraph 数据结构**
2. **实现 SkillEvolutionGraph**
3. **实现时间轴可视化**
4. **实现跨代理传播分析**

---

## 📋 详细工单

### WIKI-001: skill-wiki-evolver 技能完整落地

**目标**: 让 skill-wiki-evolver 技能真正可运行、有知识积累

#### WIKI-001.1: 健康检查与修复
- [ ] 运行 `python3 scripts/evolve.py --skill skill-wiki-evolver --health-check`
- [ ] 修复发现的问题
- [ ] 补充缺失的 wiki/index.md

#### WIKI-001.2: 首次知识投喂
- [ ] 投喂 Hyper-Extract 文章到 skill-wiki-evolver 知识库
- [ ] 投喂 DeepSeek 工具调用文章到 tool-call-repair 知识库
- [ ] 编译并缝合到对应 SKILL.md

#### WIKI-001.3: 建立投喂 SOP
- [ ] 创建 `wiki/投喂SOP.md`
- [ ] 记录投喂流程和注意事项
- [ ] 建立知识积累节奏（每周 2-3 篇）

#### WIKI-001.4: 六代理共享验证
- [ ] 验证所有代理可读取 skill-wiki-evolver 的 wiki
- [ ] 测试从其他代理投喂知识
- [ ] 记录共享机制是否正常

**预计时间**: 2 小时  
**优先级**: P0

---

### P0-001: 引入 Pydantic 类型验证

**目标**: 定义强类型的技能元数据和进化记录结构

#### P0-001.1: 创建类型定义模块
```python
# scripts/types/skill_types.py
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class SkillMetadata(BaseModel):
    """技能元数据（强类型）"""
    name: str = Field(..., min_length=1, max_length=100)
    description: str = Field(..., min_length=10, max_length=500)
    version: str = Field(default="1.0.0")
    tags: List[str] = Field(default_factory=list, max_items=10)
    license: str = Field(default="MIT")
    input_schema: Dict[str, Any] = Field(default_factory=dict)
    output_schema: Dict[str, Any] = Field(default_factory=dict)
    dependencies: List[str] = Field(default_factory=list)
    triggers: List[str] = Field(default_factory=list)

class SkillEvolution(BaseModel):
    """技能进化记录（强类型）"""
    last_updated: datetime
    preferences: List[str] = Field(default_factory=list, max_length=50)
    fixes: List[str] = Field(default_factory=list, max_length=50)
    custom_prompts: str = Field(default="", max_length=500)
    
    def merge(self, new_evolution: 'SkillEvolution'):
        """增量合并，自动去重"""
        self.preferences = list(set(self.preferences + new_evolution.preferences))
        self.fixes = list(set(self.fixes + new_evolution.fixes))
        self.last_updated = datetime.now()
```

#### P0-001.2: 创建 EvolutionMerger 类
```python
# scripts/evolution_merger.py
class EvolutionMerger:
    """进化记录合并器"""
    
    @staticmethod
    def merge_lists(old: List[str], new: List[str]) -> List[str]:
        """合并列表，自动去重"""
        return list(set(old + new))
    
    @staticmethod
    def merge_evolution(old: SkillEvolution, new: SkillEvolution) -> SkillEvolution:
        """合并进化记录"""
        return SkillEvolution(
            last_updated=datetime.now(),
            preferences=EvolutionMerger.merge_lists(old.preferences, new.preferences),
            fixes=EvolutionMerger.merge_lists(old.fixes, new.fixes),
            custom_prompts=new.custom_prompts or old.custom_prompts
        )
```

#### P0-001.3: 迁移现有 evolution.json
- [ ] 扫描所有技能的 evolution.json
- [ ] 转换为 SkillEvolution 格式
- [ ] 备份原始文件
- [ ] 验证迁移后格式正确

#### P0-001.4: 添加验证脚本
```bash
# scripts/validate_all_evolutions.py
# 验证所有 evolution.json 格式正确
```

**预计时间**: 4 小时  
**优先级**: P0

---

### P0-002: 实现增量合并逻辑

**目标**: 改进 merge_evolution.py，支持自动去重

#### P0-002.1: 重写 merge_evolution.py
```python
# scripts/merge_evolution.py (改进版)
import json
from pathlib import Path
from datetime import datetime
from types.skill_types import SkillEvolution, EvolutionMerger

def merge_evolution(skill_path: str, new_data: dict) -> dict:
    """增量合并进化记录"""
    skill_path = Path(skill_path)
    evolution_file = skill_path / "evolution.json"
    
    # 读取旧数据
    if evolution_file.exists():
        with open(evolution_file) as f:
            old_dict = json.load(f)
        old_evolution = SkillEvolution(**old_dict)
    else:
        old_evolution = SkillEvolution(last_updated=datetime.now())
    
    # 转换为新格式
    new_evolution = SkillEvolution(
        last_updated=datetime.now(),
        preferences=new_data.get('preferences', []),
        fixes=new_data.get('fixes', []),
        custom_prompts=new_data.get('custom_prompts', '')
    )
    
    # 增量合并
    merged = EvolutionMerger.merge_evolution(old_evolution, new_evolution)
    
    # 保存
    with open(evolution_file, 'w') as f:
        json.dump(merged.model_dump(), f, indent=2, ensure_ascii=False, default=str)
    
    return merged.model_dump()
```

#### P0-002.2: 测试增量合并
- [ ] 测试新增 preference 不重复
- [ ] 测试新增 fix 不重复
- [ ] 测试 custom_prompts 覆盖逻辑
- [ ] 验证幂等性

**预计时间**: 2 小时  
**优先级**: P0

---

### P1-001: YAML 模板系统设计

**目标**: 设计技能模板格式，创建 10+ 核心模板

#### P1-001.1: 设计 YAML 模板格式
```yaml
# templates/skill-template.yaml
language: [zh, en]
name: skill-name
type: skill
tags: [tag1, tag2]

description:
  zh: '技能中文描述'
  en: 'Skill English description'

input:
  fields:
    - name: param1
      type: str
      required: true
      description: '参数1描述'
    - name: param2
      type: int
      required: false
      default: 10
      description: '参数2描述'

output:
  fields:
    - name: result
      type: str
      description: '返回值描述'

triggers:
  - '触发词1'
  - '触发词2'

dependencies:
  - 'other-skill-name'

guideline:
  best_practices:
    - '最佳实践1'
    - '最佳实践2'
  pitfalls:
    - '避坑点1'
```

#### P1-001.2: 创建核心模板

| 模板名 | 用途 | 优先级 |
|--------|------|--------|
| web-search | 网页搜索技能 | P0 |
| data-analysis | 数据分析技能 | P0 |
| document-generation | 文档生成技能 | P0 |
| code-review | 代码审查技能 | P1 |
| knowledge-base | 知识库管理技能 | P1 |
| api-integration | API 集成技能 | P1 |
| monitoring | 监控告警技能 | P2 |
| automation | 自动化任务技能 | P2 |
| reporting | 报告生成技能 | P2 |
| collaboration | 协作工具技能 | P3 |

#### P1-001.3: 实现模板实例化工具
```python
# scripts/instantiate_template.py
import yaml
from pathlib import Path
from datetime import datetime

def instantiate_template(template_name: str, skill_name: str, output_dir: Path):
    """从模板实例化新技能"""
    template_path = Path(__file__).parent.parent / "templates" / f"{template_name}.yaml"
    
    with open(template_path) as f:
        template = yaml.safe_load(f)
    
    # 生成 SKILL.md
    skill_md = f"# {skill_name}\n\n"
    skill_md += f"## 描述\n{template['description']['zh']}\n\n"
    # ... 更多字段
    
    # 生成 evolution.json
    evolution = {
        "last_updated": datetime.now().isoformat(),
        "preferences": [],
        "fixes": [],
        "custom_prompts": ""
    }
    
    # 保存
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "SKILL.md").write_text(skill_md)
    (output_dir / "evolution.json").write_text(json.dumps(evolution, indent=2))
    
    return True
```

**预计时间**: 8 小时  
**优先级**: P1

---

### P2-001: 技能关系图谱

**目标**: 可视化技能间的调用关系和依赖关系

#### P2-001.1: 定义 SkillGraph 数据结构
```python
# scripts/types/graph_types.py
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime

class SkillNode(BaseModel):
    """技能节点"""
    skill_id: str
    name: str
    type: str  # "core" | "extension" | "experimental"
    status: str  # "active" | "deprecated" | "archived"

class SkillEdge(BaseModel):
    """技能关系边"""
    from_skill: str
    to_skill: str
    relation_type: str  # "depends_on" | "calls" | "extends" | "shares_data_with"
    description: Optional[str] = None

class SkillGraph(BaseModel):
    """技能关系图谱"""
    nodes: List[SkillNode] = Field(default_factory=list)
    edges: List[SkillEdge] = Field(default_factory=list)
    last_updated: datetime = Field(default_factory=datetime.now)
    
    def add_node(self, skill_id: str, name: str, skill_type: str = "extension"):
        """添加节点"""
        if not any(n.skill_id == skill_id for n in self.nodes):
            self.nodes.append(SkillNode(
                skill_id=skill_id,
                name=name,
                type=skill_type,
                status="active"
            ))
    
    def add_edge(self, from_skill: str, to_skill: str, relation_type: str):
        """添加边"""
        self.edges.append(SkillEdge(
            from_skill=from_skill,
            to_skill=to_skill,
            relation_type=relation_type
        ))
```

#### P2-001.2: 实现依赖关系自动提取
```python
# scripts/extract_dependencies.py
import re
from pathlib import Path

def extract_dependencies(skill_path: Path) -> List[str]:
    """从 SKILL.md 和脚本中提取依赖"""
    dependencies = set()
    
    # 读取 SKILL.md
    skill_md = skill_path / "SKILL.md"
    if skill_md.exists():
        content = skill_md.read_text()
        # 提取 dependencies 列表
        deps = re.findall(r'dependencies:\s*\n((?:\s*-\s*.+\n)+)', content)
        for dep_list in deps:
            deps = re.findall(r'-\s*(.+)', dep_list)
            dependencies.update(deps)
    
    # 扫描脚本中的 skill 调用
    scripts_dir = skill_path / "scripts"
    if scripts_dir.exists():
        for script in scripts_dir.rglob("*.py"):
            content = script.read_text()
            # 提取 skill 调用
            skill_calls = re.findall(r'skill[_-](\w+)', content)
            dependencies.update(skill_calls)
    
    return list(dependencies)
```

#### P2-001.3: 实现 Mermaid 可视化
```python
# scripts/visualize_graph.py
def to_mermaid(graph: SkillGraph) -> str:
    """生成 Mermaid 图"""
    mermaid = "```mermaid\ngraph TD\n"
    
    # 添加节点
    for node in graph.nodes:
        shape = "([ ])" if node.type == "core" else "( )"
        mermaid += f"    {node.skill_id}{shape} \"{node.name}\"\n"
    
    # 添加边
    for edge in graph.edges:
        arrow = "-->" if edge.relation_type == "calls" else "-.->"
        mermaid += f"    {edge.from_skill} {arrow} {edge.to_skill}\n"
    
    mermaid += "```\n"
    return mermaid
```

**预计时间**: 8 小时  
**优先级**: P2

---

### P3-001: 超图与时空图

**目标**: 表达复杂任务关系和技能演化历史

#### P3-001.1: 定义 TaskHypergraph
```python
# scripts/types/hypergraph_types.py
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime

class Hyperedge(BaseModel):
    """超边（多个技能协同）"""
    edge_id: str
    skills: List[str]  # 参与的技能列表
    relation_type: str  # "parallel" | "sequential" | "conditional"
    description: str
    success_rate: float = Field(default=0.0)

class TaskHypergraph(BaseModel):
    """任务超图"""
    task_id: str
    task_name: str
    hyperedges: List[Hyperedge] = Field(default_factory=list)
    
    def add_hyperedge(self, skills: List[str], relation_type: str, description: str):
        """添加超边"""
        edge_id = f"he_{len(self.hyperedges) + 1}"
        self.hyperedges.append(Hyperedge(
            edge_id=edge_id,
            skills=skills,
            relation_type=relation_type,
            description=description
        ))
```

#### P3-001.2: 定义 SkillEvolutionGraph
```python
class EvolutionEvent(BaseModel):
    """进化事件"""
    timestamp: datetime
    event_type: str  # "created" | "updated" | "shared" | "deprecated"
    agent_id: str
    description: str

class SkillEvolutionGraph(BaseModel):
    """技能进化时空图"""
    skill_id: str
    timeline: List[EvolutionEvent] = Field(default_factory=list)
    spatial_distribution: Dict[str, int] = Field(default_factory=dict)  # agent_id -> usage_count
    
    def add_event(self, event_type: str, agent_id: str, description: str):
        """添加进化事件"""
        self.timeline.append(EvolutionEvent(
            timestamp=datetime.now(),
            event_type=event_type,
            agent_id=agent_id,
            description=description
        ))
```

**预计时间**: 12 小时  
**优先级**: P3

---

## 🚀 执行计划

### 立即执行（今天）

#### Phase 1: skill-wiki-evolver 技能完整落地

| 时间 | 任务 | 产出 |
|------|------|------|
| 30 分钟 | 健康检查 | 问题清单 |
| 30 分钟 | 首次投喂 | 3 篇投喂 |
| 30 分钟 | 编译缝合 | 10+ 词条 |
| 30 分钟 | 六代理验证 | 共享正常 |

#### Phase 2: P0 类型安全

| 时间 | 任务 | 产出 |
|------|------|------|
| 2 小时 | 创建类型定义 | types/skill_types.py |
| 1 小时 | 创建 EvolutionMerger | evolution_merger.py |
| 1 小时 | 迁移验证 | 所有 evolution.json 验证通过 |

### 本周执行

#### Phase 3: P1 YAML 模板

| 时间 | 任务 | 产出 |
|------|------|------|
| 4 小时 | 模板格式设计 | templates/skill-template.yaml |
| 4 小时 | 创建 5 个核心模板 | web-search, data-analysis, document-generation, code-review, knowledge-base |

### 本月执行

#### Phase 4: P2 技能图谱

| 时间 | 任务 | 产出 |
|------|------|------|
| 4 小时 | SkillGraph 类型定义 | types/graph_types.py |
| 4 小时 | 依赖提取 | extract_dependencies.py |
| 4 小时 | Mermaid 可视化 | visualize_graph.py |

#### Phase 5: P3 超图时空图

| 时间 | 任务 | 产出 |
|------|------|------|
| 6 小时 | TaskHypergraph | types/hypergraph_types.py |
| 6 小时 | SkillEvolutionGraph | 时间轴可视化 |

---

## 📊 验收标准

### skill-wiki-evolver 技能

- [ ] `python3 scripts/evolve.py --skill skill-wiki-evolver --health-check` 通过
- [ ] wiki/raw/ 至少有 5 篇投喂资料
- [ ] wiki/compiled/ 至少有 20 个词条
- [ ] wiki/index.md 完整且准确
- [ ] 所有 6 个代理可读取和投喂

### P0 类型安全

- [ ] types/skill_types.py 完整定义
- [ ] 所有 evolution.json 通过 Pydantic 验证
- [ ] EvolutionMerger.merge_evolution() 正确去重

### P1 YAML 模板

- [ ] templates/ 目录存在
- [ ] 至少 10 个模板文件
- [ ] instantiate_template.py 可用

### P2 技能图谱

- [ ] types/graph_types.py 完整定义
- [ ] 自动提取所有技能依赖
- [ ] 生成 Mermaid 图

### P3 超图时空图

- [ ] types/hypergraph_types.py 完整定义
- [ ] SkillEvolutionGraph 可追踪演化历史
- [ ] 时间轴可视化输出

---

## 🎯 成功指标

### 知识积累

| 指标 | 第 1 周 | 第 4 周 | 第 12 周 |
|------|---------|---------|----------|
| wiki/raw/ 文件数 | 5 | 20 | 60 |
| wiki/compiled/ 词条数 | 20 | 80 | 240 |
| 技能进化次数 | 10 | 40 | 120 |

### 类型安全

| 指标 | 目标 |
|------|------|
| evolution.json 验证通过率 | 100% |
| 增量合并去重准确率 | 100% |
| 格式错误导致的故障 | 0 |

### 模板系统

| 指标 | 目标 |
|------|------|
| 模板数量 | 10+ |
| 新技能创建时间减少 | 50% |
| 模板使用率 | >80% |

---

## 🔧 维护计划

### 每日

- 运行 tool-call-quality 监控（每小时）
- 记录 Trajectory 日志

### 每周

- skill-wiki-evolver 健康检查
- 投喂 2-3 篇新知识
- 编译并缝合到 SKILL.md

### 每月

- Pydantic 类型验证全量检查
- 模板系统评审
- 技能图谱更新
- 进化历史分析

---

**创建者**: general-agent  
**审核者**: 石头哥  
**状态**: 🚀 执行中  
**下次更新**: 完成 WIKI-001 后
