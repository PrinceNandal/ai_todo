"""D12: guards that keep the security checks true as new views are added."""

import os
import subprocess
import sys
from pathlib import Path

import pytest
from django.urls import get_resolver, reverse

pytestmark = pytest.mark.django_db

SRC = Path(__file__).resolve().parent.parent / 'src'
# Pages that may be opened with GET; every other URL must refuse it.
GET_PAGES = {'entry_list', 'entry_edit', 'entry_review', 'backup', 'backup_download'}


def entry_url_names():
    return [p.name for p in get_resolver('entries.urls').url_patterns]


@pytest.mark.parametrize('name', [n for n in entry_url_names() if n not in GET_PAGES])
def test_actions_refuse_get(client, name):
    """GET must never change data: every action is POST only (require_POST)."""
    pattern = next(p for p in get_resolver('entries.urls').url_patterns if p.name == name)
    args = [1] if '<int:pk>' in str(pattern.pattern) else []

    assert client.get(reverse(name, args=args)).status_code == 405


def run_settings(**env):
    """Import the settings in a fresh Python with the given environment."""
    full = {**os.environ, 'DJANGO_SETTINGS_MODULE': 'config.settings', **env}
    return subprocess.run(
        [sys.executable, '-c', 'import django; django.setup()'],
        cwd=SRC, env=full, capture_output=True, text=True,
    )


def test_no_debug_refuses_the_public_dev_key():
    result = run_settings(DJANGO_DEBUG='False', DJANGO_SECRET_KEY='')

    assert result.returncode != 0
    assert 'Set DJANGO_SECRET_KEY' in result.stderr


def test_no_debug_starts_with_an_own_key():
    assert run_settings(DJANGO_DEBUG='False', DJANGO_SECRET_KEY='a-real-key').returncode == 0


def test_debug_works_without_a_key():
    assert run_settings(DJANGO_DEBUG='True', DJANGO_SECRET_KEY='').returncode == 0
