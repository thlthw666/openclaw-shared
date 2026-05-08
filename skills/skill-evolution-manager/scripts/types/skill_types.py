#!/usr/bin/env python3
"""
Skill Types - Pydantic 类型定义
用于技能元数据和进化记录的强类型验证
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class SkillStatus(str, Enum):
    """技能状态枚举"""
    ACTIVE = "active"
    DEPRECATED = "deprecated"
    ARCHIVED = "archived"


class SkillType(str, Enum):
    """技能类型枚举"""
    CORE = "core"
    EXTENSION = "extension"
    EXPERIMENTAL = "experimental"


class SkillMetadata(BaseModel):
    """技能元数据（强类型）"""
    name: str = Field(..., min_length=1, max_length=100, description="技能名称")
    description: str = Field(..., min_length=10, max_length=500, description="技能描述")
    version: str = Field(default="1.0.0", description="版本号")
    tags: List[str] = Field(default_factory=list, max_length=20, description="标签列表")
    license: str = Field(default="MIT", description="许可证")
    
    # 输入输出定义
    input_schema: Dict[str, Any] = Field(default_factory=dict, description="输入 schema")
    output_schema: Dict[str, Any] = Field(default_factory=dict, description="输出 schema")
    
    # 依赖关系
    dependencies: List[str] = Field(default_factory=list, max_length=50, description="依赖的技能列表")
    
    # 触发条件
    triggers: List[str] = Field(default_factory=list, max_length=20, description="触发词列表")
    
    # 元数据
    status: SkillStatus = Field(default=SkillStatus.ACTIVE, description="技能状态")
    skill_type: SkillType = Field(default=SkillType.EXTENSION, description="技能类型")
    created_at: Optional[datetime] = Field(default=None, description="创建时间")
    updated_at: Optional[datetime] = Field(default=None, description="更新时间")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "example-skill",
                "description": "这是一个示例技能，用于演示强类型定义",
                "version": "1.0.0",
                "tags": ["example", "demo"],
                "license": "MIT",
                "input_schema": {"type": "object", "properties": {"input": {"type": "string"}}},
                "output_schema": {"type": "object", "properties": {"output": {"type": "string"}}},
                "dependencies": [],
                "triggers": ["example", "示例"],
                "status": "active",
                "skill_type": "extension"
            }
        }
    }


class SkillEvolution(BaseModel):
    """技能进化记录（强类型）"""
    last_updated: datetime = Field(default_factory=datetime.now, description="最后更新时间")
    preferences: List[str] = Field(default_factory=list, max_length=50, description="用户偏好列表")
    fixes: List[str] = Field(default_factory=list, max_length=50, description="已知问题修复列表")
    custom_prompts: str = Field(default="", max_length=1000, description="自定义提示词")
    trajectory_errors: List[str] = Field(default_factory=list, max_length=30, description="轨迹错误列表")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "last_updated": "2026-05-05T10:00:00",
                "preferences": ["中文搜索优先使用百度", "文件路径用正斜杠"],
                "fixes": ["Windows 路径转义问题已修复", "超时时间增加到 45s"],
                "custom_prompts": "在执行前总是先打印预估耗时",
                "trajectory_errors": ["exec timeout 3次"]
            }
        }
    }
    
    def merge(self, new_evolution: 'SkillEvolution') -> 'SkillEvolution':
        """
        增量合并，自动去重
        
        Args:
            new_evolution: 新的进化记录
            
        Returns:
            合并后的进化记录
        """
        return EvolutionMerger.merge_evolution(self, new_evolution)


class EvolutionMerger:
    """进化记录合并器"""
    
    @staticmethod
    def merge_lists(old: List[str], new: List[str]) -> List[str]:
        """
        合并列表，自动去重
        
        Args:
            old: 旧列表
            new: 新列表
            
        Returns:
            合并后的列表（去重）
        """
        return list(set(old + new))
    
    @staticmethod
    def merge_evolution(old: SkillEvolution, new: SkillEvolution) -> SkillEvolution:
        """
        合并进化记录
        
        Args:
            old: 旧进化记录
            new: 新进化记录
            
        Returns:
            合并后的进化记录
        """
        return SkillEvolution(
            last_updated=datetime.now(),
            preferences=EvolutionMerger.merge_lists(old.preferences, new.preferences),
            fixes=EvolutionMerger.merge_lists(old.fixes, new.fixes),
            custom_prompts=new.custom_prompts or old.custom_prompts,
            trajectory_errors=EvolutionMerger.merge_lists(
                old.trajectory_errors, 
                new.trajectory_errors
            )
        )


class SkillGraphNode(BaseModel):
    """技能图谱节点"""
    skill_id: str = Field(..., description="技能 ID")
    name: str = Field(..., description="技能名称")
    skill_type: SkillType = Field(default=SkillType.EXTENSION, description="技能类型")
    status: SkillStatus = Field(default=SkillStatus.ACTIVE, description="技能状态")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "skill_id": "skill-evolution-manager",
                "name": "Skill Evolution Manager",
                "skill_type": "core",
                "status": "active"
            }
        }
    }


class SkillGraphEdge(BaseModel):
    """技能图谱边"""
    from_skill: str = Field(..., description="起始技能")
    to_skill: str = Field(..., description="目标技能")
    relation_type: str = Field(..., description="关系类型: depends_on | calls | extends | shares_data_with")
    description: Optional[str] = Field(default=None, description="关系描述")
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "from_skill": "skill-governor",
                "to_skill": "skill-evolution-manager",
                "relation_type": "calls",
                "description": "Governor 调用 Evolution Manager"
            }
        }
    }


class SkillGraph(BaseModel):
    """技能关系图谱"""
    nodes: List[SkillGraphNode] = Field(default_factory=list, description="节点列表")
    edges: List[SkillGraphEdge] = Field(default_factory=list, description="边列表")
    last_updated: datetime = Field(default_factory=datetime.now, description="最后更新时间")
    
    def add_node(self, skill_id: str, name: str, skill_type: SkillType = SkillType.EXTENSION):
        """添加节点（如果不存在）"""
        if not any(n.skill_id == skill_id for n in self.nodes):
            self.nodes.append(SkillGraphNode(
                skill_id=skill_id,
                name=name,
                skill_type=skill_type
            ))
    
    def add_edge(self, from_skill: str, to_skill: str, relation_type: str, description: str = None):
        """添加边"""
        self.edges.append(SkillGraphEdge(
            from_skill=from_skill,
            to_skill=to_skill,
            relation_type=relation_type,
            description=description
        ))
    
    def to_mermaid(self) -> str:
        """生成 Mermaid 图"""
        lines = ["```mermaid", "graph TD"]
        
        # 添加节点
        for node in self.nodes:
            shape = "([ ])" if node.skill_type == SkillType.CORE else "( )"
            lines.append(f"    {node.skill_id}{shape} \"{node.name}\"")
        
        # 添加边
        for edge in self.edges:
            if edge.relation_type == "calls":
                arrow = "-->"
            elif edge.relation_type == "depends_on":
                arrow = "-.->"
            else:
                arrow = "-->"
            if edge.description:
                lines.append(f"    {edge.from_skill} {arrow} {edge.to_skill} : {edge.description}")
            else:
                lines.append(f"    {edge.from_skill} {arrow} {edge.to_skill}")
        
        lines.append("```")
        return "\n".join(lines)


class Hyperedge(BaseModel):
    """超边（多个技能协同）"""
    edge_id: str = Field(..., description="超边 ID")
    skills: List[str] = Field(..., min_length=2, description="参与的技能列表")
    relation_type: str = Field(..., description="关系类型: parallel | sequential | conditional")
    description: str = Field(..., description="超边描述")
    success_rate: float = Field(default=0.0, ge=0.0, le=1.0, description="成功率")


class TaskHypergraph(BaseModel):
    """任务超图"""
    task_id: str = Field(..., description="任务 ID")
    task_name: str = Field(..., description="任务名称")
    hyperedges: List[Hyperedge] = Field(default_factory=list, description="超边列表")
    
    def add_hyperedge(self, skills: List[str], relation_type: str, description: str):
        """添加超边"""
        edge_id = f"he_{len(self.hyperedges) + 1}"
        self.hyperedges.append(Hyperedge(
            edge_id=edge_id,
            skills=skills,
            relation_type=relation_type,
            description=description
        ))


class EvolutionEvent(BaseModel):
    """进化事件"""
    timestamp: datetime = Field(default_factory=datetime.now, description="时间戳")
    event_type: str = Field(..., description="事件类型: created | updated | shared | deprecated")
    agent_id: str = Field(..., description="代理 ID")
    description: str = Field(..., description="事件描述")


class SkillEvolutionGraph(BaseModel):
    """技能进化时空图"""
    skill_id: str = Field(..., description="技能 ID")
    timeline: List[EvolutionEvent] = Field(default_factory=list, description="时间线")
    spatial_distribution: Dict[str, int] = Field(default_factory=dict, description="代理使用统计")
    
    def add_event(self, event_type: str, agent_id: str, description: str):
        """添加进化事件"""
        self.timeline.append(EvolutionEvent(
            timestamp=datetime.now(),
            event_type=event_type,
            agent_id=agent_id,
            description=description
        ))
        
        # 更新空间分布
        if agent_id in self.spatial_distribution:
            self.spatial_distribution[agent_id] += 1
        else:
            self.spatial_distribution[agent_id] = 1


if __name__ == "__main__":
    # 示例用法
    print("=== SkillMetadata 示例 ===")
    metadata = SkillMetadata(
        name="example-skill",
        description="这是一个示例技能，用于演示强类型定义",
        tags=["example", "demo"]
    )
    print(metadata.model_dump_json(indent=2))
    
    print("\n=== SkillEvolution 示例 ===")
    evolution = SkillEvolution(
        preferences=["中文搜索优先使用百度"],
        fixes=["Windows 路径转义问题已修复"]
    )
    print(evolution.model_dump_json(indent=2))
    
    print("\n=== 增量合并示例 ===")
    old_evolution = SkillEvolution(
        preferences=["偏好1", "偏好2"],
        fixes=["修复1"]
    )
    new_evolution = SkillEvolution(
        preferences=["偏好2", "偏好3"],  # 偏好2 重复
        fixes=["修复2", "修复3"]
    )
    merged = EvolutionMerger.merge_evolution(old_evolution, new_evolution)
    print(f"合并后 preferences: {merged.preferences}")
    print(f"合并后 fixes: {merged.fixes}")
    
    print("\n=== SkillGraph 示例 ===")
    graph = SkillGraph()
    graph.add_node("skill-governor", "Skill Governor", SkillType.CORE)
    graph.add_node("skill-evolution", "Skill Evolution Manager", SkillType.EXTENSION)
    graph.add_edge("skill-governor", "skill-evolution", "calls", "Governor 调用 Evolution")
    print(graph.to_mermaid())
