from unittest.mock import Mock

import pytest
from django.urls import reverse

from entries import ai
from entries.models import Entry

pytestmark = pytest.mark.django_db


@pytest.fixture
def suggest(monkeypatch):
    mock = Mock(return_value='high')
    monkeypatch.setattr(ai, 'suggest_priority', mock)
    return mock


def add(client, **data):
    return client.post(reverse('entry_list'), {'title': 'Pay rent', **data})


@pytest.mark.parametrize('data', [{}, {'priority': 'medium'}], ids=['missing', 'default'])
def test_suggestion_is_used_when_default_is_kept(client, suggest, data):
    add(client, note='today', **data)

    assert Entry.objects.get().priority == 'high'
    suggest.assert_called_once_with('Pay rent', 'today')


@pytest.mark.parametrize('priority', ['low', 'high'])
def test_users_own_choice_wins_without_asking_ai(client, suggest, priority):
    add(client, priority=priority)

    assert Entry.objects.get().priority == priority
    suggest.assert_not_called()


def test_failed_suggestion_keeps_medium(client, suggest):
    suggest.return_value = None

    response = add(client)

    assert response.status_code == 302
    assert Entry.objects.get().priority == 'medium'


def test_without_a_key_the_entry_is_saved_with_medium(client):
    add(client)

    assert Entry.objects.get().priority == 'medium'


def test_invalid_form_does_not_ask_ai(client, suggest):
    add(client, title='')

    suggest.assert_not_called()
