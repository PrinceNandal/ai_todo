import datetime

import pytest
from django.urls import reverse

from entries.models import Entry

pytestmark = pytest.mark.django_db


def test_pin_toggle_is_post_only(client):
    entry = Entry.objects.create(title='Task')

    assert client.get(reverse('entry_pin', args=[entry.pk])).status_code == 405

    response = client.post(reverse('entry_pin', args=[entry.pk]))
    assert response.status_code == 302
    entry.refresh_from_db()
    assert entry.pinned is True

    client.post(reverse('entry_pin', args=[entry.pk]))
    entry.refresh_from_db()
    assert entry.pinned is False


@pytest.mark.parametrize('sort', [None, 'due'])
def test_pinned_open_entries_precede_other_open_entries(client, sort):
    Entry.objects.create(title='Unpinned open', due_date=datetime.date(2026, 12, 1))
    pinned = Entry.objects.create(
        title='Pinned open',
        pinned=True,
        due_date=datetime.date(2026, 12, 5),
    )
    Entry.objects.create(title='Done entry', done=True)

    query = {'sort': sort} if sort else {}
    response = client.get(reverse('entry_list'), query)

    titles = [entry.title for entry in response.context['entries']]
    assert titles.index('Pinned open') < titles.index('Unpinned open')
    assert titles.index('Pinned open') < titles.index('Done entry')
    assert pinned.pinned is True


def test_pinning_is_rendered(client):
    Entry.objects.create(title='Pinned task', pinned=True)

    content = client.get(reverse('entry_list')).content.decode()

    assert '>Pinned</span>' in content
    assert 'Unpin' in content
