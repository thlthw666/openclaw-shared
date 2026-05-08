#!/usr/bin/env python3
"""
OpenClaw Health Check
Comprehensive system health monitoring script.
"""

import json
import subprocess
import sys
from pathlib import Path
from datetime import datetime

CONFIG_PATH = Path.home() / ".openclaw" / "openclaw.json"


class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    RESET = '\033[0m'


def print_status(category, status, message):
    """Print formatted status."""
    color = Colors.GREEN if status == "OK" else Colors.YELLOW if status == "WARN" else Colors.RED
    symbol = "✅" if status == "OK" else "⚠️" if status == "WARN" else "❌"
    print(f"{symbol} {category:20} [{color}{status:4}{Colors.RESET}] {message}")


def check_gateway_status():
    """Check if gateway is running."""
    try:
        result = subprocess.run(['openclaw', 'status'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            return True, "Gateway is running"
        else:
            return False, "Gateway not responding"
    except Exception as e:
        return False, f"Error: {str(e)}"


def check_config_valid():
    """Validate configuration."""
    try:
        result = subprocess.run(['openclaw', 'doctor', '--non-interactive'],
                              capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            return True, "Configuration valid"
        else:
            return False, "Configuration errors detected"
    except Exception as e:
        return False, f"Error: {str(e)}"


def check_disk_space():
    """Check available disk space."""
    try:
        result = subprocess.run(['df', '-h', str(Path.home() / '.openclaw')],
                              capture_output=True, text=True)
        lines = result.stdout.strip().split('\n')
        if len(lines) > 1:
            parts = lines[1].split()
            usage = parts[4].rstrip('%')
            if int(usage) < 80:
                return True, f"Disk usage: {usage}%"
            elif int(usage) < 90:
                return None, f"Disk usage: {usage}% (Warning)"
            else:
                return False, f"Disk usage: {usage}% (Critical)"
    except Exception as e:
        return False, f"Error: {str(e)}"


def check_backup_exists():
    """Check if recent backup exists."""
    backup_dir = Path.home() / ".openclaw" / "backups"
    if not backup_dir.exists():
        return None, "No backup directory"
    
    backups = sorted(backup_dir.glob("*.backup.*"))
    if not backups:
        return None, "No backups found"
    
    latest = backups[-1]
    # Check if backup is within last 7 days
    try:
        timestamp = latest.name.split('.')[-1]
        backup_date = datetime.strptime(timestamp, "%Y%m%d_%H%M%S")
        days_old = (datetime.now() - backup_date).days
        if days_old <= 7:
            return True, f"Recent backup: {latest.name}"
        else:
            return None, f"Backup {days_old} days old"
    except:
        return None, f"Backup exists but date unclear"


def check_agents_config():
    """Check agent configuration."""
    try:
        with open(CONFIG_PATH, 'r') as f:
            config = json.load(f)
        
        agents = config.get('agents', {})
        agent_list = agents.get('list', [])
        
        if not agent_list:
            return False, "No agents configured"
        
        # Check each agent has required fields
        issues = []
        for agent in agent_list:
            if 'id' not in agent:
                issues.append("Missing agent ID")
            if 'model' not in agent:
                issues.append(f"Agent {agent.get('id', '?')} missing model")
        
        if issues:
            return False, f"Issues: {', '.join(issues[:3])}"
        
        return True, f"{len(agent_list)} agents configured"
    except Exception as e:
        return False, f"Error reading config: {str(e)}"


def check_channel_config():
    """Check channel security configuration."""
    try:
        with open(CONFIG_PATH, 'r') as f:
            config = json.load(f)
        
        channels = config.get('channels', {})
        
        warnings = []
        for channel_name, channel_config in channels.items():
            if 'allowFrom' not in channel_config:
                warnings.append(f"{channel_name} has no allowFrom restriction")
        
        if warnings:
            return None, f"Warnings: {', '.join(warnings[:2])}"
        
        return True, "Channels properly secured"
    except Exception as e:
        return False, f"Error: {str(e)}"


def main():
    print(f"\n{Colors.BLUE}╔════════════════════════════════════════╗{Colors.RESET}")
    print(f"{Colors.BLUE}║     OpenClaw Health Check Report       ║{Colors.RESET}")
    print(f"{Colors.BLUE}╚════════════════════════════════════════╝{Colors.RESET}\n")
    
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    checks = [
        ("Gateway Status", check_gateway_status),
        ("Config Valid", check_config_valid),
        ("Disk Space", check_disk_space),
        ("Agents Config", check_agents_config),
        ("Channel Security", check_channel_config),
        ("Backup Status", check_backup_exists),
    ]
    
    issues = []
    for name, check_func in checks:
        result = check_func()
        if result[0] is True:
            print_status(name, "OK", result[1])
        elif result[0] is False:
            print_status(name, "FAIL", result[1])
            issues.append(f"{name}: {result[1]}")
        else:
            print_status(name, "WARN", result[1])
    
    print(f"\n{'─' * 50}")
    
    if issues:
        print(f"\n{Colors.RED}❌ {len(issues)} issue(s) found:{Colors.RESET}")
        for issue in issues:
            print(f"   • {issue}")
        print(f"\nRun 'openclaw doctor' for detailed diagnostics.")
        sys.exit(1)
    else:
        print(f"\n{Colors.GREEN}✅ All checks passed!{Colors.RESET}")
        sys.exit(0)


if __name__ == "__main__":
    main()
