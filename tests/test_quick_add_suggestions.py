"""S21: quick add also gets the AI's priority and tags, from the same single answer."""

from unittest.mock import Mock

import pytest
from django.urls import reverse

from entries import ai
from entries.models import Entry

pytestmark = pytest.mark.django_db

TEXT = 'urgent: buy books tomorrow'
PARSED = {
    'title': 'buy books',
    'due_date': '2026-12-04',
    'due_time': None,
    'priority': 'high',
    'tags': ['uni', 'shopping'],
}


@pytest.fixture
def parse(monkeypatch):
    mock = Mock(return_value=dict(PARSED))
    monkeypatch.setattr('entries.views.parse_quick_add', mock)
    return mock


@pytest.fixture(autouse=True)
def no_extra_calls(monkeypatch):
    """Quick add must not make separate priority or tag calls any more."""
    fail = Mock(side_effect=AssertionError('extra AI call'))
    monkeypatch.setattr(ai, 'suggest_priority', fail)
    monkeypatch.setattr(ai, 'suggest_tags', fail)


def quick_add(client):
    return client.post(reverse('entry_quick_add'), {'text': TEXT})


def saved():
    entry = Entry.objects.get()
    return entry.title, entry.priority, [t.name for t in entry.tags.all()]


def test_both_suggestions_are_used(client, parse):
    quick_add(client)

    assert saved() == ('buy books', 'high', ['shopping', 'uni'])
    entry = Entry.objects.get()
    assert (entry.ai_priority, entry.ai_tags) == (True, True)


def test_tags_are_kept_when_priority_fails(client, parse):
    parse.return_value = {**PARSED, 'priority': None}

    quick_add(client)

    assert saved() == ('buy books', 'medium', ['shopping', 'uni'])
    assert Entry.objects.get().ai_priority is False


def test_priority_is_kept_when_tags_fail(client, parse):
    parse.return_value = {**PARSED, 'tags': None}

    quick_add(client)

    assert saved() == ('buy books', 'high', [])
    assert Entry.objects.get().ai_tags is False


@pytest.mark.parametrize('extra', [
    {'priority': None, 'tags': None},
    {},  # an answer without the keys at all
])
def test_parse_without_priority_and_tags_saves_plain_entry(client, parse, extra):
    answer = {k: v for k, v in PARSED.items() if k not in ('priority', 'tags')}
    parse.return_value = {**answer, **extra}

    quick_add(client)

    assert saved() == ('buy books', 'medium', [])
    entry = Entry.objects.get()
    assert (entry.ai_priority, entry.ai_tags) == (False, False)


def test_failed_parse_saves_raw_text(client, parse):
    parse.return_value = None

    quick_add(client)

    assert saved() == (TEXT, 'medium', [])
