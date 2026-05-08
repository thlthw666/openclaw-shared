---
name: hermes-tools-mcp-bridge
description: Bridge Hermes Agent Python tools to OpenClaw via MCP protocol
tags: [mcp, hermes, openclaw, integration, python, typescript]
---

# Hermes Tools MCP Bridge

## When to Use
- Integrating Hermes Agent's Python tools into OpenClaw (TypeScript)
- Need cross-language tool sharing without rewriting code
- Want to leverage Hermes' powerful tools (execute_code, delegate_task, vision, TTS) in OpenClaw

## Prerequisites
- Hermes Agent installed with tools in tools directory
- OpenClaw installed
- Python 3.8+ with mcp package

## Setup Steps

### 1. Create MCP Server

```bash
mkdir -p ~/.openclaw/mcp-servers/hermes-tools
cd ~/.openclaw/mcp-servers/hermes-tools
```

Create server.py with Hermes tool registry import and MCP protocol handlers.

### 2. Configure OpenClaw

Add to openclaw.json:

```json
{
  "mcpServers": {
    "hermes-tools": {
      "command": "python3",
      "args": ["server.py"],
      "env": {
        "PYTHONPATH": "/root/.hermes"
      }
    }
  }
}
```

### 3. Test MCP Server

Create test script that sends initialize, tools/list, and tools/call requests via stdio.

Expected output: Should list 6+ tools and execute Python code successfully.

### 4. Restart OpenClaw

Kill existing process and restart to auto-discover MCP tools.

## Available Tools

After setup, OpenClaw gains access to:

- execute_code - Execute Python/JavaScript/Bash code in sandbox
- delegate_task - Spawn child agents for parallel tasks
- memory - Persistent memory management
- session_search - Search conversation history
- text_to_speech - Generate speech from text
- vision_analyze - Analyze images with vision models

## Troubleshooting

### Tools not appearing
Check MCP server logs and test script output.

### Import errors
Verify Hermes tools path and Python import works.

### Tool execution fails
Check tool dependencies and configuration in Hermes config file.

## Performance Notes

- MCP adds ~50-100ms latency per tool call (acceptable for complex operations)
- High-frequency tools (file I/O, shell) should use OpenClaw native tools
- Complex tools (Python execution, vision, delegation) benefit from Hermes implementation

## Architecture

```
OpenClaw (TypeScript)
    ↓ MCP Protocol (stdio)
Hermes MCP Server (Python)
    ↓ Direct import
Hermes Tools (Python)
```

## Related Skills
- native-mcp - MCP protocol documentation
- hermes-agent - Hermes Agent guide