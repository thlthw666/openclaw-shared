---
name: "scheduled-script-execution-with-deduplication"
description: "How to run automated maintenance scripts on a schedule while preventing duplicate executions through time-window and daily-flag checks. Use when you need to trigger periodic tasks (cleanup scripts, log consolidation, data processing, health checks) that should run once per day or at fixed intervals, and you want to avoid race conditions or redundant runs. Applies to cron-like automation, heartbeat monitoring, scheduled maintenance jobs, or any scenario where you're checking 'should I run this task now?' based on last-run timestamps and daily execution flags. Relevant keywords: scheduled tasks, deduplication, idempotent execution, time-based triggers, heartbeat checks, silent mode scripts, preventing duplicate runs, daily task limits, execution windows."
metadata: { "openclaw": { "emoji": "⏰" } }
---

# Scheduled Script Execution with Deduplication

Implement automated script execution with time-based and daily deduplication checks to prevent redundant runs while maintaining reliable periodic execution.

## When to use this skill

- You need to run maintenance or consolidation scripts automatically at intervals (e.g., every 4+ hours, once daily)
- You want to prevent duplicate executions when multiple triggers fire in quick succession
- You're implementing heartbeat monitoring or health checks that should respect execution windows
- You need idempotent task scheduling without external cron or job schedulers

## Steps

### 1. Define trigger conditions

Establish clear criteria for when the script should execute. Use compound conditions to prevent over-triggering:

```python
# Example trigger logic
should_execute = (
    time_since_last_run > MINIMUM_INTERVAL  # e.g., 4 hours
    and not executed_today                   # daily flag check
)
```

**Why this matters:** Single-condition checks (time-only or date-only) can lead to duplicate runs. Combining a minimum time window with a daily execution flag provides robust deduplication.

### 2. Implement execution with silent mode

Run the script in silent mode to avoid unnecessary output when no work is needed:

```bash
python3 /path/to/script.py --agent <agent-name> --silent
```

**Why this matters:** Silent mode allows the script to run its checks and exit cleanly without generating noise when there's nothing to do. The script should still log meaningful events but suppress routine "no work needed" messages.

### 3. Track execution state

Maintain execution metadata to support deduplication checks:

- **Last execution timestamp:** Record when the script last ran successfully
- **Daily execution flag:** Mark whether the script has run today (reset at midnight or on date change)
- **Execution log:** Write results to a persistent log file for audit trail

```python
# Example state tracking
execution_state = {
    "last_run": "2026-05-08T07:49:00Z",
    "last_run_date": "2026-05-08",
    "log_path": "/path/to/execution-log.md"
}
```

**Why this matters:** Persistent state enables accurate deduplication across process restarts and allows you to answer "when did this last run?" without parsing logs.

### 4. Handle trigger rejection gracefully

When trigger conditions aren't met, return a status indicator without executing:

```python
if not should_execute:
    return "HEARTBEAT_OK"  # or similar status
```

**Why this matters:** Rejected triggers are normal and expected. Returning a heartbeat status confirms the check ran successfully without implying an error occurred.

### 5. Implement internal context handling

Keep runtime details (session IDs, stats, internal paths) private from user-facing output:

```python
# Internal context (keep private)
session_key = "agent:name:subagent:uuid"
stats = {"runtime": "18s", "tokens": 762}

# User-facing output (clean)
"Script completed successfully"
```

**Why this matters:** Users care about task outcomes, not internal plumbing. Exposing session keys and runtime stats adds noise and can leak implementation details.

## Pitfalls and solutions

### ❌ Time-only deduplication
**Problem:** Checking only "has 4 hours passed?" allows multiple runs per day if the interval is shorter than 24 hours.

**Why it fails:** A 4-hour window means the script could run 6 times in a day (00:00, 04:00, 08:00, 12:00, 16:00, 20:00).

✅ **Solution:** Add a daily execution flag: `time_since_last_run > 4h AND not executed_today`. This limits execution to once per day while respecting the minimum interval.

### ❌ Treating silent mode as failure
**Problem:** Script runs in silent mode, produces no output, and is interpreted as having failed.

**Why it fails:** Silent mode is designed to suppress output when there's no actionable work. No output is success, not failure.

✅ **Solution:** Check the script's exit code, not its output. Exit code 0 = success, even with empty stdout. Log "no new work" as expected behavior, not an error.

### ❌ Exposing internal context to users
**Problem:** Returning session keys, token counts, or internal paths in user-facing messages.

**Why it fails:** Users don't need or want this information. It clutters the interface and can expose implementation details.

✅ **Solution:** Parse internal context privately. Extract the meaningful result (success/failure, what changed) and present only that. Use `NO_REPLY` for purely internal checks.

### ❌ Race conditions on rapid triggers
**Problem:** Multiple triggers fire within seconds of each other, all see "last run was 4+ hours ago," and all execute.

**Why it fails:** State updates aren't atomic. The first execution hasn't updated the "last run" timestamp before the second check reads it.

✅ **Solution:** Use file-based locking or atomic state updates. Alternatively, add a short grace period (e.g., reject triggers within 5 minutes of last run) to absorb rapid-fire checks.

## Key code and configuration

### Trigger condition check

```python
from datetime import datetime, timedelta

def should_execute_script(last_run_timestamp, last_run_date, min_interval_hours=4):
    """
    Determine if script should execute based on time window and daily flag.
    
    Args:
        last_run_timestamp: ISO 8601 timestamp of last execution
        last_run_date: Date string (YYYY-MM-DD) of last execution
        min_interval_hours: Minimum hours between executions
    
    Returns:
        bool: True if script should execute
    """
    now = datetime.now()
    today = now.strftime("%Y-%m-%d")
    
    # Check if already executed today
    if last_run_date == today:
        return False
    
    # Check if minimum interval has passed
    if last_run_timestamp:
        last_run = datetime.fromisoformat(last_run_timestamp)
        time_since_last = now - last_run
        if time_since_last < timedelta(hours=min_interval_hours):
            return False
    
    return True
```

### Silent execution wrapper

```python
import subprocess
import logging

def execute_silent_script(script_path, agent_name, log_path):
    """
    Execute script in silent mode and log results.
    
    Args:
        script_path: Path to the script to execute
        agent_name: Agent identifier for the script
        log_path: Path to write execution log
    
    Returns:
        dict: Execution result with status and output
    """
    cmd = [
        "python3",
        script_path,
        "--agent", agent_name,
        "--silent"
    ]
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60
        )
        
        success = result.returncode == 0
        
        # Log execution
        with open(log_path, "a") as f:
            f.write(f"\n## {datetime.now().isoformat()}\n")
            f.write(f"Command: {' '.join(cmd)}\n")
            f.write(f"Status: {'success' if success else 'failed'}\n")
            if result.stdout:
                f.write(f"Output: {result.stdout}\n")
            if result.stderr:
                f.write(f"Error: {result.stderr}\n")
        
        return {
            "success": success,
            "stdout": result.stdout,
            "stderr": result.stderr
        }
    
    except subprocess.TimeoutExpired:
        logging.error(f"Script execution timed out: {script_path}")
        return {"success": False, "error": "timeout"}
    except Exception as e:
        logging.error(f"Script execution failed: {e}")
        return {"success": False, "error": str(e)}
```

### State persistence

```python
import json
from pathlib import Path

class ExecutionState:
    """Manage execution state with atomic updates."""
    
    def __init__(self, state_file):
        self.state_file = Path(state_file)
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
    
    def load(self):
        """Load execution state from disk."""
        if not self.state_file.exists():
            return {
                "last_run": None,
                "last_run_date": None,
                "execution_count": 0
            }
        
        with open(self.state_file, "r") as f:
            return json.load(f)
    
    def save(self, state):
        """Save execution state atomically."""
        # Write to temp file, then rename (atomic on POSIX)
        temp_file = self.state_file.with_suffix(".tmp")
        with open(temp_file, "w") as f:
            json.dump(state, f, indent=2)
        temp_file.rename(self.state_file)
    
    def update_after_execution(self):
        """Update state after successful execution."""
        state = self.load()
        now = datetime.now()
        state["last_run"] = now.isoformat()
        state["last_run_date"] = now.strftime("%Y-%m-%d")
        state["execution_count"] = state.get("execution_count", 0) + 1
        self.save(state)
```

## Environment and prerequisites

- **Python:** 3.7+ (for subprocess.run with capture_output)
- **Filesystem:** Write access to state file and log directory
- **Permissions:** Execute permission on target script
- **Time sync:** System clock should be reasonably accurate for time-based checks

## Companion files

None. This skill is self-contained with inline code examples.