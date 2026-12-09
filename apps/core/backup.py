import glob
import os
import re
import shutil
import subprocess  # nosec B404
import zipfile
from datetime import datetime
from pathlib import Path

from django.conf import settings

FOLDER = re.compile(r'^respaldo-\d{8}-\d{6}$')
DUMP, FILES = 'base.dump', 'archivos.zip'
TIMEOUT_SECONDS = 15 * 60


# ------------------------------------------------------------------------------
class BackupError(Exception):
    pass


# ------------------------------------------------------------------------------
def pg_tool(name):
    executable = name + ('.exe' if os.name == 'nt' else '')
    if settings.PG_BIN_DIR:
        candidate = Path(settings.PG_BIN_DIR) / executable
        if candidate.exists():
            return str(candidate)
    found = shutil.which(name)
    if found:
        return found
    installed = sorted(glob.glob(f'C:/Program Files/PostgreSQL/*/bin/{executable}'),
                       key=lambda path: int(Path(path).parent.parent.name) if Path(path).parent.parent.name.isdigit() else 0,
                       reverse=True)
    if installed:
        return installed[0]
    raise BackupError(f'No se encontró {name}. Instala PostgreSQL o indica su carpeta bin en PG_BIN_DIR (.env).')


def _database(alias='default'):
    db = settings.DATABASES[alias]
    args = ['-h', db.get('HOST') or 'localhost', '-p', str(db.get('PORT') or 5432), '-U', db['USER']]
    env = {**os.environ, 'PGPASSWORD': db.get('PASSWORD') or ''}
    return db['NAME'], args, env


def _run(command, env):
    result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=TIMEOUT_SECONDS)  # nosec B603
    if result.returncode != 0:
        raise BackupError(f'{Path(command[0]).stem} terminó con error: {result.stderr.strip()[-400:]}')


def backups(directory=None):
    directory = Path(directory or settings.BACKUP_DIR)
    if not directory.exists():
        return []
    return sorted(path for path in directory.iterdir() if path.is_dir() and FOLDER.match(path.name))


def prune(keep=None, directory=None):
    keep = settings.BACKUP_KEEP if keep is None else keep
    folders = backups(directory)
    removed = folders[:-keep] if keep > 0 else folders
    for folder in removed:
        shutil.rmtree(folder)
    return removed


def zip_media(target, media_root=None):
    media_root = Path(media_root or settings.MEDIA_ROOT)
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as archive:
        if media_root.exists():
            for path in sorted(media_root.rglob('*')):
                if path.is_file():
                    archive.write(path, path.relative_to(media_root).as_posix())


def make_backup(now=None, alias='default'):
    now = now or datetime.now()
    folder = Path(settings.BACKUP_DIR) / f'respaldo-{now:%Y%m%d-%H%M%S}'
    folder.mkdir(parents=True, exist_ok=False)
    try:
        name, args, env = _database(alias)
        _run([pg_tool('pg_dump'), '-Fc', *args, '-f', str(folder / DUMP), name], env)
        zip_media(folder / FILES)
    except Exception:
        shutil.rmtree(folder, ignore_errors=True)
        raise
    prune()
    return folder


def restore(folder, alias='default', media_root=None):
    folder = Path(folder)
    dump, files = folder / DUMP, folder / FILES
    if not dump.exists():
        raise BackupError(f'La carpeta {folder} no tiene {DUMP}: no es un respaldo de Maestro Sombra.')
    name, args, env = _database(alias)
    _run([pg_tool('pg_restore'), '--clean', '--if-exists', '--no-owner', *args, '-d', name, str(dump)], env)
    if files.exists():
        media_root = Path(media_root or settings.MEDIA_ROOT)
        with zipfile.ZipFile(files) as archive:
            for member in archive.namelist():
                target = (media_root / member).resolve()
                if not target.is_relative_to(media_root.resolve()):
                    raise BackupError(f'El archivo {member} del respaldo apunta fuera de la carpeta de archivos.')
            archive.extractall(media_root)
