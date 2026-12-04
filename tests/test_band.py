"""S48: decorative gradient band."""

import re

import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


def band(client, url_name='entry_list'):
    content = client.get(reverse(url_name)).content.decode()
    return content, re.search(r'<div class="band" aria-hidden="true">(.*?)</div>', content).group(1)


def test_band_has_60_hidden_slabs_and_nothing_focusable(client):
    _, slabs = band(client)
    assert slabs.count('<span style="--i: ') == 60
    assert '--i: 0"' in slabs and '--i: 59"' in slabs
    assert not re.search(r'<(a|button|input|select|textarea)\b|tabindex', slabs)


def test_band_is_on_every_page_under_the_header(client):
    for name in ('entry_list', 'entry_review', 'calendar'):
        content, _ = band(client, name)
        assert content.index('</header>') < content.index('class="band"')


def test_band_stops_for_reduced_motion_and_hides_on_phones(client):
    content, _ = band(client)
    assert '@media (prefers-reduced-motion: reduce) { .band span { animation: none; } }' in content
    phone = content[content.index('@media (max-width: 36rem) {\n      body'):]
    assert '.band { display: none; }' in phone


def test_band_uses_no_javascript(client):
    content, _ = band(client)
    scripts = ' '.join(re.findall(r'<script>(.*?)</script>', content, re.DOTALL))
    assert 'band' not in scripts
