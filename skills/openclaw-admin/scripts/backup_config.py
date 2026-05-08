#!/usr/bin/env python3
"""
OpenClaw Configuration Backup
Automated backup utility for OpenClaw configuration.
"""

import json
import shutil
import tarfile
from datetime import datetime
from pathlib import Path

CONFIG_PATH = Path.home() / ".openclaw" / "openclaw.json"
OPENCLAW_DIR = Path.home() / ".openclaw"
BACKUP_DIR = Path.home() / ".openclaw" / "backups"


def backup_config_only():
    """Backup just the configuration file."""
    BACKUP_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = BACKUP_DIR / f"openclaw-config-backup-{timestamp}.json"
    shutil.copy2(CONFIG_PATH, backup_path)
    print(f"✅ Config backup: {backup_path}")
    return backup_path


def backup_full():
    """Create full backup of entire .openclaw directory."""
    BACKUP_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d")
    backup_path = BACKUP_DIR / f"openclaw-full-backup-{timestamp}.tar.gz"
    
    with tarfile.open(backup_path, "w:gz") as tar:
        tar.add(OPENCLAW_DIR, arcname=".openclaw")
    
    print(f"✅ Full backup: {backup_path}")
    
    # Calculate size
    size_mb = backup_path.stat().st_size / (1024 * 1024)
    print(f"   Size: {size_mb:.1f} MB")
    
    return backup_path


def backup_agents():
    """Backup agents configuration."""
    agents_dir = OPENCLAW_DIR / "agents"
    if not agents_dir.exists():
        print("⚠️  No agents directory found")
        return None
    
    BACKUP_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = BACKUP_DIR / f"agents-config-backup-{timestamp}.tar.gz"
    
    try:
        with tarfile.open(backup_path, "w:gz") as tar:
            tar.add(agents_dir, arcname="agents")
        print(f"✅ Agents backup: {backup_path}")
        return backup_path
    except PermissionError as e:
        print(f"⚠️  Agents backup skipped (permission): {e}")
        return None
    except Exception as e:
        print(f"⚠️  Agents backup failed: {e}")
        return None


def cleanup_old_backups(keep_days=30):
    """Remove backups older than specified days."""
    if not BACKUP_DIR.exists():
        return
    
    cutoff = datetime.now().timestamp() - (keep_days * 24 * 60 * 60)
    removed = 0
    
    for backup_file in BACKUP_DIR.iterdir():
        if backup_file.is_file() and backup_file.stat().st_mtime < cutoff:
            backup_file.unlink()
            removed += 1
    
    if removed > 0:
        print(f"🗑️  Cleaned up {removed} old backup(s)")


def main():
    print(f"\n📦 OpenClaw Backup Utility")
    print(f"{'─' * 40}\n")
    
    if not CONFIG_PATH.exists():
        print(f"❌ Config not found: {CONFIG_PATH}")
        return
    
    # Always backup config
    backup_config_only()
    
    # Backup agents if exists
    backup_agents()
    
    # Weekly full backup (only on Sundays or if no full backup this week)
    today = datetime.now()
    if today.weekday() == 6:  # Sunday
        print("\n📦 Creating weekly full backup...")
        backup_full()
    
    # Cleanup old backups
    cleanup_old_backups()
    
    print(f"\n✅ Backup complete!")
    print(f"   Location: {BACKUP_DIR}")


if __name__ == "__main__":
    main()
