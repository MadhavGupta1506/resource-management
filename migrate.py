#!/usr/bin/env python3
"""
Database migration helper script
Run migrations easily without remembering alembic commands
"""
import sys
import subprocess
from pathlib import Path

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent

def run_command(cmd):
    """Run a command and return the result."""
    print(f"\n→ Running: {' '.join(cmd)}\n")
    result = subprocess.run(cmd, cwd=PROJECT_ROOT)
    return result.returncode

def main():
    if len(sys.argv) < 2:
        print("""
Database Migration Helper
========================

Usage:
    python migrate.py upgrade      - Apply all pending migrations
    python migrate.py downgrade    - Rollback last migration
    python migrate.py current      - Show current migration
    python migrate.py history      - Show migration history
    python migrate.py create "msg" - Create new migration with message
    python migrate.py stamp        - Mark database as up-to-date without running migrations

Examples:
    python migrate.py upgrade
    python migrate.py create "Add user preferences table"
    python migrate.py downgrade
""")
        return 1

    action = sys.argv[1].lower()
    
    if action == "upgrade":
        return run_command(["python", "-m", "alembic", "upgrade", "head"])
    
    elif action == "downgrade":
        return run_command(["python", "-m", "alembic", "downgrade", "-1"])
    
    elif action == "current":
        return run_command(["python", "-m", "alembic", "current"])
    
    elif action == "history":
        return run_command(["python", "-m", "alembic", "history"])
    
    elif action == "create":
        if len(sys.argv) < 3:
            print("Error: Please provide a migration message")
            print('Example: python migrate.py create "Add new field"')
            return 1
        message = sys.argv[2]
        return run_command(["python", "-m", "alembic", "revision", "--autogenerate", "-m", message])
    
    elif action == "stamp":
        return run_command(["python", "-m", "alembic", "stamp", "head"])
    
    else:
        print(f"Unknown action: {action}")
        print("Valid actions: upgrade, downgrade, current, history, create, stamp")
        return 1

if __name__ == "__main__":
    sys.exit(main())
