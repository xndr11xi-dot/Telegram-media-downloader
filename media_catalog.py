"""Private video identities and explicit review choices; no Telegram credentials."""
import errno
import hashlib
import os
from pathlib import Path
import sqlite3
import stat
from collections import defaultdict

CATALOG_FILE = str(Path(__file__).resolve().parent / '.telegram-downloader' / 'media-catalog.sqlite3')
VIDEO_EXTENSIONS = {'.mp4', '.mkv', '.mov', '.webm', '.m4v', '.avi', '.mpeg', '.mpg', '.3gp', '.mts', '.ts'}


class CatalogError(OSError):
    pass


def _error(error):
    code = getattr(error, 'sqlite_errorcode', None)
    full = (type(code) is int and code & 255 == getattr(sqlite3, 'SQLITE_FULL', 13))
    # Python 3.8 does not expose sqlite_errorcode. Never include this text in logs.
    full = full or 'database or disk is full' in str(error).lower()
    return CatalogError(errno.ENOSPC if full else getattr(error, 'errno', None) or errno.EIO,
                        'Private media catalog unavailable')


def _fingerprint(path):
    info = os.stat(path, follow_symlinks=False)
    if not stat.S_ISREG(info.st_mode) or info.st_size <= 0:
        return None
    return info.st_size, info.st_mtime_ns, info.st_ctime_ns, info.st_ino, info.st_dev


class VideoCatalog:
    """One folder's inventory. Only a completed, size-checked save earns an ID."""
    def __init__(self, channel_id, topic_id, folder, path=None):
        self.folder = os.path.realpath(folder)
        self.scope = hashlib.sha256(os.fsencode(f'{channel_id}:{topic_id}:{os.path.normcase(self.folder)}')).hexdigest()
        self.connection = None
        self.records = {}
        self.files = {}
        self.decisions = {}
        self.by_size = defaultdict(set)
        self.by_document = defaultdict(set)
        try:
            target = Path(path or CATALOG_FILE)
            if target.parent.is_symlink():
                raise ValueError('Invalid catalog directory')
            target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            target.parent.chmod(0o700)
            for suffix in ('', '-journal', '-wal', '-shm'):
                candidate = Path(str(target) + suffix)
                if candidate.is_symlink():
                    raise ValueError('Invalid catalog file')
                if candidate.exists():
                    info = candidate.stat()
                    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                        raise ValueError('Invalid catalog file')
            fd = os.open(target, os.O_CREAT | os.O_WRONLY | getattr(os, 'O_NOFOLLOW', 0), 0o600)
            try:
                if os.fstat(fd).st_nlink != 1:
                    raise ValueError('Invalid catalog file')
            finally:
                os.close(fd)
            target.chmod(0o600)
            self.connection = sqlite3.connect(str(target), timeout=1)
            with self.connection:
                self.connection.execute('CREATE TABLE IF NOT EXISTS videos ('
                    'scope TEXT NOT NULL, name TEXT NOT NULL, document TEXT NOT NULL, '
                    'size INTEGER NOT NULL, modified INTEGER NOT NULL, changed INTEGER NOT NULL, inode TEXT NOT NULL, '
                    'device TEXT NOT NULL, PRIMARY KEY(scope, name))')
                self.connection.execute('CREATE TABLE IF NOT EXISTS choices ('
                    'scope TEXT NOT NULL, message INTEGER NOT NULL, document TEXT NOT NULL, '
                    'size INTEGER NOT NULL, choice TEXT NOT NULL, '
                    'PRIMARY KEY(scope, message, document, size))')
            for name, document, size, modified, changed, inode, device in self.connection.execute(
                    'SELECT name, document, size, modified, changed, inode, device FROM videos WHERE scope=?', (self.scope,)):
                # A local database must never supply a path outside this folder.
                if name and Path(name).name == name and name not in ('.', '..'):
                    self.records[name] = (document, (size, modified, changed, int(inode), int(device)))
                    self.by_document[(document, size)].add(name)
            for message, document, size, choice in self.connection.execute(
                    'SELECT message, document, size, choice FROM choices WHERE scope=?', (self.scope,)):
                if choice in ('skip', 'download'):
                    self.decisions[(message, document, size)] = choice
            with os.scandir(self.folder) as entries:
                for entry in entries:
                    if (Path(entry.name).suffix.lower() in VIDEO_EXTENSIONS or entry.name in self.records):
                        try:
                            fingerprint = _fingerprint(entry.path)
                        except FileNotFoundError:
                            continue
                        if fingerprint is not None:
                            self.files[entry.name] = fingerprint
                            self.by_size[fingerprint[0]].add(entry.name)
        except (OSError, sqlite3.Error, ValueError) as error:
            self.close()
            raise _error(error) from error

    def _current(self, name):
        try:
            fingerprint = _fingerprint(os.path.join(self.folder, name))
        except FileNotFoundError:
            fingerprint = None
        except OSError as error:
            raise _error(error) from error
        old = self.files.get(name)
        if old is not None:
            self.by_size[old[0]].discard(name)
        if fingerprint is None:
            self.files.pop(name, None)
        else:
            self.files[name] = fingerprint
            self.by_size[fingerprint[0]].add(name)
        return fingerprint

    def exact(self, document, size):
        key = str(document), size
        for name in tuple(self.by_document.get(key, ())):
            _saved_id, fingerprint = self.records[name]
            if self._current(name) == fingerprint:
                return name
            # A deleted/replaced/edited file cannot prove this video is saved.
            del self.records[name]
            self.by_document[key].discard(name)
        return None

    def same_size(self, size):
        matches = []
        for name in tuple(self.by_size.get(size, ())):
            current = self._current(name)
            if current is not None and current[0] == size:
                matches.append(name)
        return tuple(sorted(matches))

    def remember(self, document, size, filename):
        if Path(filename).name != filename:
            raise CatalogError(errno.EINVAL, 'Invalid catalog filename')
        fingerprint = self._current(filename)
        if fingerprint is None or fingerprint[0] != size:
            return False
        # Preserve current-run knowledge even if a later disk write fails.
        old = self.records.get(filename)
        if old is not None:
            self.by_document[(old[0], old[1][0])].discard(filename)
        self.records[filename] = str(document), fingerprint
        self.by_document[(str(document), size)].add(filename)
        try:
            with self.connection:
                self.connection.execute('INSERT OR REPLACE INTO videos VALUES (?,?,?,?,?,?,?,?)',
                    (self.scope, filename, str(document), fingerprint[0], fingerprint[1], fingerprint[2],
                     str(fingerprint[3]), str(fingerprint[4])))
        except sqlite3.Error as error:
            raise _error(error) from error
        return True

    def choice(self, message, document, size):
        return self.decisions.get((message, str(document), size))

    def choose(self, message, document, size, choice):
        if choice not in ('skip', 'download'):
            raise ValueError('Invalid review choice')
        try:
            with self.connection:
                self.connection.execute('INSERT OR REPLACE INTO choices VALUES (?,?,?,?,?)',
                    (self.scope, message, str(document), size, choice))
        except sqlite3.Error as error:
            raise _error(error) from error
        self.decisions[(message, str(document), size)] = choice

    def close(self):
        if self.connection is not None:
            self.connection.close()
            self.connection = None
