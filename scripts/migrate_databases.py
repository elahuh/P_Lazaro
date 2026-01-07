#!/usr/bin/env python3
"""Run Django migrations sequentially for multiple DB names.

Usage:
  python scripts/migrate_databases.py db2 db3 db4
or set environment variable DB_MIGRATE_LIST="db2,db3,db4" and run:
  python scripts/migrate_databases.py

The script sets `DB_NAME` for each run and invokes `manage.py migrate` in a subprocess,
so Django settings will pick up the DB name from the environment for each invocation.
"""
import os
import sys
import subprocess
from pathlib import Path


def run_migrate_for(db_name: str):
    repo_root = Path(__file__).resolve().parents[1]
    env = os.environ.copy()
    env['DB_NAME'] = db_name
    print(f"\n=== Migrating database: {db_name} ===")
    try:
        subprocess.check_call([sys.executable, 'manage.py', 'migrate'], cwd=str(repo_root), env=env)
    except subprocess.CalledProcessError as exc:
        print(f"Migration failed for {db_name}: {exc}", file=sys.stderr)
        raise


def parse_db_list(argv):
    if len(argv) > 1:
        return argv[1:]
    env_list = os.getenv('DB_MIGRATE_LIST')
    if env_list:
        return [p.strip() for p in env_list.split(',') if p.strip()]
    default = os.getenv('DB_NAME')
    if default:
        return [default]
    print('No DB names provided. Pass DB names as args or set DB_MIGRATE_LIST or DB_NAME.', file=sys.stderr)
    sys.exit(1)


def main():
    dbs = parse_db_list(sys.argv)
    for db in dbs:
        run_migrate_for(db)


if __name__ == '__main__':
    main()
