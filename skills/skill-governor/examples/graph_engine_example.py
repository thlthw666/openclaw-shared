#!/usr/bin/env python3
"""
Graph Engine 使用示例

演示：
1. 创建简单任务图
2. 并行执行
3. 条件分支
4. 错误处理
5. 导出/导入
"""

import sys
import time
from pathlib import Path

# 添加 scripts.v2 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts.v2"))

from core.graph_engine import TaskGraph, TaskNode, NodeStatus


def example_1_simple_chain():
    """示例 1：简单链式任务"""
    print("=" * 60)
    print("示例 1：简单链式任务")
    print("=" * 60)
    
    graph = TaskGraph()
    
    # 添加节点
    graph.add_node(TaskNode(id="fetch_data", name="获取数据"))
    graph.add_node(TaskNode(id="process_data", name="处理数据", dependencies=["fetch_data"]))
    graph.add_node(TaskNode(id="save_data", name="保存数据", dependencies=["process_data"]))
    
    # 执行
    def executor(node: TaskNode):
        print(f"  执行: {node.name}")
        time.sleep(0.1)  # 模拟耗时
        return f"{node.name} 完成"
    
    results = graph.execute(executor, parallel=False)
    
    print("\n执行结果:")
    for node_id, result in results.items():
        print(f"  {node_id}: {result}")
    print()


def example_2_parallel_execution():
    """示例 2：并行执行"""
    print("=" * 60)
    print("示例 2：并行执行")
    print("=" * 60)
    
    graph = TaskGraph()
    
    # 添加节点
    graph.add_node(TaskNode(id="init", name="初始化"))
    graph.add_node(TaskNode(id="task_a", name="任务A", dependencies=["init"]))
    graph.add_node(TaskNode(id="task_b", name="任务B", dependencies=["init"]))
    graph.add_node(TaskNode(id="task_c", name="任务C", dependencies=["init"]))
    graph.add_node(TaskNode(id="merge", name="合并结果", dependencies=["task_a", "task_b", "task_c"]))
    
    # 执行
    def executor(node: TaskNode):
        print(f"  [开始] {node.name}")
        time.sleep(0.2)  # 模拟耗时
        print(f"  [完成] {node.name}")
        return f"{node.name} 完成"
    
    print("\n顺序执行:")
    start = time.time()
    results = graph.execute(executor, parallel=False)
    seq_time = time.time() - start
    print(f"  耗时: {seq_time:.2f}s")
    
    # 重置状态
    for node in graph.nodes.values():
        node.status = NodeStatus.PENDING
    
    print("\n并行执行:")
    start = time.time()
    results = graph.execute(executor, parallel=True, max_workers=3)
    par_time = time.time() - start
    print(f"  耗时: {par_time:.2f}s")
    print(f"  加速比: {seq_time/par_time:.2f}x")
    print()


def example_3_conditional_execution():
    """示例 3：条件分支"""
    print("=" * 60)
    print("示例 3：条件分支")
    print("=" * 60)
    
    graph = TaskGraph()
    
    # 添加节点
    graph.add_node(TaskNode(id="check", name="检查条件"))
    graph.add_node(TaskNode(
        id="path_a",
        name="路径A",
        dependencies=["check"],
        condition=lambda ctx: ctx.get("use_path_a", False)
    ))
    graph.add_node(TaskNode(
        id="path_b",
        name="路径B",
        dependencies=["check"],
        condition=lambda ctx: not ctx.get("use_path_a", False)
    ))
    graph.add_node(TaskNode(id="finalize", name="完成", dependencies=["check"]))
    
    # 执行
    def executor(node: TaskNode):
        print(f"  执行: {node.name}")
        return f"{node.name} 完成"
    
    print("\n场景 1: 使用路径A")
    results = graph.execute(executor, parallel=False, context={"use_path_a": True})
    print(f"  path_a 状态: {graph.nodes['path_a'].status.value}")
    print(f"  path_b 状态: {graph.nodes['path_b'].status.value}")
    
    # 重置状态
    for node in graph.nodes.values():
        node.status = NodeStatus.PENDING
    
    print("\n场景 2: 使用路径B")
    results = graph.execute(executor, parallel=False, context={"use_path_a": False})
    print(f"  path_a 状态: {graph.nodes['path_a'].status.value}")
    print(f"  path_b 状态: {graph.nodes['path_b'].status.value}")
    print()


def example_4_error_handling():
    """示例 4：错误处理"""
    print("=" * 60)
    print("示例 4：错误处理")
    print("=" * 60)
    
    graph = TaskGraph()
    
    # 添加节点
    graph.add_node(TaskNode(id="task1", name="任务1"))
    graph.add_node(TaskNode(id="task2", name="任务2（会失败）", dependencies=["task1"]))
    graph.add_node(TaskNode(id="task3", name="任务3（依赖task2）", dependencies=["task2"]))
    graph.add_node(TaskNode(id="task4", name="任务4（独立）", dependencies=["task1"]))
    
    # 执行
    def executor(node: TaskNode):
        print(f"  执行: {node.name}")
        if node.id == "task2":
            raise ValueError("任务2失败")
        return f"{node.name} 完成"
    
    results = graph.execute(executor, parallel=False)
    
    print("\n执行结果:")
    for node_id, node in graph.nodes.items():
        print(f"  {node_id}: {node.status.value}")
        if node.error:
            print(f"    错误: {node.error}")
    print()


def example_5_serialization():
    """示例 5：导出/导入"""
    print("=" * 60)
    print("示例 5：导出/导入")
    print("=" * 60)
    
    # 创建图
    graph1 = TaskGraph()
    graph1.add_node(TaskNode(id="task1", name="任务1", metadata={"priority": "high"}))
    graph1.add_node(TaskNode(id="task2", name="任务2", dependencies=["task1"]))
    graph1.add_node(TaskNode(id="task3", name="任务3", dependencies=["task1"]))
    
    # 导出
    output_file = "/tmp/task_graph.json"
    graph1.to_json(output_file)
    print(f"  已导出到: {output_file}")
    
    # 导入
    graph2 = TaskGraph.from_json(output_file)
    print(f"  已导入，节点数: {len(graph2.nodes)}")
    
    # 验证
    print("\n拓扑排序:")
    print(f"  原图: {graph1.topological_sort()}")
    print(f"  新图: {graph2.topological_sort()}")
    print()


def example_6_complex_dag():
    """示例 6：复杂 DAG"""
    print("=" * 60)
    print("示例 6：复杂 DAG（数据处理流水线）")
    print("=" * 60)
    
    graph = TaskGraph()
    
    # 数据源
    graph.add_node(TaskNode(id="source1", name="数据源1"))
    graph.add_node(TaskNode(id="source2", name="数据源2"))
    
    # 预处理
    graph.add_node(TaskNode(id="clean1", name="清洗数据1", dependencies=["source1"]))
    graph.add_node(TaskNode(id="clean2", name="清洗数据2", dependencies=["source2"]))
    
    # 特征工程
    graph.add_node(TaskNode(id="feature1", name="特征提取1", dependencies=["clean1"]))
    graph.add_node(TaskNode(id="feature2", name="特征提取2", dependencies=["clean2"]))
    
    # 合并
    graph.add_node(TaskNode(id="merge", name="合并特征", dependencies=["feature1", "feature2"]))
    
    # 模型训练
    graph.add_node(TaskNode(id="train", name="训练模型", dependencies=["merge"]))
    
    # 评估
    graph.add_node(TaskNode(id="evaluate", name="评估模型", dependencies=["train"]))
    
    # 部署
    graph.add_node(TaskNode(id="deploy", name="部署模型", dependencies=["evaluate"]))
    
    print("\n任务图结构:")
    print(f"  节点数: {len(graph.nodes)}")
    print(f"  执行顺序: {' -> '.join(graph.topological_sort())}")
    
    # 执行
    def executor(node: TaskNode):
        print(f"  [{node.id}] {node.name}")
        return f"{node.name} 完成"
    
    print("\n并行执行:")
    results = graph.execute(executor, parallel=True, max_workers=4)
    
    print("\n最终状态:")
    completed = sum(1 for n in graph.nodes.values() if n.status == NodeStatus.COMPLETED)
    print(f"  完成: {completed}/{len(graph.nodes)}")
    print()


def main():
    """运行所有示例"""
    examples = [
        example_1_simple_chain,
        example_2_parallel_execution,
        example_3_conditional_execution,
        example_4_error_handling,
        example_5_serialization,
        example_6_complex_dag
    ]
    
    for example in examples:
        try:
            example()
        except Exception as e:
            print(f"示例执行失败: {e}")
            import traceback
            traceback.print_exc()
    
    print("=" * 60)
    print("所有示例执行完成")
    print("=" * 60)


if __name__ == "__main__":
    main()
