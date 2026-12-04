"""S49: the AI finds todos in a long note."""

import json
from unittest.mock import Mock

import pytest
from django.urls import reverse

from entries import ai
from entries.models import Entry

pytestmark = pytest.mark.django_db

LONG_NOTE = 'Call the landlord and book a van. ' * 10


@pytest.fixture
def entry():
    return Entry.objects.create(title='Move house', note=LONG_NOTE)


@pytest.fixture
def gemini(monkeypatch):
    """Mock below find_todos, so the checking of the answer is tested too."""
    mock = Mock()
    monkeypatch.setattr(ai, '_ask_gemini', mock)
    return mock


def answers(gemini, todos):
    gemini.return_value = json.dumps({'todos': todos})


def find(client, entry):
    return client.post(reverse('entry_find_todos', args=[entry.pk]), follow=True)


def add(client, entry):
    return client.post(reverse('entry_add_todos', args=[entry.pk]), follow=True)


def edit_page(client, entry):
    return client.get(reverse('entry_edit', args=[entry.pk])).content.decode()


def test_found_todos_are_shown_but_not_saved(client, entry, gemini):
    answers(gemini, ['Call the landlord', 'Book a van'])

    page = find(client, entry).content.decode()

    assert 'Found 2 todos in this note.' in page
    assert 'Call the landlord' in page and 'Add them' in page
    assert Entry.objects.count() == 1
    assert 'landlord' in gemini.call_args.args[0]


def test_add_them_creates_open_entries_marked_with_their_source(client, entry, gemini):
    answers(gemini, ['Call the landlord', 'Book a van'])
    find(client, entry)

    page = add(client, entry).content.decode()

    new = Entry.objects.exclude(pk=entry.pk).order_by('pk')
    assert [(e.title, e.done, e.note) for e in new] == [
        ('Call the landlord', False, 'From: Move house (found by AI)'),
        ('Book a van', False, 'From: Move house (found by AI)'),
    ]
    assert 'Added 2 todos.' in page
    assert reverse('entry_add_todos', args=[entry.pk]) not in page


def test_a_second_click_adds_nothing(client, entry, gemini):
    answers(gemini, ['Book a van'])
    find(client, entry)
    assert 'Added 1 todo.' in add(client, entry).content.decode()

    assert 'Nothing to add.' in add(client, entry).content.decode()
    assert Entry.objects.count() == 2


def test_none_found(client, entry, gemini):
    answers(gemini, [])

    page = find(client, entry).content.decode()

    assert 'Found no todos in this note.' in page
    assert reverse('entry_add_todos', args=[entry.pk]) not in page


def test_answer_is_cleaned_and_cut_to_five(gemini):
    answers(gemini, ['  A ', '', 'a', 'x' * 250, 'B', 'C', 'D', 'E'])

    assert ai.find_todos(LONG_NOTE) == ['A', 'x' * 200, 'B', 'C', 'D']


@pytest.mark.parametrize('answer', [
    None, 'not json', '{}', '[]', '{"todos": "A"}', '{"todos": [1]}',
])
def test_failure_says_so_and_saves_nothing(client, entry, gemini, answer):
    gemini.return_value = answer

    page = find(client, entry).content.decode()

    assert 'Not available right now.' in page
    assert 'Found ' not in page
    assert Entry.objects.count() == 1


def test_a_timed_out_call_saves_nothing(client, entry, gemini):
    gemini.side_effect = TimeoutError

    assert 'Not available right now.' in find(client, entry).content.decode()
    assert Entry.objects.count() == 1


def test_short_note_has_no_button_and_no_call(client, gemini):
    short = Entry.objects.create(title='Short', note='Call mum')

    assert 'Find todos in this note' not in edit_page(client, short)
    find(client, short)
    gemini.assert_not_called()


def test_result_is_dropped_when_the_note_changes(client, entry, gemini):
    answers(gemini, ['Book a van'])
    find(client, entry)
    entry.note = 'Something else entirely. ' * 20
    entry.save()

    assert 'Found ' not in edit_page(client, entry)
    add(client, entry)
    assert Entry.objects.count() == 1


@pytest.mark.parametrize('name', ['entry_find_todos', 'entry_add_todos'])
def test_post_only(client, entry, gemini, name):
    assert client.get(reverse(name, args=[entry.pk])).status_code == 405
    gemini.assert_not_called()
