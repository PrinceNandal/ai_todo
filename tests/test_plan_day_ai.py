"""D13: ai.plan_day checks the AI's answer (it had no tests of its own)."""

import json
from unittest.mock import Mock

import pytest

from entries import ai

ENTRIES = [{'id': 1, 'title': 'Pay rent'}, {'id': 2, 'title': 'Call mum'},
           {'id': 3, 'title': 'Buy milk'}, {'id': 4, 'title': 'Read book'}]


@pytest.fixture
def gemini(monkeypatch):
    mock = Mock()
    monkeypatch.setattr(ai, '_ask_gemini', mock)
    return mock


def test_good_answer_is_returned_cleaned(gemini):
    gemini.return_value = json.dumps({'plan': [
        {'id': 2, 'reason': '  Quick call.  '},
        {'id': 1, 'reason': 'x' * 300},
    ]})

    plan = ai.plan_day(ENTRIES)

    assert plan == [{'id': 2, 'reason': 'Quick call.'}, {'id': 1, 'reason': 'x' * 200}]
    assert 'Pay rent' in gemini.call_args.args[0]


def test_bad_items_are_skipped_and_plan_is_cut_to_three(gemini):
    gemini.return_value = json.dumps({'plan': [
        'not a dict',
        {'id': 99, 'reason': 'Unknown id'},
        {'id': '1', 'reason': 'Id as text'},
        {'id': True, 'reason': 'Bool id'},
        {'id': 1, 'reason': ''},
        {'id': 1, 'reason': 7},
        {'id': 1, 'reason': 'First'},
        {'id': 1, 'reason': 'Repeated'},
        {'id': 2, 'reason': 'Second'},
        {'id': 3, 'reason': 'Third'},
        {'id': 4, 'reason': 'Fourth'},
    ]})

    assert ai.plan_day(ENTRIES) == [
        {'id': 1, 'reason': 'First'},
        {'id': 2, 'reason': 'Second'},
        {'id': 3, 'reason': 'Third'},
    ]


@pytest.mark.parametrize('answer', [
    None,
    'not json',
    json.dumps(['a list']),
    json.dumps({'plan': 'not a list'}),
    json.dumps({'other': []}),
])
def test_no_plan_without_a_usable_answer(gemini, answer):
    gemini.return_value = answer

    assert ai.plan_day(ENTRIES) is None


def test_no_plan_when_the_call_fails(gemini):
    gemini.side_effect = RuntimeError('boom')

    assert ai.plan_day(ENTRIES) is None
