#!/usr/bin/env python3
"""
Graph Engine 单元测试
"""

import pytest
import sys
from pathlib import Path

# 添加 scripts.v2 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts.v2"))

from core.graph_engine import TaskGraph, TaskNode, NodeStatus


class TestTaskNode:
    """测试 TaskNode"""

    def test_create_node(self):
        """测试创建节点"""
        node = TaskNode(id="test1", name="测试节点1")
        assert node.id == "test1"
        assert node.name == "测试节点1"
        assert node.status == NodeStatus.PENDING
        assert node.dependencies == []

    def test_node_with_dependencies(self):
        """测试带依赖的节点"""
        node = TaskNode(
            id="test2",
            name="测试节点2",
            dependencies=["test1"]
        )
        assert node.dependencies == ["test1"]

    def test_node_with_metadata(self):
        """测试带元数据的节点"""
        node = TaskNode(
            id="test3",
            name="测试节点3",
            metadata={"key": "value"}
        )
        assert node.metadata["key"] == "value"


class TestTaskGraph:
    """测试 TaskGraph"""

    def test_create_graph(self):
        """测试创建图"""
        graph = TaskGraph()
        assert len(graph.nodes) == 0
        assert len(graph.adjacency) == 0

    def test_add_node(self):
        """测试添加节点"""
        graph = TaskGraph()
        node = TaskNode(id="task1", name="任务1")
        graph.add_node(node)
        
        assert len(graph.nodes) == 1
        assert "task1" in graph.nodes
        assert graph.nodes["task1"] == node

    def test_add_node_with_dependencies(self):
        """测试添加带依赖的节点"""
        graph = TaskGraph()
        
        node1 = TaskNode(id="task1", name="任务1")
        graph.add_node(node1)
        
        node2 = TaskNode(id="task2", name="任务2", dependencies=["task1"])
        graph.add_node(node2)
        
        assert len(graph.nodes) == 2
        assert "task2" in graph.adjacency["task1"]

    def test_add_duplicate_node(self):
        """测试添加重复节点"""
        graph = TaskGraph()
        node = TaskNode(id="task1", name="任务1")
        graph.add_node(node)
        
        with pytest.raises(ValueError, match="already exists"):
            graph.add_node(node)

    def test_add_node_with_missing_dependency(self):
        """测试添加依赖不存在的节点"""
        graph = TaskGraph()
        node = TaskNode(id="task2", name="任务2", dependencies=["task1"])
        
        with pytest.raises(ValueError, match="not found"):
            graph.add_node(node)


class TestTopologicalSort:
    """测试拓扑排序"""

    def test_simple_chain(self):
        """测试简单链式依赖"""
        graph = TaskGraph()
        graph.add_node(TaskNode(id="task1", name="任务1"))
        graph.add_node(TaskNode(id="task2", name="任务2", dependencies=["task1"]))
        graph.add_node(TaskNode(id="task3", name="任务3", dependencies=["task2"]))
        
        order = graph.topological_sort()
        assert order == ["task1", "task2", "task3"]

    def test_parallel_tasks(self):
        """测试并行任务"""
        graph = TaskGraph()
        graph.add_node(TaskNode(id="task1", name="任务1"))
        graph.add_node(TaskNode(id="task2", name="任务2", dependencies=["task1"]))
        graph.add_node(TaskNode(id="task3", name="任务3", dependencies=["task1"]))
        graph.add_node(TaskNode(id="task4", name="任务4", dependencies=["task2", "task3"]))
        
        order = graph.topological_sort()
        assert order[0] == "task1"
        assert order[-1] == "task4"
        assert set(order[1:3]) == {"task2", "task3"}

    def test_complex_dag(self):
        """测试复杂 DAG"""
        graph = TaskGraph()
        graph.add_node(TaskNode(id="A", name="A"))
        graph.add_node(TaskNode(id="B", name="B", dependencies=["A"]))
        graph.add_node(TaskNode(id="C", name="C", dependencies=["A"]))
        graph.add_node(TaskNode(id="D", name="D", dependencies=["B"]))
        graph.add_node(TaskNode(id="E", name="E", dependencies=["B", "C"]))
        graph.add_node(TaskNode(id="F", name="F", dependencies=["D", "E"]))
        
        order = graph.topological_sort()
        assert order[0] == "A"
        assert order[-1] == "F"
        
        # 验证依赖顺序
        a_idx = order.index("A")
        b_idx = order.index("B")
        c_idx = order.index("C")
        d_idx = order.index("D")
        e_idx = order.index("E")
        f_idx = order.index("F")
        
        assert a_idx < b_idx
        assert a_idx < c_idx
        assert b_idx < d_idx
        assert b_idx < e_idx
        assert c_idx < e_idx
        assert d_idx < f_idx
        assert e_idx < f_idx


class TestCycleDetection:
    """测试循环检测"""

    def test_no_cycle(self):
        """测试无循环"""
        graph = TaskGraph()
        graph.add_node(TaskNode(id="task1", name="任务1"))
        graph.add_node(TaskNode(id="task2", name="任务2", dependencies=["task1"]))
        
        cycle = graph.detect_cycle()
        assert cycle is None

    def test_simple_cycle(self):
        """测试简单循环"""
        graph = TaskGraph()
        
        # 手动构造循环（绕过 add_node 的检查）
        node1 = TaskNode(id="task1", name="任务1")
        node2 = TaskNode(id="task2", name="任务2")
        
        graph.nodes["task1"] = node1
        graph.nodes["task2"] = node2
        graph.adjacency["task1"] = {"task2"}
        graph.adjacency["task2"] = {"task1"}
        
        node1.dependencies = ["task2"]
        node2.dependencies = ["task1"]
        
        cycle = graph.detect_cycle()
        assert cycle is not None
        assert len(cycle) >= 2

    def test_self_cycle(self):
        """测试自循环"""
        graph = TaskGraph()
        
        node = TaskNode(id="task1", name="任务1")
        graph.nodes["task1"] = node
        graph.adjacency["task1"] = {"task1"}
        node.dependencies = ["task1"]
        
        cycle = graph.detect_cycle()
        assert cycle is not None


class TestExecution:
    """测试执行"""

    def test_sequential_execution(self):
        """测试顺序执行"""
        graph = TaskGraph()
        graph.add_node(TaskNode(id="task1", name="任务1"))
        graph.add_node(TaskNode(id="task2", name="任务2", dependencies=["task1"]))
        graph.add_node(TaskNode(id="task3", name="任务3", dependencies=["task2"]))
        
        executed = []
        
        def executor(node: TaskNode):
            executed.append(node.id)
            return f"{node.name} 完成"
        
        results = graph.execute(executor, parallel=False)
        
        assert executed == ["task1", "task2", "task3"]
        assert len(results) == 3
        assert all(node.status == NodeStatus.COMPLETED for node in graph.nodes.values())

    def test_parallel_execution(self):
        """测试并行执行"""
        graph = TaskGraph()
        graph.add_node(TaskNode(id="task1", name="任务1"))
        graph.add_node(TaskNode(id="task2", name="任务2", dependencies=["task1"]))
        graph.add_node(TaskNode(id="task3", name="任务3", dependencies=["task1"]))
        graph.add_node(TaskNode(id="task4", name="任务4", dependencies=["task2", "task3"]))
        
        def executor(node: TaskNode):
            return f"{node.name} 完成"
        
        results = graph.execute(executor, parallel=True, max_workers=2)
        
        assert len(results) == 4
        assert all(node.status == NodeStatus.COMPLETED for node in graph.nodes.values())

    def test_execution_with_failure(self):
        """测试执行失败"""
        graph = TaskGraph()
        graph.add_node(TaskNode(id="task1", name="任务1"))
        graph.add_node(TaskNode(id="task2", name="任务2", dependencies=["task1"]))
        graph.add_node(TaskNode(id="task3", name="任务3", dependencies=["task2"]))
        
        def executor(node: TaskNode):
            if node.id == "task2":
                raise ValueError("任务2失败")
            return f"{node.name} 完成"
        
        results = graph.execute(executor, parallel=False)
        
        assert graph.nodes["task1"].status == NodeStatus.COMPLETED
        assert graph.nodes["task2"].status == NodeStatus.FAILED
        assert graph.nodes["task3"].status == NodeStatus.SKIPPED

    def test_execution_with_condition(self):
        """测试条件执行"""
        graph = TaskGraph()
        graph.add_node(TaskNode(id="task1", name="任务1"))
        graph.add_node(TaskNode(
            id="task2",
            name="任务2",
            dependencies=["task1"],
            condition=lambda ctx: ctx.get("enable_task2", False)
        ))
        graph.add_node(TaskNode(id="task3", name="任务3", dependencies=["task1"]))
        
        def executor(node: TaskNode):
            return f"{node.name} 完成"
        
        # 条件不满足
        results = graph.execute(executor, parallel=False, context={"enable_task2": False})
        assert graph.nodes["task2"].status == NodeStatus.SKIPPED
        
        # 重置状态
        for node in graph.nodes.values():
            node.status = NodeStatus.PENDING
        
        # 条件满足
        results = graph.execute(executor, parallel=False, context={"enable_task2": True})
        assert graph.nodes["task2"].status == NodeStatus.COMPLETED


class TestSerialization:
    """测试序列化"""

    def test_to_dict(self):
        """测试导出为字典"""
        graph = TaskGraph()
        graph.add_node(TaskNode(id="task1", name="任务1"))
        graph.add_node(TaskNode(id="task2", name="任务2", dependencies=["task1"]))
        
        data = graph.to_dict()
        
        assert "nodes" in data
        assert "adjacency" in data
        assert len(data["nodes"]) == 2

    def test_from_dict(self):
        """测试从字典导入"""
        data = {
            "nodes": [
                {"id": "task1", "name": "任务1", "dependencies": [], "status": "pending", "metadata": {}},
                {"id": "task2", "name": "任务2", "dependencies": ["task1"], "status": "pending", "metadata": {}}
            ],
            "adjacency": {
                "task1": ["task2"],
                "task2": []
            }
        }
        
        graph = TaskGraph.from_dict(data)
        
        assert len(graph.nodes) == 2
        assert "task1" in graph.nodes
        assert "task2" in graph.nodes
        assert graph.nodes["task2"].dependencies == ["task1"]

    def test_round_trip(self):
        """测试往返转换"""
        graph1 = TaskGraph()
        graph1.add_node(TaskNode(id="task1", name="任务1"))
        graph1.add_node(TaskNode(id="task2", name="任务2", dependencies=["task1"]))
        graph1.add_node(TaskNode(id="task3", name="任务3", dependencies=["task1"]))
        
        data = graph1.to_dict()
        graph2 = TaskGraph.from_dict(data)
        
        assert len(graph2.nodes) == len(graph1.nodes)
        assert graph2.topological_sort() == graph1.topological_sort()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
