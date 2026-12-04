"""S22: the list marks values the AI chose until the user saves the edit page."""

import pytest
from django.urls import reverse

from entries import ai
from entries.models import Entry

pytestmark = pytest.mark.django_db

PRIORITY_MARK = 'title="Priority chosen by AI.'
TAGS_MARK = 'title="Tags chosen by AI.'


@pytest.fixture
def suggestions(monkeypatch):
    monkeypatch.setattr(ai, 'suggest_priority', lambda title, note: 'high')
    monkeypatch.setattr(ai, 'suggest_tags', lambda title, note: ['uni'])


def add(client, **data):
    client.post(reverse('entry_list'), {'title': 'Buy books', **data})
    return Entry.objects.get()


def page(client):
    return client.get(reverse('entry_list')).content.decode()


def test_ai_choices_are_stored_and_marked(client, suggestions):
    entry = add(client)

    assert (entry.ai_priority, entry.ai_tags) == (True, True)
    html = page(client)
    assert PRIORITY_MARK in html and TAGS_MARK in html


def test_quick_add_marks_ai_choices(client, monkeypatch):
    monkeypatch.setattr(
        'entries.views.parse_quick_add',
        lambda text, today: {
            'title': 'Buy books', 'due_date': None, 'due_time': None,
            'priority': 'high', 'tags': ['uni'],
        },
    )

    client.post(reverse('entry_quick_add'), {'text': 'buy books'})

    entry = Entry.objects.get()
    assert (entry.ai_priority, entry.ai_tags) == (True, True)


def test_user_choices_are_not_marked(client, suggestions):
    entry = add(client, priority='low', tags='home')

    assert (entry.ai_priority, entry.ai_tags) == (False, False)
    html = page(client)
    assert PRIORITY_MARK not in html and TAGS_MARK not in html


def test_failed_suggestions_are_not_marked(client):
    entry = add(client)

    assert (entry.ai_priority, entry.ai_tags) == (False, False)


def test_saving_the_edit_page_removes_the_marks(client, suggestions):
    entry = add(client)

    client.post(
        reverse('entry_edit', args=[entry.pk]),
        {'title': 'Buy books', 'priority': 'high', 'tags': 'uni'},
    )

    entry.refresh_from_db()
    assert (entry.ai_priority, entry.ai_tags) == (False, False)
    assert PRIORITY_MARK not in page(client)


@pytest.mark.parametrize('name', ['edit', 'toggle'])
def test_other_requests_keep_the_marks(client, suggestions, name):
    entry = add(client)
    url = reverse(f'entry_{name}', args=[entry.pk])

    if name == 'edit':
        client.get(url)  # only looking at the page is not a check
    else:
        client.post(url)

    entry.refresh_from_db()
    assert (entry.ai_priority, entry.ai_tags) == (True, True)
