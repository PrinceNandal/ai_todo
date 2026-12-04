"""S54: the AI improves the wording of a title."""

import json
from unittest.mock import Mock

import pytest
from django.urls import reverse

from entries import ai
from entries.models import Entry

pytestmark = pytest.mark.django_db


@pytest.fixture
def entry():
    return Entry.objects.create(title='go to the thing w/ anna re budget', note='Room 2')


@pytest.fixture
def gemini(monkeypatch):
    """Mock below improve_title, so the checking of the answer is tested too."""
    mock = Mock(return_value=json.dumps({'title': 'Meet Anna about the budget'}))
    monkeypatch.setattr(ai, '_ask_gemini', mock)
    return mock


def improve(client, entry, **fields):
    data = {'title': entry.title, 'note': entry.note, 'priority': 'medium', **fields}
    return client.post(reverse('entry_improve_title', args=[entry.pk]), data)


def unchanged(entry):
    entry.refresh_from_db()
    return (entry.title, entry.note) == ('go to the thing w/ anna re budget', 'Room 2')


def test_suggestion_is_shown_and_nothing_saved(client, entry, gemini):
    page = improve(client, entry).content.decode()

    assert 'data-title="Meet Anna about the budget"' in page
    assert 'Use it' in page and 'Keep mine' in page
    assert unchanged(entry)
    gemini.assert_called_once()
    assert 'go to the thing' in gemini.call_args.args[0]
    assert 'Room 2' not in gemini.call_args.args[0]


def test_typed_but_unsaved_values_stay_in_the_form(client, entry, gemini):
    page = improve(client, entry, title='new rough title', note='typed, not saved').content.decode()

    assert 'value="new rough title"' in page
    assert 'typed, not saved' in page
    assert 'new rough title' in gemini.call_args.args[0]
    assert unchanged(entry)


def test_save_still_comes_first_so_enter_saves(client, entry):
    page = client.get(reverse('entry_edit', args=[entry.pk])).content.decode()

    assert page.index('>Save</button>') < page.index('>Improve wording</button>')
    assert 'id="title-suggestion"' not in page


def test_answer_is_tidied_and_eighty_characters_are_allowed(gemini):
    gemini.return_value = json.dumps({'title': '  Meet\n Anna  '})
    assert ai.improve_title('x') == 'Meet Anna'
    gemini.return_value = json.dumps({'title': 'a' * 80})
    assert ai.improve_title('x') == 'a' * 80


@pytest.mark.parametrize('answer', [
    None, 'not json', '{}', '[]', '{"title": ""}', '{"title": "   "}', '{"title": 3}',
    json.dumps({'title': 'a' * 81}),
])
def test_unusable_answers_say_not_available(client, entry, gemini, answer):
    gemini.return_value = answer

    page = improve(client, entry).content.decode()

    assert 'Not available right now.' in page
    assert 'id="title-suggestion"' not in page
    assert unchanged(entry)


def test_a_timed_out_call(client, entry, gemini):
    gemini.side_effect = TimeoutError

    assert 'Not available right now.' in improve(client, entry).content.decode()


def test_empty_title_makes_no_call(client, entry, gemini):
    page = improve(client, entry, title='   ').content.decode()

    assert 'Enter a title first.' in page
    gemini.assert_not_called()


def test_post_only(client, entry, gemini):
    assert client.get(reverse('entry_improve_title', args=[entry.pk])).status_code == 405
    gemini.assert_not_called()
