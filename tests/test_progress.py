"""S44: progress line for entries done today and this week."""

import datetime

import pytest
from django.urls import reverse
from django.utils import timezone

from entries.models import Entry

pytestmark = pytest.mark.django_db

WEDNESDAY = datetime.date(2026, 12, 9)


@pytest.fixture
def today(monkeypatch):
    monkeypatch.setattr(timezone, 'localdate', lambda *args: WEDNESDAY)


def local(day, hour=12, minute=0):
    return timezone.make_aware(datetime.datetime(2026, 12, day, hour, minute))


def done_at(*moments):
    for moment in moments:
        Entry.objects.create(title='Task', done=True, done_at=moment)


def page(client):
    return client.get(reverse('entry_list')).content.decode()


def toggle(client, entry):
    client.post(reverse('entry_toggle', args=[entry.pk]))
    entry.refresh_from_db()


def test_marking_done_sets_the_time_and_undo_clears_it(client):
    entry = Entry.objects.create(title='Pay rent')
    before = timezone.now()

    toggle(client, entry)
    assert before <= entry.done_at <= timezone.now()
    assert 'Done today: 1 · This week: 1' in page(client)

    toggle(client, entry)
    assert entry.done_at is None
    assert 'Done today: 0 · This week: 0' in page(client)


def test_week_starts_on_monday_in_local_time(client, today):
    done_at(
        local(6, 23, 59),  # Sunday: last week
        local(7, 0, 0),    # Monday, just after midnight (Sunday in UTC)
        local(8),
        local(9, 0, 30),   # today, just after midnight (yesterday in UTC)
    )

    assert 'Done today: 1 · This week: 3' in page(client)


def test_entries_done_before_the_change_are_not_counted(client):
    Entry.objects.create(title='Old', done=True)

    assert 'Done today: 0 · This week: 0' in page(client)


def test_editing_an_old_done_entry_does_not_count_it(client):
    entry = Entry.objects.create(title='Old', done=True)

    client.post(reverse('entry_edit', args=[entry.pk]), {'title': 'Old, renamed'})

    entry.refresh_from_db()
    assert entry.done_at is None


def test_line_counts_all_entries_whatever_the_filter(client):
    Entry(title='Pay rent', done=True, done_at=timezone.now()).save()

    content = client.get(reverse('entry_list') + '?show=open&q=zzz').content.decode()

    assert 'Done today: 1 · This week: 1' in content


def test_marking_done_in_admin_sets_the_time(admin_client):
    entry = Entry.objects.create(title='Pay rent')

    response = admin_client.post(f'/admin/entries/entry/{entry.pk}/change/', {
        'title': 'Pay rent', 'priority': 'medium', 'done': 'on',
        'subtasks-TOTAL_FORMS': '0', 'subtasks-INITIAL_FORMS': '0',
    })

    assert response.status_code == 302
    entry.refresh_from_db()
    assert entry.done_at is not None
