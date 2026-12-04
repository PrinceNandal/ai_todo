"""S26: UX fixes from the UX review (busy buttons, search info, AI badge text)."""

import pytest
from django.urls import reverse

from entries.models import Entry

pytestmark = pytest.mark.django_db


def page(client, query=''):
    return client.get(reverse('entry_list') + query).content.decode()


def test_add_forms_show_busy_text_after_submit(client):
    content = page(client)

    assert content.count("onsubmit=\"busy(this, 'Adding…')\"") == 2
    assert 'function busy(form, text)' in content


def test_summarize_shows_busy_text(client):
    Entry.objects.create(title='Long', note='word ' * 80)

    assert "onsubmit=\"busy(this, 'Summarizing…')\"" in page(client)


def test_search_shows_result_count_and_clear_link(client):
    Entry.objects.create(title='Buy milk')
    Entry.objects.create(title='Buy bread')
    Entry.objects.create(title='Call mum')

    content = page(client, '?q=buy&sort=due')

    assert '2 results for “buy”' in content
    assert '<a href="?sort=due">Clear search</a>' in content


def test_one_result_is_singular(client):
    Entry.objects.create(title='Buy milk')

    assert '1 result for “milk”' in page(client, '?q=milk')


def test_no_search_info_without_a_search(client):
    Entry.objects.create(title='Buy milk')

    assert 'Clear search' not in page(client)


def test_ai_badge_says_ai_suggested(client):
    Entry.objects.create(title='Go shopping', ai_priority=True)

    assert '>AI suggested</span>' in page(client)


def test_keyboard_shortcut_hint_is_shown(client):
    assert 'Press <kbd>n</kbd> to add, <kbd>/</kbd> to search' in page(client)


def test_dark_mode_uses_the_system_preference(client):
    content = page(client)

    assert '@media (prefers-color-scheme: dark)' in content
    assert 'color-scheme: dark' in content
