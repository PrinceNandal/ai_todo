"""S21: quick add also gets the AI's priority and tags."""

from unittest.mock import Mock

import pytest
from django.urls import reverse

from entries import ai
from entries.models import Entry

pytestmark = pytest.mark.django_db

TEXT = 'urgent: buy books tomorrow'


@pytest.fixture
def parse(monkeypatch):
    mock = Mock(return_value={'title': 'buy books', 'due_date': '2026-12-04', 'due_time': None})
    monkeypatch.setattr('entries.views.parse_quick_add', mock)
    return mock


@pytest.fixture
def priority(monkeypatch):
    mock = Mock(return_value='high')
    monkeypatch.setattr(ai, 'suggest_priority', mock)
    return mock


@pytest.fixture
def tags(monkeypatch):
    mock = Mock(return_value=['uni', 'shopping'])
    monkeypatch.setattr(ai, 'suggest_tags', mock)
    return mock


def quick_add(client):
    return client.post(reverse('entry_quick_add'), {'text': TEXT})


def saved():
    entry = Entry.objects.get()
    return entry.title, entry.priority, [t.name for t in entry.tags.all()]


def test_both_suggestions_are_used(client, parse, priority, tags):
    quick_add(client)

    assert saved() == ('buy books', 'high', ['shopping', 'uni'])
    priority.assert_called_once_with('buy books', TEXT)
    tags.assert_called_once_with('buy books', TEXT)


def test_tags_are_kept_when_priority_fails(client, parse, priority, tags):
    priority.return_value = None

    quick_add(client)

    assert saved() == ('buy books', 'medium', ['shopping', 'uni'])


def test_priority_is_kept_when_tags_fail(client, parse, priority, tags):
    tags.return_value = None

    quick_add(client)

    assert saved() == ('buy books', 'high', [])


def test_without_a_key_the_entry_is_saved_as_before(client, parse):
    quick_add(client)

    assert saved() == ('buy books', 'medium', [])


def test_failed_parse_saves_raw_text_without_more_ai_calls(client, parse, priority, tags):
    parse.return_value = None

    quick_add(client)

    assert saved() == (TEXT, 'medium', [])
    priority.assert_not_called()
    tags.assert_not_called()
