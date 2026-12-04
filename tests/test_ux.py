"""S26 and S45 UX checks for interactions and shared visual contracts."""

import re

import pytest
from django.conf import settings
from django.urls import reverse

from entries.models import Entry

pytestmark = pytest.mark.django_db


def page(client, query=''):
    return client.get(reverse('entry_list') + query).content.decode()


def _contrast_ratio(foreground, background):
    def luminance(color):
        channels = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
        linear = [
            value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
            for value in channels
        ]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    lighter, darker = sorted(
        (luminance(foreground), luminance(background)), reverse=True
    )
    return (lighter + 0.05) / (darker + 0.05)


def _token_color(declarations, name):
    match = re.search(rf'{re.escape(name)}:\s*(#[0-9a-fA-F]{{6}})', declarations)
    assert match is not None
    return match.group(1)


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


def test_light_by_default_with_a_dark_switch(client):
    # S58: design B is light; dark is a choice kept in the browser.
    content = page(client)

    assert '@media (prefers-color-scheme: dark)' not in content
    assert ':root[data-theme="dark"] {' in content
    assert 'color-scheme: dark' in content
    assert '<button type="button" class="theme-toggle" id="theme-toggle" aria-pressed="false">Dark</button>' in content
    assert "localStorage.getItem('theme') === 'dark'" in content


def test_tempo_tokens_fonts_and_header_are_rendered(client):
    content = page(client)

    for token in ('--page', '--panel', '--field', '--line', '--ink', '--muted',
                  '--done-text', '--accent', '--danger'):
        assert token in content
    assert 'SpaceGrotesk-variable.ttf' in content
    assert 'Inter-variable.ttf' in content
    assert 'font-family: "Inter", system-ui, sans-serif' in content
    assert 'font-family: "Space Grotesk", system-ui, sans-serif' in content
    assert 'class="main-nav"' in content
    assert 'class="header-search"' in content
    assert 'Notes &amp; Todos' in content


def test_tempo_fonts_are_self_hosted_with_their_licenses():
    fonts = settings.BASE_DIR / 'entries' / 'static' / 'fonts'

    assert (fonts / 'Inter-variable.ttf').is_file()
    assert (fonts / 'SpaceGrotesk-variable.ttf').is_file()
    assert 'SIL Open Font License' in (fonts / 'Inter-OFL.txt').read_text()
    assert 'SIL Open Font License' in (fonts / 'SpaceGrotesk-OFL.txt').read_text()


def test_tempo_color_tokens_meet_contrast_and_hold_all_hex_values(client):
    content = page(client)
    styles = re.search(r'<style>(.*?)</style>', content, re.DOTALL).group(1)
    roots = re.findall(r':root(?:\[data-theme="dark"\])?\s*\{([^}]*)\}', styles)
    assert len(roots) == 2

    for declarations in roots:
        panel = _token_color(declarations, '--panel')
        muted = _token_color(declarations, '--muted')
        accent = _token_color(declarations, '--accent')
        danger_bg = _token_color(declarations, '--danger-bg')
        danger_on_bg = _token_color(declarations, '--danger-on-bg')
        assert _contrast_ratio(muted, panel) >= 4.5
        assert _contrast_ratio('#FFFFFF', accent) >= 4.5
        assert _contrast_ratio(danger_on_bg, danger_bg) >= 4.5

    styles_without_tokens = re.sub(r':root(?:\[data-theme="dark"\])?\s*\{[^}]*\}', '', styles)
    assert re.search(r'#[0-9a-fA-F]{3,8}\b', styles_without_tokens) is None


def test_quick_add_is_a_52px_tempo_pill_and_search_is_in_header(client):
    content = page(client)

    assert 'height: 52px' in content
    assert 'Add a todo… e.g. Dentist tomorrow 4pm' in content
    assert 'class="header-search"' in content
    assert '<form method="get" action="' in content
    assert '<span class="quick-add-plus" aria-hidden="true">+</span>' in content
    assert '<button type="submit" aria-label="Quick add">Enter ↵</button>' in content
    assert content.index('quick-add-plus') < content.index('id="quick-add-text"')
    assert content.index('id="quick-add-text"') < content.index('aria-label="Quick add"')


def test_header_search_preserves_list_filters_and_sort(client):
    content = page(
        client,
        '?q=milk&show=done&sort=due&when=today&tag=work',
    )

    assert 'value="milk"' in content
    for name, value in (
        ('show', 'done'),
        ('sort', 'due'),
        ('when', 'today'),
        ('tag', 'work'),
    ):
        assert f'name="{name}" value="{value}"' in content


def test_header_navigation_and_heading_follow_due_date_filter(client):
    content = page(client, '?when=today')

    # S47: the Today view's heading is the greeting.
    assert '<h1 class="greeting">Good ' in content
    assert 'aria-current="page">[ Today ]</a>' in content
    assert 'aria-current="page">[ All todos ]</a>' not in content
