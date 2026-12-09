import os
from getpass import getpass
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg import sql

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')

DB_NAME = os.environ['DB_NAME']
APP_USER = os.environ['DB_USER']
APP_PASSWORD = os.environ['DB_PASSWORD']

ADMIN_PASSWORD = getpass('Contraseña del usuario postgres: ')


# ------------------------------------------------------------------------------
def connect_admin(dbname):
    return psycopg.connect(
        host=os.getenv('DB_HOST', 'localhost'),
        port=os.getenv('DB_PORT', '5432'),
        user='postgres',
        password=ADMIN_PASSWORD,
        dbname=dbname,
        autocommit=True,
    )


DATABASES = (DB_NAME,)

with connect_admin('postgres') as conn:
    if conn.execute('SELECT 1 FROM pg_roles WHERE rolname = %s', [APP_USER]).fetchone():
        print(f'El usuario "{APP_USER}" ya existe.')
    else:
        conn.execute(sql.SQL(
            'CREATE ROLE {} LOGIN PASSWORD {} '
            'NOSUPERUSER NOCREATEDB NOCREATEROLE CONNECTION LIMIT 20'
        ).format(sql.Identifier(APP_USER), sql.Literal(APP_PASSWORD)))
        print(f'Usuario "{APP_USER}" creado.')

    for name in DATABASES:
        if conn.execute('SELECT 1 FROM pg_database WHERE datname = %s', [name]).fetchone():
            print(f'La base "{name}" ya existe.')
        else:
            conn.execute(sql.SQL(
                "CREATE DATABASE {} OWNER {} ENCODING 'UTF8' TEMPLATE template0"
            ).format(sql.Identifier(name), sql.Identifier(APP_USER)))
            print(f'Base "{name}" creada.')

        conn.execute(sql.SQL('REVOKE ALL ON DATABASE {} FROM PUBLIC').format(sql.Identifier(name)))

for name in DATABASES:
    with connect_admin(name) as conn:
        conn.execute('REVOKE ALL ON SCHEMA public FROM PUBLIC')

print('Listo. Ahora ejecuta: venv\\Scripts\\python.exe manage.py migrate')
