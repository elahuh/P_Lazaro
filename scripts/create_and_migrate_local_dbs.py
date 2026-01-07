#!/usr/bin/env python3
"""Create local MySQL databases and run Django migrations for each.

This script attempts to connect to the MySQL server specified by environment
variables (`DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`) and create the
requested database names. After creating each DB it runs `manage.py migrate`
with `DB_NAME` set to that database name so Django will create the tables.

Usage:
  python scripts/create_and_migrate_local_dbs.py db1 db2 db3

If no DB names are given, the script will use the current `DB_NAME` (if set),
or default to `myproject_db`, `db2`, `db3`, `db4`.

Notes:
- The connecting user must have permission to create databases (local root user
  or a user with CREATE DATABASE privilege).
- If you don't have a reachable MySQL server, start one with Docker using:
    docker run --name local-mysql -e MYSQL_ROOT_PASSWORD=secret -e MYSQL_DATABASE=myproject_db -p 3306:3306 -d mysql:8 --default-authentication-plugin=mysql_native_password
  Then set DB_HOST=127.0.0.1 DB_PORT=3306 DB_USER=root DB_PASSWORD=secret

"""
import os
import sys
import subprocess
from typing import List

try:
    import pymysql
except Exception:  # pragma: no cover - helpful runtime message
    print('Missing dependency: pymysql. Install with `pip install pymysql`.', file=sys.stderr)
    raise


DEFAULT_DBS = ['myproject_db', 'db2', 'db3', 'db4']


def parse_db_list(argv: List[str]) -> List[str]:
    if len(argv) > 1:
        return argv[1:]
    env_name = os.getenv('DB_NAME')
    if env_name:
        return [env_name]
    return DEFAULT_DBS


def create_database(conn_params, name: str):
    conn = pymysql.connect(
        host=conn_params['host'],
        port=int(conn_params.get('port', 3306)),
        user=conn_params['user'],
        password=conn_params.get('password', ''),
        charset='utf8mb4',
        autocommit=True,
    )
    try:
        with conn.cursor() as cur:
            sql = f"CREATE DATABASE IF NOT EXISTS `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
            print('Executing:', sql)
            cur.execute(sql)
    finally:
        conn.close()


def run_migrate(db_name: str):
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = os.environ.copy()
    env['DB_NAME'] = db_name
    print(f"\n=== Running migrations for: {db_name} ===")
    subprocess.check_call([sys.executable, 'manage.py', 'migrate'], cwd=repo_root, env=env)


def main(argv):
    dbs = parse_db_list(argv)
    host = os.getenv('DB_HOST', '127.0.0.1')
    port = os.getenv('DB_PORT', '3306')
    user = os.getenv('DB_USER', 'root')
    password = os.getenv('DB_PASSWORD', '')

    conn_params = {'host': host, 'port': port, 'user': user, 'password': password}

    print('Using MySQL server at', f"{host}:{port}", 'as user', user)

    for db in dbs:
        try:
            create_database(conn_params, db)
            print(f"Database '{db}' created or already exists.")
        except Exception as exc:
            print(f"Failed to create database '{db}': {exc}", file=sys.stderr)
            print('If you intended to use Docker to run MySQL, start it and retry.', file=sys.stderr)
            sys.exit(1)

    # Run migrations for each DB
    for db in dbs:
        try:
            run_migrate(db)
        except subprocess.CalledProcessError as exc:
            print(f"Migrations failed for {db}: {exc}", file=sys.stderr)
            sys.exit(1)


if __name__ == '__main__':
    main(sys.argv)
