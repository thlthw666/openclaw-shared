#!/usr/bin/env python3
"""
Graph Engine - DAG 任务编排引擎

功能：
- 支持 DAG（有向无环图）
- 支持拓扑排序
- 支持并行执行（可选）
- 支持条件分支
- 检测循环依赖

边界：
- 只负责图编排，不负责任务执行
- 只负责 DAG，不负责动态图
- 只负责编排逻辑，不负责可视化

激活响应：
- 用户说"创建任务图"、"DAG 编排"、"并行执行"时调用
"""

import json
from typing import Dict, List, Set, Optional, Callable, Any
from dataclasses import dataclass, field
from enum import Enum
import asyncio
from concurrent.futures import ThreadPoolExecutor, as_completed


class NodeStatus(Enum):
    """节点状态"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class TaskNode:
    """任务节点"""
    id: str
    name: str
    dependencies: List[str] = field(default_factory=list)
    condition: Optional[Callable[[Dict[str, Any]], bool]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    status: NodeStatus = NodeStatus.PENDING
    result: Any = None
    error: Optional[str] = None

    def __hash__(self):
        return hash(self.id)

    def __eq__(self, other):
        if isinstance(other, TaskNode):
            return self.id == other.id
        return False


class TaskGraph:
    """任务图"""

    def __init__(self):
        self.nodes: Dict[str, TaskNode] = {}
        self.adjacency: Dict[str, Set[str]] = {}  # node_id -> set of dependent node_ids

    def add_node(self, node: TaskNode) -> None:
        """添加节点"""
        if node.id in self.nodes:
            raise ValueError(f"Node {node.id} already exists")
        
        self.nodes[node.id] = node
        self.adjacency[node.id] = set()

        # 添加依赖边
        for dep_id in node.dependencies:
            if dep_id not in self.nodes:
                raise ValueError(f"Dependency {dep_id} not found for node {node.id}")
            self.adjacency[dep_id].add(node.id)

    def get_node(self, node_id: str) -> Optional[TaskNode]:
        """获取节点"""
        return self.nodes.get(node_id)

    def detect_cycle(self) -> Optional[List[str]]:
        """检测循环依赖，返回循环路径"""
        visited = set()
        rec_stack = set()
        path = []

        def dfs(node_id: str) -> Optional[List[str]]:
            visited.add(node_id)
            rec_stack.add(node_id)
            path.append(node_id)

            for neighbor in self.adjacency.get(node_id, []):
                if neighbor not in visited:
                    cycle = dfs(neighbor)
                    if cycle:
                        return cycle
                elif neighbor in rec_stack:
                    # 找到循环
                    cycle_start = path.index(neighbor)
                    return path[cycle_start:] + [neighbor]

            path.pop()
            rec_stack.remove(node_id)
            return None

        for node_id in self.nodes:
            if node_id not in visited:
                cycle = dfs(node_id)
                if cycle:
                    return cycle

        return None

    def topological_sort(self) -> List[str]:
        """拓扑排序，返回节点执行顺序"""
        # 检测循环
        cycle = self.detect_cycle()
        if cycle:
            raise ValueError(f"Cycle detected: {' -> '.join(cycle)}")

        # Kahn 算法
        in_degree = {node_id: 0 for node_id in self.nodes}
        for node_id in self.nodes:
            for dep_id in self.nodes[node_id].dependencies:
                in_degree[node_id] += 1

        queue = [node_id for node_id, degree in in_degree.items() if degree == 0]
        result = []

        while queue:
            node_id = queue.pop(0)
            result.append(node_id)

            for neighbor in self.adjacency.get(node_id, []):
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)

        if len(result) != len(self.nodes):
            raise ValueError("Topological sort failed: graph has cycles")

        return result

    def get_ready_nodes(self, completed: Set[str]) -> List[str]:
        """获取可执行的节点（所有依赖已完成）"""
        ready = []
        for node_id, node in self.nodes.items():
            if node.status == NodeStatus.PENDING:
                if all(dep_id in completed for dep_id in node.dependencies):
                    ready.append(node_id)
        return ready

    def execute(
        self,
        executor: Callable[[TaskNode], Any],
        parallel: bool = False,
        max_workers: int = 4,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        执行任务图
        
        Args:
            executor: 任务执行函数，接收 TaskNode，返回结果
            parallel: 是否并行执行
            max_workers: 最大并行数
            context: 执行上下文（用于条件判断）
        
        Returns:
            执行结果字典 {node_id: result}
        """
        if context is None:
            context = {}

        # 检测循环
        cycle = self.detect_cycle()
        if cycle:
            raise ValueError(f"Cycle detected: {' -> '.join(cycle)}")

        completed = set()
        results = {}
        failed = set()

        if parallel:
            return self._execute_parallel(executor, max_workers, context, completed, results, failed)
        else:
            return self._execute_sequential(executor, context, completed, results, failed)

    def _execute_sequential(
        self,
        executor: Callable[[TaskNode], Any],
        context: Dict[str, Any],
        completed: Set[str],
        results: Dict[str, Any],
        failed: Set[str]
    ) -> Dict[str, Any]:
        """顺序执行"""
        order = self.topological_sort()

        for node_id in order:
            node = self.nodes[node_id]

            # 检查依赖是否失败
            if any(dep_id in failed for dep_id in node.dependencies):
                node.status = NodeStatus.SKIPPED
                results[node_id] = {"status": "skipped", "reason": "dependency_failed"}
                continue

            # 检查条件
            if node.condition and not node.condition(context):
                node.status = NodeStatus.SKIPPED
                results[node_id] = {"status": "skipped", "reason": "condition_not_met"}
                continue

            # 执行节点
            try:
                node.status = NodeStatus.RUNNING
                result = executor(node)
                node.result = result
                node.status = NodeStatus.COMPLETED
                completed.add(node_id)
                results[node_id] = result
                
                # 更新上下文
                context[node_id] = result
            except Exception as e:
                node.status = NodeStatus.FAILED
                node.error = str(e)
                failed.add(node_id)
                results[node_id] = {"status": "failed", "error": str(e)}

        return results

    def _execute_parallel(
        self,
        executor: Callable[[TaskNode], Any],
        max_workers: int,
        context: Dict[str, Any],
        completed: Set[str],
        results: Dict[str, Any],
        failed: Set[str]
    ) -> Dict[str, Any]:
        """并行执行"""
        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            futures = {}

            while len(completed) + len(failed) < len(self.nodes):
                # 获取可执行节点
                ready = self.get_ready_nodes(completed)

                # 提交任务
                for node_id in ready:
                    node = self.nodes[node_id]

                    # 检查依赖是否失败
                    if any(dep_id in failed for dep_id in node.dependencies):
                        node.status = NodeStatus.SKIPPED
                        results[node_id] = {"status": "skipped", "reason": "dependency_failed"}
                        completed.add(node_id)
                        continue

                    # 检查条件
                    if node.condition and not node.condition(context):
                        node.status = NodeStatus.SKIPPED
                        results[node_id] = {"status": "skipped", "reason": "condition_not_met"}
                        completed.add(node_id)
                        continue

                    # 提交执行
                    node.status = NodeStatus.RUNNING
                    future = pool.submit(executor, node)
                    futures[future] = node_id

                # 等待至少一个任务完成
                if futures:
                    done, _ = as_completed(futures.keys()), None
                    for future in list(done):
                        node_id = futures.pop(future)
                        node = self.nodes[node_id]

                        try:
                            result = future.result()
                            node.result = result
                            node.status = NodeStatus.COMPLETED
                            completed.add(node_id)
                            results[node_id] = result
                            context[node_id] = result
                        except Exception as e:
                            node.status = NodeStatus.FAILED
                            node.error = str(e)
                            failed.add(node_id)
                            results[node_id] = {"status": "failed", "error": str(e)}
                        break  # 处理一个完成的任务后重新检查 ready 节点

                # 如果没有 ready 节点且没有运行中的任务，退出
                if not ready and not futures:
                    break

        return results

    def to_dict(self) -> Dict[str, Any]:
        """导出为字典"""
        return {
            "nodes": [
                {
                    "id": node.id,
                    "name": node.name,
                    "dependencies": node.dependencies,
                    "status": node.status.value,
                    "metadata": node.metadata
                }
                for node in self.nodes.values()
            ],
            "adjacency": {
                node_id: list(neighbors)
                for node_id, neighbors in self.adjacency.items()
            }
        }

    def to_json(self, filepath: str) -> None:
        """导出为 JSON 文件"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TaskGraph':
        """从字典导入"""
        graph = cls()
        
        # 先添加所有节点（不含依赖）
        for node_data in data["nodes"]:
            node = TaskNode(
                id=node_data["id"],
                name=node_data["name"],
                dependencies=[],
                metadata=node_data.get("metadata", {})
            )
            graph.nodes[node.id] = node
            graph.adjacency[node.id] = set()

        # 再添加依赖
        for node_data in data["nodes"]:
            node = graph.nodes[node_data["id"]]
            node.dependencies = node_data.get("dependencies", [])
            for dep_id in node.dependencies:
                if dep_id in graph.adjacency:
                    graph.adjacency[dep_id].add(node.id)

        return graph

    @classmethod
    def from_json(cls, filepath: str) -> 'TaskGraph':
        """从 JSON 文件导入"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return cls.from_dict(data)


def main():
    """示例用法"""
    # 创建任务图
    graph = TaskGraph()

    # 添加节点
    graph.add_node(TaskNode(id="task1", name="任务1"))
    graph.add_node(TaskNode(id="task2", name="任务2", dependencies=["task1"]))
    graph.add_node(TaskNode(id="task3", name="任务3", dependencies=["task1"]))
    graph.add_node(TaskNode(id="task4", name="任务4", dependencies=["task2", "task3"]))

    # 拓扑排序
    print("拓扑排序:", graph.topological_sort())

    # 执行任务
    def simple_executor(node: TaskNode) -> str:
        print(f"执行 {node.name}")
        return f"{node.name} 完成"

    results = graph.execute(simple_executor, parallel=False)
    print("\n执行结果:")
    for node_id, result in results.items():
        print(f"  {node_id}: {result}")


if __name__ == "__main__":
    main()
