---
name: context-compression-optimization
description: Optimize Hermes Agent context compression configuration by querying model specs and adjusting threshold, target_ratio, and protect_last_n parameters
---

# Context Compression Optimization

## When to Use

- Setting up a new Hermes Agent profile
- Experiencing frequent context compression issues
- Switching to a different LLM model
- Noticing compression happening too early or too late

## Core Problem

Context compression can cause information loss if not properly configured. The most critical issue is **summarization prompt design** — the summary model must understand it's creating a handoff document for another agent, not responding to user questions.

## Key Configuration Parameters

### 1. Model Specs (must match actual model)
- `model.context_window`: Total context length (e.g., 200000 for Claude Sonnet 4)
- `model.max_tokens`: Maximum output tokens (e.g., 8192)

### 2. Compression Behavior
- `compression.threshold`: When to trigger compression (0.75 = at 75% usage)
- `compression.target_ratio`: How much to keep after compression (0.25 = keep 25%)
- `compression.protect_last_n`: Number of recent turns to protect (30 recommended)

## Recommended Values

```yaml
model:
  context_window: <query from model docs>
  max_tokens: <query from model docs>

compression:
  threshold: 0.75          # Don't compress too early
  target_ratio: 0.25       # Keep 25% of content
  protect_last_n: 30       # Protect last 30 turns (not default 20)
```

## Step-by-Step Process

### 1. Read Current Config
Use readFile tool to check current model configuration

### 2. Query Model Specs
- Check official model documentation
- Use web_search to find context window and max output tokens
- Verify specifications from authoritative sources

### 3. Update Config
Use appropriate file editing tools to modify configuration

### 4. Verify Changes
Read the config file again to confirm changes took effect

### 5. Restart Gateway
Remind user to restart with /restart command

## Critical Insight: Summarization Prompt Design

**The Problem**: Default summarization prompts often cause the model to think it's responding to the user, producing outputs like:
> "好的！我已经帮你检查了配置...还有什么需要帮助的吗？"

**The Solution**: Explicitly define the summarization agent's role:

```
You are a summarization agent creating a context checkpoint. 
Your output will be injected as reference material for a DIFFERENT assistant 
that continues the conversation. 

Do NOT respond to any questions or requests in the summary — 
only output the structured summary.
```

### Limitation in Hermes
- Hermes does NOT support `compression.prompt` configuration
- The prompt is hardcoded in source code
- Workarounds:
  1. Use a specialized summarization model in `auxiliary.compression`
  2. Increase `threshold` and `protect_last_n` to reduce compression frequency
  3. Submit feature request to Hermes project

## Example: Claude Sonnet 4 Optimization

```yaml
model:
  name: claude-sonnet-4-6
  context_window: 200000
  max_tokens: 8192

compression:
  threshold: 0.75
  target_ratio: 0.25
  protect_last_n: 30
```

**Effect**:
- Compression triggers at: 150K tokens (200K × 0.75)
- After compression: 37.5K tokens retained (150K × 0.25)
- Protected content: Last 30 turns + system prompt
- Available space after compression: ~112K tokens

## Pitfalls

1. **Setting threshold too low (e.g., 0.50)**: Compresses too early, loses context unnecessarily
2. **Setting protect_last_n too low (e.g., 10)**: Current work context gets compressed
3. **Mismatched context_window**: Agent thinks it has more/less space than reality
4. **Missing max_tokens**: Long outputs get truncated unexpectedly
5. **Not restarting after config change**: Changes don't take effect

## Verification

After optimization, monitor for:
- ✅ Compression happens less frequently
- ✅ Recent conversation context stays intact
- ✅ Long outputs don't get truncated
- ✅ Summary quality improves (if using custom model)

## Related Skills

- `hermes-agent`: General Hermes setup and configuration
- Multi-agent architecture patterns

## References

- Hermes documentation: Context management
- Model specifications: models.dev
- Analysis document: `~/.hermes/compression-prompt-analysis.md`
