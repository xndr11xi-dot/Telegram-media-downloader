"""Private download markers and explicit, local CSV library exports."""
import csv
from datetime import datetime, timezone
import os
from pathlib import Path
import re
import tempfile
import threading
from local_data import read_json, write_json

ACTIVITY_FILE = str(Path(__file__).resolve().parent / '.telegram-downloader' / 'library.local.json')
_lock = threading.RLock()


def activity_key(channel_id, topic_id=None):
    return f'{channel_id}:{topic_id if topic_id is not None else "all"}'


def _utc(value):
    if not isinstance(value, datetime):
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat(timespec='seconds')


def _private_path():
    target = Path(ACTIVITY_FILE)
    if target.parent.is_symlink() or target.is_symlink():
        raise ValueError('Invalid library activity path')
    return target


def load_activity():
    with _lock:
        data = read_json(_private_path(), {})
        result = {}
        for key, value in data.items():
            if not isinstance(key, str) or not isinstance(value, dict) or value.get('saved') is not True:
                continue
            stamp = value.get('latest_message_utc')
            try:
                stamp = _utc(datetime.fromisoformat(stamp)) if isinstance(stamp, str) else None
            except (ValueError, OverflowError):
                stamp = None
            result[key] = dict(saved=True, latest_message_utc=stamp)
        return result


def record_saved(channel_id, topic_id, message_date):
    """Record only committed media, irrespective of duplicate checks or sync state."""
    with _lock:
        target = _private_path()
        data = load_activity()
        key = activity_key(channel_id, topic_id)
        old = data.get(key)
        stamp = _utc(message_date)
        previous = old.get('latest_message_utc') if old else None
        if previous is not None and (stamp is None or previous > stamp):
            stamp = previous
        row = dict(saved=True, latest_message_utc=stamp)
        if old != row:
            target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            target.parent.chmod(0o700)
            data[key] = row
            write_json(str(target), data)
        return dict(channel_id=channel_id, topic_id=topic_id, **row)


def scan_local_activity(base, channel_id, topic_ids, forum):
    """Read only app-named files in this source's existing destination; no renames."""
    result = {}
    if os.path.islink(base) or not os.path.isdir(base):
        return result
    folders = []
    if forum:
        allowed = set(topic_ids)
        with os.scandir(base) as entries:
            for entry in entries:
                match = re.search(r'_(\d+)$', entry.name)
                if match and int(match[1]) in allowed and entry.is_dir(follow_symlinks=False):
                    folders.append((entry.path, int(match[1])))
    else:
        folders.append((base, None))
    for folder, topic_id in folders:
        latest, found = None, False
        with os.scandir(folder) as entries:
            for entry in entries:
                match = re.fullmatch(r'\d+(?:_(\d{4}-\d{2}-\d{2}))?\.[^.]+', entry.name)
                if not match or entry.name.endswith('.part') or not entry.is_file(follow_symlinks=False):
                    continue
                found = True
                if match[1]:
                    try:
                        day = datetime.strptime(match[1], '%Y-%m-%d').date().isoformat()
                    except ValueError:
                        continue
                    latest = max(latest or day, day)
        if found:
            key = activity_key(channel_id, topic_id)
            previous = result.get(key, {}).get('latest_message_utc')
            result[key] = dict(saved=True, latest_message_utc=max(previous or latest, latest) if latest else previous)
    return result


def _kind(channel):
    entity = channel.entity
    return ('forum' if getattr(entity, 'forum', False) else
            'channel' if getattr(entity, 'broadcast', False) else 'group')


def channel_rows(channels, activity):
    rows = []
    for channel in channels:
        markers = [value for key, value in activity.items() if key.startswith(f'{channel.id}:') and value.get('saved')]
        dates = [value['latest_message_utc'] for value in markers if value.get('latest_message_utc')]
        marker = dict(saved=bool(markers), latest_message_utc=max(dates) if dates else None)
        rows.append(dict(channel_id=channel.id, name=channel.name, kind=_kind(channel),
            downloaded=bool(marker.get('saved')), latest_saved_message_utc=marker.get('latest_message_utc') or ''))
    return rows


def topic_rows(channel, topics, activity):
    rows = []
    for label, topic_id in topics.items():
        suffix = f' [{topic_id}]'
        title = label[:-len(suffix)] if label.endswith(suffix) else label
        marker = activity.get(activity_key(channel.id, topic_id), {})
        rows.append(dict(channel_id=channel.id, channel_name=channel.name, topic_id=topic_id,
            topic_name=title, downloaded=bool(marker.get('saved')),
            latest_saved_message_utc=marker.get('latest_message_utc') or ''))
    return rows


def write_csv(path, rows):
    """Excel-friendly UTF-8; protect names against spreadsheet formula execution."""
    if not rows:
        raise ValueError('No loaded rows to export')
    target = Path(path)
    if target.is_symlink():
        raise ValueError('Export must not replace a symbolic link')
    fd, temporary = tempfile.mkstemp(prefix='.telegram-export-', suffix='.tmp', dir=str(target.resolve().parent))
    try:
        with os.fdopen(fd, 'w', encoding='utf-8-sig', newline='') as output:
            writer = csv.DictWriter(output, fieldnames=list(rows[0]))
            writer.writeheader()
            for row in rows:
                safe = {key: ("'" + value if isinstance(value, str) and
                    value.lstrip().startswith(('=', '+', '-', '@', '\t', '\r', '\n')) else value)
                    for key, value in row.items()}
                writer.writerow(safe)
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, target)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
