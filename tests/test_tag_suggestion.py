"""S18: the AI may tag an entry that was added without tags."""

from unittest.mock import Mock

import pytest
from django.urls import reverse

from entries import ai
from entries.models import Entry

pytestmark = pytest.mark.django_db


@pytest.fixture
def suggest(monkeypatch):
    mock = Mock(return_value={'priority': None, 'tags': ['uni', 'shopping']})
    monkeypatch.setattr(ai, 'suggest_details', mock)
    return mock


def add(client, **data):
    return client.post(reverse('entry_list'), {'title': 'Buy books', **data})


def tag_names():
    return [t.name for t in Entry.objects.get().tags.all()]


@pytest.mark.parametrize('data', [{}, {'tags': ''}, {'tags': ' , '}], ids=['missing', 'empty', 'commas'])
def test_ai_tags_are_used_when_none_are_typed(client, suggest, data):
    add(client, note='for the exam', **data)

    assert tag_names() == ['shopping', 'uni']
    suggest.assert_called_once_with('Buy books', 'for the exam')


def test_users_own_tags_win_without_asking_ai(client, suggest):
    add(client, priority='low', tags='home')

    assert tag_names() == ['home']
    suggest.assert_not_called()


@pytest.mark.parametrize(
    'details', [None, {'priority': 'high', 'tags': None}], ids=['no answer', 'bad tags'],
)
def test_failure_saves_the_entry_without_tags(client, suggest, details):
    suggest.return_value = details

    response = add(client)

    assert response.status_code == 302
    assert tag_names() == []
    assert Entry.objects.get().ai_tags is False


def test_chosen_priority_still_asks_once_for_tags(client, suggest):
    suggest.return_value = {'priority': 'high', 'tags': ['uni']}

    add(client, priority='medium')

    entry = Entry.objects.get()
    assert (entry.priority, entry.ai_priority, entry.ai_tags) == ('medium', False, True)
    assert tag_names() == ['uni']
    suggest.assert_called_once()


def test_without_a_key_the_entry_has_no_tags(client):
    add(client)

    assert tag_names() == []


def test_invalid_form_does_not_ask_ai(client, suggest):
    add(client, title='')

    suggest.assert_not_called()


def test_editing_does_not_ask_ai(client, suggest):
    add(client, priority='low', tags='home')
    entry = Entry.objects.get()

    client.post(reverse('entry_edit', args=[entry.pk]), {'title': 'Buy books', 'tags': ''})

    assert tag_names() == []
    suggest.assert_not_called()
