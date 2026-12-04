import datetime
from zoneinfo import ZoneInfo

import pytest
from django.urls import reverse

from entries.models import Entry

pytestmark = pytest.mark.django_db

PLAN_URL = reverse('entry_plan')
NOW = datetime.datetime(2026, 12, 4, 12, 0, tzinfo=ZoneInfo('Europe/Berlin'))


def test_ai_plan_is_limited_to_open_entries_and_shown_in_session(client, monkeypatch):
    first = Entry.objects.create(title='Buy books')
    second = Entry.objects.create(title='Call mum')
    done = Entry.objects.create(title='Finished', done=True)
    monkeypatch.setattr(
        'entries.views.ai.plan_day',
        lambda entries: [
            {'id': second.pk, 'reason': 'Before lunch'},
            {'id': first.pk, 'reason': 'This afternoon'},
            {'id': first.pk, 'reason': 'Duplicate'},
            {'id': done.pk, 'reason': 'Already done'},
            {'id': 999, 'reason': 'Invented'},
        ],
    )

    response = client.post(PLAN_URL, follow=True)

    assert [item['entry'].pk for item in response.context['plan_entries']] == [
        second.pk,
        first.pk,
    ]
    assert 'Before lunch' in response.content.decode()
    assert reverse('entry_edit', args=[first.pk]) in response.content.decode()


def test_ai_failure_creates_a_fallback_plan_in_priority_order(client, monkeypatch):
    monkeypatch.setattr('entries.views.timezone.localtime', lambda: NOW)
    monkeypatch.setattr('entries.views.timezone.localdate', lambda: NOW.date())
    overdue = Entry.objects.create(
        title='Overdue', due_date=NOW.date() - datetime.timedelta(days=1)
    )
    early = Entry.objects.create(
        title='Due first', due_date=NOW.date(), due_time=datetime.time(13, 0)
    )
    high = Entry.objects.create(
        title='High priority', due_date=NOW.date(), due_time=datetime.time(13, 0),
        priority=Entry.Priority.HIGH,
    )
    Entry.objects.create(title='Later', due_date=NOW.date() + datetime.timedelta(days=1))
    monkeypatch.setattr('entries.views.ai.plan_day', lambda entries: None)

    response = client.post(PLAN_URL, follow=True)

    assert [item['entry'].pk for item in response.context['plan_entries']] == [
        overdue.pk,
        high.pk,
        early.pk,
    ]
    assert 'AI not used; a simple plan was created.' in response.content.decode()


def test_plan_endpoint_is_post_only(client):
    assert client.get(PLAN_URL).status_code == 405


def test_no_open_entries_are_reported_without_calling_ai(client, monkeypatch):
    Entry.objects.create(title='Finished', done=True)

    def fail(_):
        pytest.fail('AI should not be called with no open entries')

    monkeypatch.setattr('entries.views.ai.plan_day', fail)
    response = client.get(reverse('entry_list'))

    assert 'Nothing to plan' in response.content.decode()
    assert 'disabled' in response.content.decode()
    response = client.post(PLAN_URL, follow=True)
    assert 'Nothing to plan yet.' in response.content.decode()


def test_done_and_deleted_entries_are_removed_from_the_saved_plan(client):
    done = Entry.objects.create(title='Done', done=True)
    deleted = Entry.objects.create(title='Deleted')
    session = client.session
    session['day_plan'] = [
        {'id': done.pk, 'reason': 'Already done'},
        {'id': deleted.pk, 'reason': 'No longer here'},
    ]
    session.save()
    deleted.delete()

    response = client.get(reverse('entry_list'))

    assert response.context['plan_entries'] == []
    assert client.session['day_plan'] == []


def test_clear_plan_is_post_only(client):
    session = client.session
    session['day_plan'] = [{'id': 1, 'reason': 'Work'}]
    session.save()

    assert client.get(reverse('entry_plan_clear')).status_code == 405
    response = client.post(reverse('entry_plan_clear'), follow=True)

    assert 'day_plan' not in client.session
    assert 'Day plan cleared.' in response.content.decode()
