"""S43: select several entries and mark them done or delete them at once."""

from datetime import date

import pytest
from django.test import Client
from django.urls import reverse

from entries.models import Entry, Tag

pytestmark = pytest.mark.django_db

URL = reverse('entry_bulk')


@pytest.fixture
def three():
    return [Entry.objects.create(title=title) for title in ['A', 'B', 'C']]


def bulk(client, action, ids):
    response = client.post(URL, {'action': action, 'ids': ids}, follow=True)
    return [str(m) for m in response.context['messages']]


def state():
    return sorted((e.title, e.done) for e in Entry.objects.all())


@pytest.mark.parametrize(('count', 'message'), [
    (1, 'Marked 1 entry as done.'), (3, 'Marked 3 entries as done.'),
])
def test_mark_done(client, three, count, message):
    assert bulk(client, 'done', [e.pk for e in three[:count]]) == [message]
    assert [done for _, done in state()] == [True] * count + [False] * (3 - count)
    assert Entry.objects.filter(done_at__isnull=False).count() == count


def test_already_done_entries_keep_their_time(client, three):
    bulk(client, 'done', [three[0].pk])
    first = Entry.objects.get(pk=three[0].pk).done_at

    assert bulk(client, 'done', [three[0].pk, three[1].pk]) == ['Marked 1 entry as done.']
    assert Entry.objects.get(pk=three[0].pk).done_at == first
    assert bulk(client, 'done', [three[0].pk]) == ['The selected entries are already done.']


@pytest.mark.parametrize(('count', 'message'), [
    (1, 'Deleted 1 entry.'), (2, 'Deleted 2 entries.'),
])
def test_delete(client, three, count, message):
    three[0].add_subtask('step')  # cascaded rows are not counted

    assert bulk(client, 'delete', [e.pk for e in three[:count]]) == [message]
    assert Entry.objects.count() == 3 - count


@pytest.mark.parametrize('action', ['done', 'delete'])
@pytest.mark.parametrize('ids', [[], ['999'], ['abc', '-1', '', '9' * 30]], ids=['none', 'missing', 'junk'])
def test_nothing_selected_changes_nothing(client, three, action, ids):
    assert bulk(client, action, ids) == ['No entries selected.']
    assert state() == [('A', False), ('B', False), ('C', False)]


def test_unknown_ids_are_ignored(client, three):
    assert bulk(client, 'delete', [three[0].pk, 999, 'abc']) == ['Deleted 1 entry.']


def test_unknown_action_changes_nothing(client, three):
    bulk(client, 'nonsense', [three[0].pk])

    assert Entry.objects.count() == 3


def test_get_is_refused(client, three):
    assert client.get(URL, {'action': 'delete', 'ids': three[0].pk}).status_code == 405
    assert Entry.objects.count() == 3


def test_post_without_csrf_token_is_refused(three):
    response = Client(enforce_csrf_checks=True).post(URL, {'action': 'delete', 'ids': three[0].pk})

    assert response.status_code == 403
    assert Entry.objects.count() == 3


def test_each_card_has_a_named_checkbox(client, three):
    page = client.get(reverse('entry_list')).content.decode()

    assert f'name="ids" value="{three[0].pk}" form="bulk-form"' in page
    assert '<span class="visually-hidden">Select: A</span>' in page
    assert 'onclick="return confirmBulkDelete()"' in page


@pytest.mark.parametrize('action', ['done', 'delete'])
def test_returns_to_the_filtered_view(client, three, action):
    came_from = '/?show=open&sort=due&q=A'

    response = client.post(URL, {'action': action, 'ids': [three[0].pk], 'next': came_from})

    assert response.url == came_from


def test_an_outside_next_falls_back_to_the_list(client, three):
    response = client.post(URL, {'action': 'done', 'ids': [three[0].pk], 'next': 'https://evil.example/'})

    assert response.url == reverse('entry_list')


def test_the_form_sends_the_current_view(client, three):
    page = client.get(reverse('entry_list'), {'show': 'open', 'sort': 'due'}).content.decode()

    form = page[page.index('id="bulk-form"'):]
    form = form[:form.index('</form>')]
    assert 'name="next" value="/?show=open&amp;sort=due"' in form


def test_repeating_entries_continue_once(client):
    entry = Entry.objects.create(title='Water plants', due_date=date(2026, 12, 4), repeat='weekly')
    entry.tags.add(Tag.objects.create(name='home'))
    once = Entry.objects.create(title='Once', due_date=date(2026, 12, 4))

    assert bulk(client, 'done', [entry.pk, once.pk]) == ['Marked 2 entries as done.']

    following = Entry.objects.get(repeats_from=entry)
    assert (following.due_date, following.done, following.repeat) == (date(2026, 12, 11), False, 'weekly')
    assert [t.name for t in following.tags.all()] == ['home']
    assert Entry.objects.count() == 3
    # Undo and mark done again: no second follow-up.
    client.post(reverse('entry_toggle', args=[entry.pk]))
    bulk(client, 'done', [entry.pk])
    assert Entry.objects.count() == 3


def test_pinned_entries_can_be_selected(client):
    entry = Entry.objects.create(title='Pinned one', pinned=True)

    assert f'name="ids" value="{entry.pk}"' in client.get(reverse('entry_list')).content.decode()
    assert bulk(client, 'done', [entry.pk]) == ['Marked 1 entry as done.']

