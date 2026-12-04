"""S51: the weekly review page."""

import json
from datetime import datetime, time
from unittest.mock import Mock

import pytest
from django.urls import reverse
from django.utils import timezone

from entries import ai
from entries.models import Entry

pytestmark = pytest.mark.django_db


def local(day, hour=12, minute=0):
    """A moment in December 2026, local time; the 7th is a Monday."""
    return timezone.make_aware(datetime(2026, 12, day, hour, minute))


@pytest.fixture(autouse=True)
def wednesday(monkeypatch):
    now = local(9)
    monkeypatch.setattr(timezone, 'now', lambda: now)


@pytest.fixture
def gemini(monkeypatch):
    """Mock below weekly_review, so the checking of the answer is tested too."""
    mock = Mock()
    monkeypatch.setattr(ai, '_ask_gemini', mock)
    return mock


def day(number):
    return local(number).date()


def done(title, when):
    return Entry.objects.create(title=title, done=True, done_at=when)


def titles(response, name):
    return [entry.title for entry in response.context[name]]


def write_review(client):
    return client.post(reverse('entry_review'))


def test_done_this_week_starts_on_monday_in_local_time(client):
    done('Sunday night', local(6, 23, 59))
    done('Monday just after midnight', local(7, 0, 1))
    done('Today', local(9, 9))
    Entry.objects.create(title='Done before S44', done=True)

    response = client.get(reverse('entry_review'))

    assert titles(response, 'done') == ['Monday just after midnight', 'Today']


def test_overdue_holds_open_entries_past_their_due_date_or_time(client):
    Entry.objects.create(title='Last week', due_date=day(3))
    Entry.objects.create(title='This morning', due_date=day(9), due_time=time(8))
    Entry.objects.create(title='Tonight', due_date=day(9), due_time=time(20))
    Entry.objects.create(title='Today, no time', due_date=day(9))
    Entry.objects.create(title='Finished', due_date=day(3), done=True)
    Entry.objects.create(title='No date')

    response = client.get(reverse('entry_review'))

    assert titles(response, 'overdue') == ['Last week', 'This morning']


def test_next_week_is_monday_to_sunday(client):
    for number in (13, 14, 20, 21):
        Entry.objects.create(title=f'Dec {number}', due_date=day(number))
    Entry.objects.create(title='Already done', due_date=day(15), done=True)

    response = client.get(reverse('entry_review'))

    assert titles(response, 'next_week') == ['Dec 14', 'Dec 20']


def test_empty_page_and_no_ai_call_without_the_button(client, gemini):
    page = client.get(reverse('entry_review')).content.decode()

    assert 'Nothing finished since Monday.' in page
    assert 'Nothing overdue.' in page and 'Nothing due next week.' in page
    assert 'Write my review' in page
    assert 'not available' not in page
    gemini.assert_not_called()


def test_good_answer_is_shown_and_nothing_saved(client, gemini):
    entry = done('Pay rent', local(8))
    Entry.objects.create(title='Call mum', note='secret note', due_date=day(3))
    gemini.return_value = json.dumps({'sentences': [' You paid the rent. ', 'Call mum slipped.']})

    page = write_review(client).content.decode()

    assert 'You paid the rent. Call mum slipped.' in page
    assert 'Pay rent' in page
    gemini.assert_called_once()
    prompt = gemini.call_args.args[0]
    assert 'Pay rent' in prompt and 'Call mum' in prompt and 'secret note' not in prompt
    entry.refresh_from_db()
    assert Entry.objects.count() == 2 and entry.summary == ''
    assert 'You paid the rent.' not in client.get(reverse('entry_review')).content.decode()


@pytest.mark.parametrize('answer', [
    None,
    'not json',
    '{}',
    '{"sentences": "One. Two."}',
    '{"sentences": ["Only one."]}',
    '{"sentences": ["1", "2", "3", "4", "5"]}',
    '{"sentences": ["Fine.", ""]}',
    '{"sentences": ["Fine.", 2]}',
    json.dumps({'sentences': ['Fine.', 'x' * 301]}),
])
def test_without_a_usable_answer_the_lists_still_show(client, gemini, answer):
    done('Pay rent', local(8))
    gemini.return_value = answer

    page = write_review(client).content.decode()

    assert 'Review not available right now.' in page
    assert 'Pay rent' in page


def test_a_timed_out_call_shows_the_message(client, gemini):
    gemini.side_effect = TimeoutError

    assert 'Review not available right now.' in write_review(client).content.decode()


def test_without_a_key_the_page_still_works(client):
    assert 'Review not available right now.' in write_review(client).content.decode()


def test_every_page_links_to_the_review(client):
    assert f'href="{reverse("entry_review")}"' in client.get(reverse('entry_list')).content.decode()
