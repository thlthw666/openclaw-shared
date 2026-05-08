#!/usr/bin/env python3
import sys
import json
from mcp.server import Server
from mcp.server.stdio import stdio_server

# Import Hermes tools
sys.path.insert(0, '/root/.hermes')
from tools.registry import ToolRegistry

server = Server("hermes-tools")
registry = ToolRegistry()

# Trigger tool discovery
registry._discover_tools()

@server.list_tools()
async def list_tools():
    tools = []
    for name, entry in registry._tools.items():
        tool_def = entry.definition
        tools.append({
            "name": name,
            "description": tool_def.get("description", ""),
            "inputSchema": tool_def.get("parameters", {})
        })
    return tools

@server.call_tool()
async def call_tool(name: str, arguments: dict):
    result = registry.execute(name, arguments)
    return [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}]

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
