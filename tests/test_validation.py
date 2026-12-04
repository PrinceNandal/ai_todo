import datetime

import pytest
from django.urls import reverse

from entries.models import Entry

pytestmark = pytest.mark.django_db


def test_add_defaults_date_to_today_for_time_only(client, monkeypatch):
    monkeypatch.setattr(
        'entries.forms.timezone.localdate',
        lambda: datetime.date(2026, 12, 4),
    )

    client.post(
        reverse('entry_list'),
        {'title': 'Appointment', 'due_date': '', 'due_time': '16:00'},
    )

    entry = Entry.objects.get()
    assert entry.due_date == datetime.date(2026, 12, 4)
    assert entry.due_time == datetime.time(16, 0)


def test_edit_defaults_date_to_today_for_time_only(client, monkeypatch):
    entry = Entry.objects.create(title='Appointment')
    monkeypatch.setattr(
        'entries.forms.timezone.localdate',
        lambda: datetime.date(2026, 12, 4),
    )

    client.post(
        reverse('entry_edit', args=[entry.pk]),
        {'title': 'Appointment', 'due_date': '', 'due_time': '16:00'},
    )

    entry.refresh_from_db()
    assert entry.due_date == datetime.date(2026, 12, 4)
    assert entry.due_time == datetime.time(16, 0)


def test_overlong_add_note_shows_clear_error_and_is_not_saved(client):
    response = client.post(
        reverse('entry_list'),
        {'title': 'Too long', 'note': 'x' * 5001},
    )

    assert response.status_code == 200
    assert 'at most 5000 characters' in response.content.decode()
    assert Entry.objects.count() == 0


def test_overlong_edit_note_is_not_saved(client):
    entry = Entry.objects.create(title='Keep', note='Old')

    response = client.post(
        reverse('entry_edit', args=[entry.pk]),
        {'title': 'Changed', 'note': 'x' * 5001},
    )

    assert response.status_code == 200
    assert 'at most 5000 characters' in response.content.decode()
    entry.refresh_from_db()
    assert entry.title == 'Keep'
    assert entry.note == 'Old'


def test_quick_add_discards_ai_time_when_date_is_absent(client, monkeypatch):
    monkeypatch.setattr(
        'entries.views.parse_quick_add',
        lambda text, today: {
            'title': 'Appointment',
            'due_date': None,
            'due_time': '16:00',
            'priority': None,
            'tags': None,
        },
    )

    client.post(reverse('entry_quick_add'), {'text': 'Appointment at 4'})

    entry = Entry.objects.get()
    assert entry.due_date is None
    assert entry.due_time is None
