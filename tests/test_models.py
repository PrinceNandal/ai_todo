import datetime

import pytest

from entries.models import Entry

pytestmark = pytest.mark.django_db


def test_saved_entry_is_read_back_with_same_values():
    entry = Entry.objects.create(
        title='Go shopping',
        note='Milk, bread',
        due_date=datetime.date(2026, 12, 4),
        due_time=datetime.time(16, 0),
        priority=Entry.Priority.HIGH,
    )

    saved = Entry.objects.get(pk=entry.pk)

    assert saved.title == 'Go shopping'
    assert saved.note == 'Milk, bread'
    assert saved.done is False
    assert saved.due_date == datetime.date(2026, 12, 4)
    assert saved.due_time == datetime.time(16, 0)
    assert saved.priority == 'high'
    assert saved.created_at is not None
    assert saved.updated_at is not None


def test_defaults_for_a_title_only_entry():
    entry = Entry.objects.create(title='Call mum')

    assert entry.note == ''
    assert entry.done is False
    assert entry.due_date is None
    assert entry.due_time is None
    assert entry.priority == 'medium'


def test_open_entries_come_first_then_newest():
    old_open = Entry.objects.create(title='old open')
    done = Entry.objects.create(title='done', done=True)
    new_open = Entry.objects.create(title='new open')

    assert list(Entry.objects.all()) == [new_open, old_open, done]


def test_entries_can_be_seen_and_added_in_admin(admin_client):
    Entry.objects.create(title='Visible in admin')

    changelist = admin_client.get('/admin/entries/entry/')
    add_page = admin_client.get('/admin/entries/entry/add/')

    assert changelist.status_code == 200
    assert b'Visible in admin' in changelist.content
    assert add_page.status_code == 200
