# Deployment Locations

## Installed Files

- **MCP Server**: `/root/.openclaw/mcp-servers/hermes-tools/server.py`
- **Test Script**: `/root/.openclaw/mcp-servers/hermes-tools/test.sh`
- **OpenClaw Config**: `/root/.openclaw/openclaw.json` (mcpServers section)

## Configuration Added

```json
{
  "mcpServers": {
    "hermes-tools": {
      "command": "python3",
      "args": ["/root/.openclaw/mcp-servers/hermes-tools/server.py"],
      "env": {
        "PYTHONPATH": "/root/.hermes"
      }
    }
  }
}
```

## Test Results

- Tools discovered: 6 (execute_code, delegate_task, memory, session_search, text_to_speech, vision_analyze)
- execute_code test: ✅ Passed (successfully executed Python code)
