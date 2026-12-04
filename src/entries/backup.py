"""S52: all entries as one JSON file, and adding them back from such a file."""

from datetime import date, datetime, time

from django.db import transaction

from .models import Entry, Subtask, Tag

VERSION = 1
MAX_BYTES = 1_000_000  # 1 MB is thousands of entries; larger files are refused unread


class BackupError(ValueError):
    """The file is not a backup this app can read; nothing was saved."""


def export_entries():
    """Every entry with its tags and steps; dates and times as ISO text."""
    entries = Entry.objects.prefetch_related('tags', 'subtasks').order_by('created_at', 'id')
    return {
        'app': 'notes-todos',
        'version': VERSION,
        'entries': [
            {
                'title': e.title,
                'note': e.note,
                'summary': e.summary,
                'done': e.done,
                'done_at': _iso(e.done_at),
                'due_date': _iso(e.due_date),
                'due_time': _iso(e.due_time),
                'priority': e.priority,
                'repeat': e.repeat,
                'pinned': e.pinned,
                'tags': [t.name for t in e.tags.all()],
                'ai_priority': e.ai_priority,
                'ai_tags': e.ai_tags,
                'created_at': _iso(e.created_at),
                'subtasks': [
                    {'title': s.title, 'done': s.done, 'order': s.order}
                    for s in e.subtasks.all()
                ],
            }
            for e in entries
        ],
    }


def import_entries(data):
    """Add the entries of a backup; check everything first, then save in one transaction.

    Nothing is deleted or overwritten. Returns how many entries were added.
    """
    if not isinstance(data, dict) or data.get('app') != 'notes-todos':
        raise BackupError('This is not a Notes & Todos backup.')
    if data.get('version') != VERSION:
        raise BackupError('This backup was made by another version of the app.')
    items = data.get('entries')
    if not isinstance(items, list):
        raise BackupError('The backup has no list of entries.')
    cleaned = [_clean_entry(item, n) for n, item in enumerate(items, start=1)]
    with transaction.atomic():
        for fields, tags, steps, created_at in cleaned:
            entry = Entry.objects.create(**fields)
            if created_at:  # auto_now_add ignores a given value, so set it afterwards
                Entry.objects.filter(pk=entry.pk).update(created_at=created_at)
            entry.tags.set([Tag.objects.get_or_create(name=name)[0] for name in tags])
            Subtask.objects.bulk_create(Subtask(entry=entry, **step) for step in steps)
    return len(cleaned)


def _iso(value):
    return value.isoformat() if value is not None else None


def _clean_entry(item, n):
    def fail(what):
        raise BackupError(f'Entry {n}: {what}.')

    if not isinstance(item, dict):
        fail('not an object')
    title = item.get('title')
    if not isinstance(title, str) or not title.strip() or len(title) > 200:
        fail('the title must be 1-200 characters')
    fields = {'title': title.strip()}
    for key in ('note', 'summary'):
        value = item.get(key, '')
        if not isinstance(value, str):
            fail(f'{key} must be text')
        fields[key] = value
    for key in ('done', 'pinned', 'ai_priority', 'ai_tags'):
        value = item.get(key, False)
        if not isinstance(value, bool):
            fail(f'{key} must be true or false')
        fields[key] = value
    priority = item.get('priority', Entry.Priority.MEDIUM)
    if priority not in Entry.Priority.values:
        fail('priority must be low, medium or high')
    fields['priority'] = priority
    repeat = item.get('repeat', Entry.Repeat.NONE)
    if repeat not in Entry.Repeat.values:
        fail('repeat must be none, daily, weekly or monthly')
    fields['repeat'] = repeat
    parsers = {'due_date': date, 'due_time': time, 'done_at': datetime}
    for key, kind in parsers.items():
        fields[key] = _parse(item.get(key), kind, lambda: fail(f'{key} is not a valid ISO value'))
    if fields['done_at'] is not None and fields['done_at'].tzinfo is None:
        fail('done_at needs a time zone')
    created_at = _parse(item.get('created_at'), datetime, lambda: fail('created_at is not valid'))
    if created_at is not None and created_at.tzinfo is None:
        fail('created_at needs a time zone')

    tags = item.get('tags', [])
    if not isinstance(tags, list) or not all(isinstance(t, str) for t in tags):
        fail('tags must be a list of text')
    names = []
    for raw in tags:
        name = raw.strip().lower()
        if len(name) > Tag.MAX_LENGTH:
            fail(f'a tag is longer than {Tag.MAX_LENGTH} characters')
        if name and name not in names:
            names.append(name)

    steps = item.get('subtasks', [])
    if not isinstance(steps, list):
        fail('subtasks must be a list')
    cleaned_steps = []
    for step in steps:
        if not isinstance(step, dict):
            fail('a step is not an object')
        step_title, done, order = step.get('title'), step.get('done', False), step.get('order', 0)
        if not isinstance(step_title, str) or not step_title.strip() or len(step_title) > Subtask.MAX_LENGTH:
            fail('a step title must be 1-200 characters')
        if not isinstance(done, bool) or type(order) is not int or order < 0:
            fail('a step has a bad done or order value')
        cleaned_steps.append({'title': step_title.strip(), 'done': done, 'order': order})
    return fields, names, cleaned_steps, created_at


def _parse(value, kind, fail):
    if value is None:
        return None
    if not isinstance(value, str):
        fail()
    try:
        return kind.fromisoformat(value)
    except ValueError:
        fail()
