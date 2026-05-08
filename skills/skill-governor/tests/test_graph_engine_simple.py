#!/usr/bin/env python3
"""
Graph Engine 单元测试（简化版，不依赖 pytest）
"""

import sys
from pathlib import Path

# 添加 scripts.v2 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts.v2"))

from core.graph_engine import TaskGraph, TaskNode, NodeStatus


class TestRunner:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []
    
    def run_test(self, test_func, test_name):
        try:
            test_func()
            self.passed += 1
            print(f"✓ {test_name}")
        except AssertionError as e:
            self.failed += 1
            self.errors.append((test_name, str(e)))
            print(f"✗ {test_name}: {e}")
        except Exception as e:
            self.failed += 1
            self.errors.append((test_name, str(e)))
            print(f"✗ {test_name}: {e}")
    
    def summary(self):
        total = self.passed + self.failed
        print(f"\n{'='*60}")
        print(f"测试结果: {self.passed}/{total} 通过")
        if self.errors:
            print(f"\n失败的测试:")
            for name, error in self.errors:
                print(f"  - {name}: {error}")
        print(f"{'='*60}")
        return self.failed == 0


def test_create_node():
    """测试创建节点"""
    node = TaskNode(id="test1", name="测试节点1")
    assert node.id == "test1"
    assert node.name == "测试节点1"
    assert node.status == NodeStatus.PENDING


def test_add_node():
    """测试添加节点"""
    graph = TaskGraph()
    node = TaskNode(id="task1", name="任务1")
    graph.add_node(node)
    assert len(graph.nodes) == 1
    assert "task1" in graph.nodes


def test_simple_chain():
    """测试简单链式依赖"""
    graph = TaskGraph()
    graph.add_node(TaskNode(id="task1", name="任务1"))
    graph.add_node(TaskNode(id="task2", name="任务2", dependencies=["task1"]))
    graph.add_node(TaskNode(id="task3", name="任务3", dependencies=["task2"]))
    
    order = graph.topological_sort()
    assert order == ["task1", "task2", "task3"]


def test_parallel_tasks():
    """测试并行任务"""
    graph = TaskGraph()
    graph.add_node(TaskNode(id="task1", name="任务1"))
    graph.add_node(TaskNode(id="task2", name="任务2", dependencies=["task1"]))
    graph.add_node(TaskNode(id="task3", name="任务3", dependencies=["task1"]))
    graph.add_node(TaskNode(id="task4", name="任务4", dependencies=["task2", "task3"]))
    
    order = graph.topological_sort()
    assert order[0] == "task1"
    assert order[-1] == "task4"


def test_no_cycle():
    """测试无循环"""
    graph = TaskGraph()
    graph.add_node(TaskNode(id="task1", name="任务1"))
    graph.add_node(TaskNode(id="task2", name="任务2", dependencies=["task1"]))
    
    cycle = graph.detect_cycle()
    assert cycle is None


def test_sequential_execution():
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


def test_parallel_execution():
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


def test_execution_with_failure():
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


def test_execution_with_condition():
    """测试条件执行"""
    graph = TaskGraph()
    graph.add_node(TaskNode(id="task1", name="任务1"))
    graph.add_node(TaskNode(
        id="task2",
        name="任务2",
        dependencies=["task1"],
        condition=lambda ctx: ctx.get("enable_task2", False)
    ))
    
    def executor(node: TaskNode):
        return f"{node.name} 完成"
    
    # 条件不满足
    results = graph.execute(executor, parallel=False, context={"enable_task2": False})
    assert graph.nodes["task2"].status == NodeStatus.SKIPPED


def test_serialization():
    """测试序列化"""
    graph1 = TaskGraph()
    graph1.add_node(TaskNode(id="task1", name="任务1"))
    graph1.add_node(TaskNode(id="task2", name="任务2", dependencies=["task1"]))
    
    data = graph1.to_dict()
    graph2 = TaskGraph.from_dict(data)
    
    assert len(graph2.nodes) == len(graph1.nodes)
    assert graph2.topological_sort() == graph1.topological_sort()


def main():
    """运行所有测试"""
    runner = TestRunner()
    
    tests = [
        (test_create_node, "创建节点"),
        (test_add_node, "添加节点"),
        (test_simple_chain, "简单链式依赖"),
        (test_parallel_tasks, "并行任务"),
        (test_no_cycle, "无循环检测"),
        (test_sequential_execution, "顺序执行"),
        (test_parallel_execution, "并行执行"),
        (test_execution_with_failure, "执行失败处理"),
        (test_execution_with_condition, "条件执行"),
        (test_serialization, "序列化"),
    ]
    
    print("=" * 60)
    print("Graph Engine 单元测试")
    print("=" * 60)
    
    for test_func, test_name in tests:
        runner.run_test(test_func, test_name)
    
    success = runner.summary()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
