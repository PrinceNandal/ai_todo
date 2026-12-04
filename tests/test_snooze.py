"""S50: snooze an open entry to tomorrow or next Monday from the edit page."""

from datetime import date, datetime, time, timezone as dt_timezone

import pytest
from django.urls import reverse
from django.utils import timezone

from entries.models import Entry

pytestmark = pytest.mark.django_db


def at_utc(*args):
    """Freeze "now" at a UTC moment; the app turns it into Berlin time."""
    return lambda: datetime(*args, tzinfo=dt_timezone.utc)


@pytest.fixture
def monday_7_dec(monkeypatch):
    monkeypatch.setattr(timezone, 'now', at_utc(2026, 12, 7, 10, 0))


def snooze(client, entry, to):
    return client.post(reverse('entry_snooze', args=[entry.pk]), {'to': to}, follow=True)


@pytest.mark.parametrize('to, expected, label', [
    ('tomorrow', date(2026, 12, 8), 'Tue 8 Dec'),
    ('next-week', date(2026, 12, 14), 'Mon 14 Dec'),  # Monday -> the Monday after
])
def test_snooze_sets_the_date_and_keeps_the_time(client, monday_7_dec, to, expected, label):
    entry = Entry.objects.create(title='Pay rent', due_date=date(2026, 12, 1), due_time=time(9, 30))

    response = snooze(client, entry, to)

    entry.refresh_from_db()
    assert (entry.due_date, entry.due_time) == (expected, time(9, 30))
    assert response.redirect_chain[-1][0] == reverse('entry_edit', args=[entry.pk])
    assert [str(m) for m in response.context['messages']] == [f'Moved "Pay rent" to {label}.']


def test_snooze_works_without_a_due_date(client, monday_7_dec):
    entry = Entry.objects.create(title='Pay rent')

    snooze(client, entry, 'tomorrow')

    entry.refresh_from_db()
    assert (entry.due_date, entry.due_time) == (date(2026, 12, 8), None)


def test_next_week_uses_local_time(client, monkeypatch):
    # Sunday 23:30 in UTC is already Monday 00:30 in Berlin: next week is the Monday after.
    monkeypatch.setattr(timezone, 'now', at_utc(2026, 12, 6, 23, 30))
    entry = Entry.objects.create(title='Pay rent')

    snooze(client, entry, 'next-week')

    entry.refresh_from_db()
    assert entry.due_date == date(2026, 12, 14)


def test_saturday_next_week_is_two_days_later(client, monkeypatch):
    monkeypatch.setattr(timezone, 'now', at_utc(2026, 12, 5, 12, 0))
    entry = Entry.objects.create(title='Pay rent')

    snooze(client, entry, 'next-week')

    entry.refresh_from_db()
    assert entry.due_date == date(2026, 12, 7)


def test_done_entry_is_not_snoozed_and_has_no_buttons(client):
    entry = Entry.objects.create(title='Pay rent', done=True, due_date=date(2026, 12, 1))

    response = snooze(client, entry, 'tomorrow')

    entry.refresh_from_db()
    assert entry.due_date == date(2026, 12, 1)
    assert list(response.context['messages']) == []
    assert 'value="tomorrow"' not in response.content.decode()


def test_open_entry_shows_both_buttons(client):
    entry = Entry.objects.create(title='Pay rent')

    html = client.get(reverse('entry_edit', args=[entry.pk])).content.decode()

    assert 'name="to" value="tomorrow">Tomorrow' in html
    assert 'name="to" value="next-week">Next week' in html


def test_unknown_choice_changes_nothing(client):
    entry = Entry.objects.create(title='Pay rent', due_date=date(2026, 12, 1))

    snooze(client, entry, 'next-year')

    entry.refresh_from_db()
    assert entry.due_date == date(2026, 12, 1)


def test_get_is_not_allowed(client):
    entry = Entry.objects.create(title='Pay rent')

    assert client.get(reverse('entry_snooze', args=[entry.pk])).status_code == 405


def test_snooze_needs_csrf(monday_7_dec):
    from django.test import Client
    entry = Entry.objects.create(title='Pay rent')

    response = Client(enforce_csrf_checks=True).post(
        reverse('entry_snooze', args=[entry.pk]), {'to': 'tomorrow'})

    assert response.status_code == 403
