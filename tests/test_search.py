"""S37: search handles umlauts and tags, and the counts follow it."""

import pytest
from django.urls import reverse

from entries.models import Entry, Tag

pytestmark = pytest.mark.django_db


def page(client, **query):
    return client.get(reverse('entry_list'), query).content.decode()


def found(client, q):
    return sorted(e.title for e in client.get(reverse('entry_list'), {'q': q}).context['entries'])


@pytest.mark.parametrize('q', ['über', 'ÜBER', 'Über'])
def test_search_ignores_case_for_umlauts(client, q):
    Entry.objects.create(title='Überweisung')
    Entry.objects.create(title='Note only', note='ÜBER den Wolken')
    Entry.objects.create(title='Uber ride')

    assert found(client, q) == ['Note only', 'Überweisung']


def test_search_matches_tag_names_once(client):
    entry = Entry.objects.create(title='Buy books')
    entry.tags.add(Tag.objects.create(name='büro'), Tag.objects.create(name='bürobedarf'))
    Entry.objects.create(title='Call mum')

    assert found(client, 'BÜRO') == ['Buy books']


def test_counts_follow_the_search_but_not_the_open_done_filter(client):
    Entry.objects.create(title='Buy milk')
    Entry.objects.create(title='Buy bread', done=True)
    Entry.objects.create(title='Call mum', done=True)

    content = page(client, q='buy', show='open')

    assert '>Open (1)</a>' in content
    assert '>Done (1)</a>' in content
    assert '>All (2)</a>' in content


def test_filter_links_keep_the_tag_they_count(client):
    Entry.objects.create(title='Buy books').tags.add(Tag.objects.create(name='uni'))

    assert 'href="?tag=uni&amp;show=done"' in page(client, tag='uni')


@pytest.mark.parametrize(('query', 'message'), [
    ({'q': 'zzz'}, 'No entries match "zzz".'),
    ({'q': 'zzz', 'show': 'done'}, 'No done entries match "zzz".'),
    ({'q': 'zzz', 'show': 'open'}, 'No open entries match "zzz".'),
])
def test_empty_message_names_the_filter(client, query, message):
    Entry.objects.create(title='Buy milk')

    content = page(client, **query)

    assert f'{message} <a href="/">Show all</a>' in content


def test_search_text_in_the_empty_message_is_escaped(client):
    assert '<script>x' not in page(client, q='<script>x')


def test_clear_done_stays_when_the_search_finds_no_done_entry(client):
    Entry.objects.create(title='Buy milk', done=True)

    assert reverse('entry_clear_done') in page(client, q='zzz')


@pytest.mark.parametrize(('query', 'message'), [
    ({'tag': 'uni', 'show': 'done'}, 'No done entries with the tag "uni".'),
    ({'tag': 'uni', 'q': 'zzz'}, 'No entries with the tag "uni" match "zzz".'),
])
def test_empty_message_names_the_tag_filter_too(client, query, message):
    Entry.objects.create(title='Buy books').tags.add(Tag.objects.create(name='uni'))

    assert f'{message} <a href="/">Show all</a>' in page(client, **query)
