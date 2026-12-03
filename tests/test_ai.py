import datetime
import json
import threading
from unittest.mock import Mock

import pytest

from entries import ai

TODAY = datetime.date(2026, 12, 3)
TEXT = 'go shopping tomorrow at 4 p.m.'
GOOD = {'title': 'Go shopping', 'due_date': '2026-12-04', 'due_time': '16:00'}


@pytest.fixture(autouse=True)
def client_class(monkeypatch):
    """Replace the Gemini client in every test: no real network calls."""
    monkeypatch.setenv('GEMINI_API_KEY', 'test-key')
    monkeypatch.setenv('GEMINI_MODEL', 'test-model')
    mock = Mock()
    monkeypatch.setattr(ai.genai, 'Client', mock)
    return mock


@pytest.fixture
def generate(client_class):
    return client_class.return_value.models.generate_content


def answer(generate, text):
    generate.return_value = Mock(text=text)


def test_good_json_returns_parsed_data(client_class, generate):
    answer(generate, json.dumps(GOOD))

    assert ai.parse_quick_add(TEXT, TODAY) == GOOD
    options = client_class.call_args.kwargs
    assert options['api_key'] == 'test-key'
    assert options['http_options'].timeout == 10_000
    call = generate.call_args.kwargs
    assert call['model'] == 'test-model'
    assert '2026-12-03' in call['contents']
    assert TEXT in call['contents']


def test_date_and_time_may_be_null(generate):
    answer(generate, '{"title": "Call mum", "due_date": null, "due_time": null}')

    assert ai.parse_quick_add('Call mum', TODAY) == {
        'title': 'Call mum', 'due_date': None, 'due_time': None,
    }


@pytest.mark.parametrize('text', [
    'not json',
    '',
    None,
    'null',
    '[]',
    '"text"',
    '{}',
    json.dumps({**GOOD, 'title': '  '}),
    json.dumps({**GOOD, 'title': 5}),
    json.dumps({**GOOD, 'title': 'x' * 201}),
    json.dumps({**GOOD, 'due_date': 'tomorrow'}),
    json.dumps({**GOOD, 'due_date': '2026-02-30'}),
    json.dumps({**GOOD, 'due_time': '4 pm'}),
    json.dumps({**GOOD, 'due_time': '16:00+01:00'}),
    json.dumps({**GOOD, 'due_time': 16}),
])
def test_bad_answer_returns_none(generate, text):
    answer(generate, text)

    assert ai.parse_quick_add(TEXT, TODAY) is None


@pytest.mark.parametrize('name', ['GEMINI_API_KEY', 'GEMINI_MODEL'])
@pytest.mark.parametrize('value', [None, '', '  '])
def test_missing_setting_returns_none_without_a_call(
    monkeypatch, client_class, name, value
):
    if value is None:
        monkeypatch.delenv(name)
    else:
        monkeypatch.setenv(name, value)

    assert ai.parse_quick_add(TEXT, TODAY) is None
    client_class.assert_not_called()


def test_exception_returns_none(generate):
    generate.side_effect = RuntimeError('API down')

    assert ai.parse_quick_add(TEXT, TODAY) is None


def test_slow_call_returns_none(monkeypatch, generate):
    monkeypatch.setattr(ai, 'TIMEOUT_SECONDS', 0.05)
    release = threading.Event()
    started = threading.Event()

    def slow(**kwargs):
        started.set()
        release.wait(5)
        return Mock(text=json.dumps(GOOD))

    generate.side_effect = slow

    try:
        assert ai.parse_quick_add(TEXT, TODAY) is None
        assert started.is_set()
    finally:
        release.set()


@pytest.mark.parametrize('priority', ['low', 'medium', 'high'])
def test_suggest_priority_returns_the_answer(generate, priority):
    answer(generate, json.dumps({'priority': priority}))

    assert ai.suggest_priority('Pay rent', 'due today') == priority
    prompt = generate.call_args.kwargs['contents']
    assert 'Pay rent' in prompt
    assert 'due today' in prompt


@pytest.mark.parametrize('text', [
    'not json', '', None, 'null', '[]', '{}',
    '{"priority": "urgent"}', '{"priority": "High"}', '{"priority": null}',
])
def test_suggest_priority_bad_answer_returns_none(generate, text):
    answer(generate, text)

    assert ai.suggest_priority('Pay rent', '') is None


def test_suggest_priority_exception_returns_none(generate):
    generate.side_effect = RuntimeError('API down')

    assert ai.suggest_priority('Pay rent', '') is None


def test_suggest_priority_without_key_makes_no_call(monkeypatch, client_class):
    monkeypatch.delenv('GEMINI_API_KEY')

    assert ai.suggest_priority('Pay rent', '') is None
    client_class.assert_not_called()
