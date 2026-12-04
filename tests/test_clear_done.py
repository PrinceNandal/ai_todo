"""S24: delete all done entries at once."""

import pytest
from django.urls import reverse

from entries.models import Entry, Tag

pytestmark = pytest.mark.django_db

URL = reverse('entry_clear_done')


def titles():
    return sorted(Entry.objects.values_list('title', flat=True))


@pytest.fixture
def entries():
    tag = Tag.objects.create(name='uni')
    Entry.objects.create(title='Open one')
    Entry.objects.create(title='Done one', done=True).tags.add(tag)
    Entry.objects.create(title='Done two', done=True).tags.add(tag)


def test_only_done_entries_are_deleted(client, entries):
    response = client.post(URL)

    assert response.status_code == 302
    assert response.url == reverse('entry_list')
    assert titles() == ['Open one']
    assert Tag.objects.filter(name='uni').exists()


def test_message_counts_entries_not_tag_links(client, entries):
    response = client.post(URL, follow=True)

    assert 'Deleted 2 done entries.' in response.content.decode()


def test_get_changes_nothing(client, entries):
    response = client.get(URL)

    assert response.status_code == 405
    assert titles() == ['Done one', 'Done two', 'Open one']


@pytest.mark.parametrize('query', ['', '?show=open', '?q=nothing'])
def test_button_is_shown_when_there_are_done_entries(client, entries, query):
    content = client.get(reverse('entry_list') + query).content.decode()

    assert f'action="{URL}"' in content
    assert 'Delete all done entries?' in content
    assert 'class="clear-done-form"' in content
    assert '<button class="clear-done" type="submit">Clear done</button>' in content


def test_button_is_hidden_without_done_entries(client):
    Entry.objects.create(title='Open one')

    content = client.get(reverse('entry_list')).content.decode()

    assert f'action="{URL}"' not in content
