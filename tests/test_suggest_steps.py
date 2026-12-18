"""S30: the AI breaks a task into steps."""

import json
from unittest.mock import Mock

import pytest
from django.urls import reverse

from entries import ai
from entries.models import Entry

pytestmark = pytest.mark.django_db


@pytest.fixture
def entry():
    return Entry.objects.create(title='Move house', note='End of the month')


@pytest.fixture
def gemini(monkeypatch):
    """Mock below suggest_steps, so the cleaning of the answer is tested too."""
    mock = Mock()
    monkeypatch.setattr(ai, '_ask_gemini', mock)
    return mock


def answers(gemini, steps):
    gemini.return_value = json.dumps({'steps': steps})


def suggest(client, entry, **kwargs):
    return client.post(reverse('entry_suggest_steps', args=[entry.pk]), **kwargs)


def titles(entry):
    return list(entry.subtasks.values_list('title', flat=True))


def test_good_answer_is_saved_in_order(client, entry, gemini):
    answers(gemini, ['Pack boxes', 'Book a van', 'Hand over keys'])

    response = suggest(client, entry)

    assert response.url == reverse('entry_list')
    assert titles(entry) == ['Pack boxes', 'Book a van', 'Hand over keys']
    prompt = gemini.call_args.args[0]
    assert 'Move house' in prompt and 'End of the month' in prompt


def test_steps_are_cleaned(client, entry, gemini):
    answers(gemini, ['  Pack boxes ', '', '   ', 'pack boxes', 'x' * 250])

    suggest(client, entry)

    assert titles(entry) == ['Pack boxes', 'x' * 200]


def test_too_many_steps_are_cut_to_six(client, entry, gemini):
    answers(gemini, [f'Step {n}' for n in range(1, 10)])

    suggest(client, entry)

    assert titles(entry) == [f'Step {n}' for n in range(1, 7)]


@pytest.mark.parametrize('text', [
    'not json',
    '{}',
    '[]',
    json.dumps({'steps': 'Pack boxes'}),
    json.dumps({'steps': []}),
    json.dumps({'steps': ['Only one']}),
    json.dumps({'steps': ['Same', 'same ']}),
    json.dumps({'steps': ['Pack boxes', 5]}),
])
def test_bad_answer_saves_nothing(client, entry, gemini, text):
    gemini.return_value = text

    response = suggest(client, entry, follow=True)

    assert 'Steps not available right now.' in response.content.decode()
    assert titles(entry) == []


def test_failed_call_saves_nothing(client, entry, gemini):
    gemini.side_effect = TimeoutError

    response = suggest(client, entry, follow=True)

    assert 'Steps not available right now.' in response.content.decode()
    assert titles(entry) == []


def test_without_a_key_nothing_is_saved(client, entry):
    response = suggest(client, entry, follow=True)

    assert 'Steps not available right now.' in response.content.decode()
    assert titles(entry) == []


@pytest.mark.parametrize('state', ['done', 'has steps'])
def test_ai_is_not_asked_when_the_button_does_not_apply(client, entry, gemini, state):
    if state == 'done':
        entry.done = True
        entry.save()
    else:
        entry.add_subtask('My own step')
    before = titles(entry)

    suggest(client, entry)

    gemini.assert_not_called()
    assert titles(entry) == before
    assert 'Suggest steps' not in client.get(reverse('entry_list')).content.decode()


def test_button_is_shown_on_open_entries_without_steps(client, entry):
    content = client.get(reverse('entry_list')).content.decode()

    assert reverse('entry_suggest_steps', args=[entry.pk]) in content
    assert "busy(this, 'Thinking…')" in content


def test_steps_added_during_the_call_are_not_mixed(client, entry, monkeypatch):
    def slow_answer(title, note):
        entry.add_subtask('Added meanwhile')
        return ['Pack boxes', 'Book a van']

    monkeypatch.setattr(ai, 'suggest_steps', slow_answer)

    suggest(client, entry)

    assert titles(entry) == ['Added meanwhile']


def test_get_changes_nothing(client, entry, gemini):
    response = client.get(reverse('entry_suggest_steps', args=[entry.pk]))

    assert response.status_code == 405
    gemini.assert_not_called()


def test_ai_steps_can_be_redone_and_are_replaced(client, entry, gemini):
    """#180: steps saved by the AI (maybe in the wrong language) are replaced, not stacked."""
    answers(gemini, ['Pack boxes', 'Book movers'])
    suggest(client, entry)
    assert entry.can_suggest_steps
    answers(gemini, ['Call the landlord', 'Hand over the keys'])
    suggest(client, entry)
    assert titles(entry) == ['Call the landlord', 'Hand over the keys']


def test_typed_steps_are_never_replaced(client, entry, gemini):
    entry.add_subtask('Pack boxes', ai=True)
    entry.add_subtask('My own step')
    assert not entry.can_suggest_steps
    answers(gemini, ['Something else', 'Another one'])
    suggest(client, entry)
    assert titles(entry) == ['Pack boxes', 'My own step']
