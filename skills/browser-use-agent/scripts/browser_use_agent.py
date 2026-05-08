#!/usr/bin/env python3
"""
Browser Use Agent - 使用 Browser Use 0.12 进行网页自动化
直接使用 openai 库，避免 langchain-openai 依赖冲突
"""

import sys
import asyncio
from browser_use import Agent
from openai import OpenAI

def create_agent(task: str, model: str = "gpt-4o-mini"):
    """
    创建 Browser Use Agent
    
    Args:
        task: 要执行的任务描述
        model: OpenAI 模型名称（默认 gpt-4o-mini）
    
    Returns:
        Agent 实例
    """
    # 直接使用 OpenAI 客户端
    client = OpenAI()
    
    # 创建 Agent（Browser Use 会自动处理 OpenAI 客户端）
    agent = Agent(
        task=task,
        llm=client,
        model=model
    )
    
    return agent

async def run_task(task: str, model: str = "gpt-4o-mini"):
    """
    执行浏览器自动化任务
    
    Args:
        task: 任务描述
        model: 模型名称
    
    Returns:
        执行结果
    """
    agent = create_agent(task, model)
    result = await agent.run()
    return result

def main():
    if len(sys.argv) < 2:
        print("用法: python3 browser_use_agent.py '<任务描述>' [模型名称]")
        print("示例: python3 browser_use_agent.py '打开微信读书文章并提取内容' gpt-4o-mini")
        sys.exit(1)
    
    task = sys.argv[1]
    model = sys.argv[2] if len(sys.argv) > 2 else "gpt-4o-mini"
    
    print(f"🚀 启动 Browser Use Agent")
    print(f"📋 任务: {task}")
    print(f"🤖 模型: {model}")
    print("-" * 60)
    
    result = asyncio.run(run_task(task, model))
    
    print("-" * 60)
    print(f"✅ 任务完成")
    print(f"📊 结果: {result}")

if __name__ == "__main__":
    main()
