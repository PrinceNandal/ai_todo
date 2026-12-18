"""S34: quick add says what the AI did and keeps the typed text."""

import datetime

import pytest
from django.urls import reverse
from django.utils import timezone

from entries.models import Entry

pytestmark = pytest.mark.django_db

TEXT = 'dentist on friday at 4 pm'
TODAY = datetime.date(2026, 12, 2)


@pytest.fixture(autouse=True)
def today(monkeypatch):
    monkeypatch.setattr(timezone, 'localdate', lambda: TODAY)


def quick_add(client, monkeypatch, text=TEXT, **parsed):
    answer = {'title': 'Dentist', 'due_date': None, 'due_time': None, **parsed}
    monkeypatch.setattr('entries.views.parse_quick_add', lambda text, today: answer)
    response = client.post(reverse('entry_quick_add'), {'text': text}, follow=True)
    return response.content.decode()


@pytest.mark.parametrize(('parsed', 'due'), [
    ({'due_date': '2026-12-04', 'due_time': '16:00'}, ', due Fri 4 Dec 16:00'),
    ({'due_date': '2026-12-04'}, ', due Fri 4 Dec'),
    ({'due_time': '16:00'}, ''),
    ({}, ''),
])
def test_message_says_what_the_ai_made(client, monkeypatch, parsed, due):
    page = quick_add(client, monkeypatch, **parsed)

    entry = Entry.objects.get()
    edit = reverse('entry_edit', args=[entry.pk])
    assert f'Added "Dentist"{due} (AI). <a href="{edit}">Edit</a>' in page


def test_title_in_the_message_is_escaped(client, monkeypatch):
    page = quick_add(client, monkeypatch, title='<script>x</script>')

    assert '<script>x</script>' not in page
    assert '&lt;script&gt;x&lt;/script&gt;' in page


def test_typed_text_is_kept_in_the_note(client, monkeypatch):
    quick_add(client, monkeypatch)

    assert Entry.objects.get().note == TEXT


def test_unchanged_title_needs_no_note(client, monkeypatch):
    quick_add(client, monkeypatch, text='Dentist')

    assert Entry.objects.get().note == ''


def test_past_date_is_not_saved_and_the_message_says_so(client, monkeypatch):
    page = quick_add(client, monkeypatch, due_date='2026-12-01', due_time='16:00')

    entry = Entry.objects.get()
    assert (entry.due_date, entry.due_time) == (None, None)
    assert 'The AI gave a date in the past, so no date was set.' in page
    assert 'Added "Dentist" (AI).' in page  # no "due" part


def test_today_is_not_in_the_past(client, monkeypatch):
    quick_add(client, monkeypatch, due_date='2026-12-02')

    assert Entry.objects.get().due_date == TODAY


def test_without_ai_nothing_changes(client, monkeypatch):
    monkeypatch.setattr('entries.views.parse_quick_add', lambda text, today: None)

    page = client.post(reverse('entry_quick_add'), {'text': TEXT}, follow=True).content.decode()

    entry = Entry.objects.get()
    assert (entry.title, entry.note) == (TEXT, '')
    assert 'AI was not used; the text was saved as-is.' in page
    assert '(AI).' not in page


def test_impossible_date_is_not_saved_and_the_message_says_so(client, monkeypatch):
    """#184: "31 february" must not turn into another day."""
    page = quick_add(client, monkeypatch, text='call mum on 31 february', title='Call mum',
                     due_date='2027-02-28', due_time='10:00', date_impossible=True)

    entry = Entry.objects.get()
    assert entry.due_date is None and entry.due_time is None
    assert 'That date does not exist, so no date was set.' in page
