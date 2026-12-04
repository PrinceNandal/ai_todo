from unittest.mock import Mock

import pytest
from django.urls import reverse

from entries import ai
from entries.models import Entry

pytestmark = pytest.mark.django_db


@pytest.fixture
def suggest(monkeypatch):
    mock = Mock(return_value={'priority': 'high', 'tags': None})
    monkeypatch.setattr(ai, 'suggest_details', mock)
    return mock


def add(client, **data):
    return client.post(reverse('entry_list'), {'title': 'Pay rent', **data})


@pytest.mark.parametrize('data', [{}, {'priority': ''}], ids=['missing', 'let AI choose'])
def test_suggestion_is_used_when_priority_is_left_to_ai(client, suggest, data):
    add(client, note='today', **data)

    entry = Entry.objects.get()
    assert (entry.priority, entry.ai_priority) == ('high', True)
    suggest.assert_called_once_with('Pay rent', 'today')


@pytest.mark.parametrize('priority', ['low', 'medium', 'high'])
def test_users_own_choice_wins_over_the_ai(client, suggest, priority):
    suggest.return_value = {'priority': 'low' if priority == 'high' else 'high', 'tags': None}

    add(client, priority=priority)

    entry = Entry.objects.get()
    assert (entry.priority, entry.ai_priority) == (priority, False)


@pytest.mark.parametrize('priority', ['low', 'medium', 'high'])
def test_chosen_priority_and_typed_tags_make_no_call(client, suggest, priority):
    add(client, priority=priority, tags='home')

    assert Entry.objects.get().priority == priority
    suggest.assert_not_called()


def test_blank_priority_with_typed_tags_uses_only_the_priority(client, suggest):
    suggest.return_value = {'priority': 'high', 'tags': ['uni']}

    add(client, priority='', tags='home')

    entry = Entry.objects.get()
    assert (entry.priority, entry.ai_priority, entry.ai_tags) == ('high', True, False)
    assert [t.name for t in entry.tags.all()] == ['home']
    suggest.assert_called_once()


@pytest.mark.parametrize(
    'details', [None, {'priority': None, 'tags': ['uni']}], ids=['no answer', 'bad priority'],
)
def test_failed_suggestion_keeps_medium(client, suggest, details):
    suggest.return_value = details

    response = add(client)

    assert response.status_code == 302
    entry = Entry.objects.get()
    assert (entry.priority, entry.ai_priority) == ('medium', False)


def test_without_a_key_the_entry_is_saved_with_medium(client):
    add(client)

    assert Entry.objects.get().priority == 'medium'


def test_invalid_form_does_not_ask_ai(client, suggest):
    add(client, title='')

    suggest.assert_not_called()
