"""Explicit local CSV exports of loaded channel and topic lists."""
import csv
import os
from pathlib import Path
import tempfile


def _kind(channel):
    entity = channel.entity
    return ('forum' if getattr(entity, 'forum', False) else
            'channel' if getattr(entity, 'broadcast', False) else 'group')


def channel_rows(channels):
    return [dict(channel_id=channel.id, name=channel.name, kind=_kind(channel)) for channel in channels]


def topic_rows(channel, topics):
    rows = []
    for label, topic_id in topics.items():
        suffix = f' [{topic_id}]'
        title = label[:-len(suffix)] if label.endswith(suffix) else label
        rows.append(dict(channel_id=channel.id, channel_name=channel.name, topic_id=topic_id, topic_name=title))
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
