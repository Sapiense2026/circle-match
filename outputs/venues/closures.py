"""Source-reviewed closures, separate from immutable facility and tariff history."""
from datetime import date
from functools import lru_cache
import json
from pathlib import Path
from urllib.parse import urlsplit

CLOSURE_PATH = Path(__file__).resolve().parent / 'catalogs' / 'closure_reviews.json'


def validate(entries):
    if not isinstance(entries, list):
        raise ValueError('Venue closures must be a list')
    result = {}
    for entry in entries:
        ident = entry.get('id')
        if not isinstance(ident, str) or not ident or ident in result:
            raise ValueError('Missing or duplicate venue closure id')
        date.fromisoformat(entry['checked_at'])
        if not isinstance(entry.get('summary'), str) or not entry['summary'].strip():
            raise ValueError('Missing closure description: ' + ident)
        url = urlsplit(entry['source_url'])
        if url.scheme != 'https' or not url.hostname or url.username or url.password:
            raise ValueError('Unsafe closure source URL')
        result[ident] = entry
    return result


@lru_cache(maxsize=1)
def load(modified):
    return validate(json.loads(CLOSURE_PATH.read_text(encoding='utf-8')))


def attach(rows):
    reviews = load(CLOSURE_PATH.stat().st_mtime_ns)
    if set(reviews) - {row['id'] for row in rows}:
        raise ValueError('Closure references unknown venue')
    result = []
    for row in rows:
        entry = reviews.get(row['id'])
        if entry:
            source = dict(title='公式休館案内（' + entry['checked_at'] + '確認）', url=entry['source_url'])
            sources = list(row['sources'])
            if source not in sources:
                sources.append(source)
            row = dict(row, availability_status='SUSPENDED', availability_note=entry['summary'],
                       availability_checked_at=entry['checked_at'], sources=sources)
        result.append(row)
    return result
