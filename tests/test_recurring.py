import datetime

import pytest
from django.urls import reverse

from entries.models import Entry, Tag

pytestmark = pytest.mark.django_db


def test_repeat_form_defaults_to_none(client):
    form = client.get(reverse('entry_list')).context['form']

    assert form['repeat'].value() == Entry.Repeat.NONE


def test_weekly_repeat_badge_is_shown(client):
    Entry.objects.create(
        title='Weekly task',
        due_date=datetime.date(2026, 12, 4),
        repeat=Entry.Repeat.WEEKLY,
    )

    content = client.get(reverse('entry_list')).content.decode()

    assert 'Repeats weekly' in content


@pytest.mark.parametrize(
    ('repeat', 'current', 'expected'),
    [
        ('daily', datetime.date(2026, 12, 4), datetime.date(2026, 12, 5)),
        ('weekly', datetime.date(2026, 12, 4), datetime.date(2026, 12, 11)),
        ('monthly', datetime.date(2026, 1, 31), datetime.date(2026, 2, 28)),
    ],
)
def test_done_creates_one_repeating_occurrence(client, repeat, current, expected):
    tag = Tag.objects.create(name='uni')
    entry = Entry.objects.create(
        title='Study',
        note='Chapter 2',
        due_date=current,
        due_time=datetime.time(16, 30),
        priority=Entry.Priority.HIGH,
        repeat=repeat,
    )
    entry.tags.add(tag)

    response = client.post(reverse('entry_toggle', args=[entry.pk]))

    assert response.status_code == 302
    next_entry = Entry.objects.exclude(pk=entry.pk).get()
    assert next_entry.repeats_from == entry
    assert next_entry.due_date == expected
    assert next_entry.due_time == datetime.time(16, 30)
    assert next_entry.title == 'Study'
    assert next_entry.note == 'Chapter 2'
    assert next_entry.priority == Entry.Priority.HIGH
    assert list(next_entry.tags.all()) == [tag]
    assert next_entry.done is False


def test_repeating_entry_without_due_date_creates_nothing(client):
    entry = Entry.objects.create(title='Someday', repeat='daily')

    client.post(reverse('entry_toggle', args=[entry.pk]))

    assert Entry.objects.count() == 1


@pytest.mark.parametrize('edit', [False, True], ids=['add', 'edit'])
def test_repeating_entry_requires_a_due_date_in_forms(client, edit):
    entry = Entry.objects.create(title='Task') if edit else None
    url = reverse('entry_edit', args=[entry.pk]) if edit else reverse('entry_list')

    response = client.post(
        url,
        {'title': 'Task', 'repeat': 'weekly', 'due_date': ''},
    )

    assert response.status_code == 200
    assert 'Add a due date for a repeating entry.' in response.content.decode()
    if edit:
        entry.refresh_from_db()
        assert entry.repeat == Entry.Repeat.NONE
    else:
        assert Entry.objects.count() == 0


def test_undo_then_done_reuses_the_next_occurrence(client):
    entry = Entry.objects.create(
        title='Daily task',
        due_date=datetime.date(2026, 12, 4),
        repeat='daily',
    )
    client.post(reverse('entry_toggle', args=[entry.pk]))
    first_next = Entry.objects.exclude(pk=entry.pk).get()

    client.post(reverse('entry_toggle', args=[entry.pk]))
    client.post(reverse('entry_toggle', args=[entry.pk]))

    assert Entry.objects.count() == 2
    assert Entry.objects.exclude(pk=entry.pk).get() == first_next
