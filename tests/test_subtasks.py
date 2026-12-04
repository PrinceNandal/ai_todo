"""S29: an entry can have a checklist of steps."""

import pytest
from django.urls import reverse

from entries.models import Entry, Subtask

pytestmark = pytest.mark.django_db


@pytest.fixture
def entry():
    return Entry.objects.create(title='Move house')


def steps(entry):
    return list(entry.subtasks.values_list('title', 'done'))


def add(client, entry, title, **kwargs):
    return client.post(reverse('subtask_add', args=[entry.pk]), {'title': title}, **kwargs)


def html(client, url):
    return client.get(url).content.decode()


def test_added_steps_keep_their_order(client, entry):
    response = add(client, entry, '  Pack boxes  ')
    add(client, entry, 'Book a van')

    assert response.url == reverse('entry_edit', args=[entry.pk])
    assert steps(entry) == [('Pack boxes', False), ('Book a van', False)]


@pytest.mark.parametrize(
    ('title', 'error'),
    [('', 'Please enter a step.'), ('   ', 'Please enter a step.'), ('x' * 201, 'at most 200')],
    ids=['empty', 'spaces', 'too long'],
)
def test_bad_step_title_shows_an_error(client, entry, title, error):
    response = add(client, entry, title, follow=True)

    assert error in response.content.decode()
    assert steps(entry) == []


@pytest.mark.parametrize(('source', 'target'), [({}, 'list'), ({'from': 'edit'}, 'edit')])
def test_toggle_ticks_and_unticks_and_returns(client, entry, source, target):
    step = entry.add_subtask('Pack boxes')
    url = reverse('subtask_toggle', args=[step.pk])
    back = reverse('entry_list') if target == 'list' else reverse('entry_edit', args=[entry.pk])

    response = client.post(url, source)
    assert response.url == back
    assert steps(entry) == [('Pack boxes', True)]

    client.post(url, source)
    assert steps(entry) == [('Pack boxes', False)]


def test_delete_removes_only_that_step(client, entry):
    first = entry.add_subtask('Pack boxes')
    entry.add_subtask('Book a van')

    response = client.post(reverse('subtask_delete', args=[first.pk]))

    assert response.url == reverse('entry_edit', args=[entry.pk])
    assert steps(entry) == [('Book a van', False)]


@pytest.mark.parametrize('name', ['subtask_add', 'subtask_toggle', 'subtask_delete'])
def test_get_changes_nothing(client, entry, name):
    step = entry.add_subtask('Pack boxes')
    pk = entry.pk if name == 'subtask_add' else step.pk

    assert client.get(reverse(name, args=[pk])).status_code == 405
    assert steps(entry) == [('Pack boxes', False)]


@pytest.mark.parametrize('name', ['subtask_add', 'subtask_toggle', 'subtask_delete'])
def test_unknown_id_is_404(client, name):
    assert client.post(reverse(name, args=[999])).status_code == 404


def test_list_shows_steps_and_progress(client, entry):
    for title in ['Pack boxes', 'Book a van', 'Clean', 'Hand over keys']:
        entry.add_subtask(title)
    Subtask.objects.filter(title__in=['Pack boxes', 'Clean']).update(done=True)

    page = html(client, reverse('entry_list'))

    assert 'Steps done: 2/4' in page
    assert 'Hand over keys' in page
    assert page.count('aria-pressed="true"') == 2


def test_entry_without_steps_shows_no_progress(client, entry):
    assert 'Steps done' not in html(client, reverse('entry_list'))


def test_edit_page_shows_the_checklist(client, entry):
    entry.add_subtask('Pack boxes')

    page = html(client, reverse('entry_edit', args=[entry.pk]))

    assert 'Checklist (0/1 done)' in page
    assert 'Pack boxes' in page
    assert 'name="from" value="edit"' in page


def test_marking_the_entry_done_keeps_its_steps(client, entry):
    entry.add_subtask('Pack boxes')

    client.post(reverse('entry_toggle', args=[entry.pk]))

    assert steps(entry) == [('Pack boxes', False)]


def test_saving_the_entry_keeps_its_steps(client, entry):
    entry.add_subtask('Pack boxes')

    client.post(reverse('entry_edit', args=[entry.pk]), {'title': 'Move flat'})

    assert steps(entry) == [('Pack boxes', False)]


def test_deleting_the_entry_deletes_its_steps(client, entry):
    entry.add_subtask('Pack boxes')

    client.post(reverse('entry_delete', args=[entry.pk]))

    assert not Subtask.objects.exists()


def test_clear_done_counts_entries_not_steps(client, entry):
    entry.add_subtask('Pack boxes')
    entry.add_subtask('Book a van')
    client.post(reverse('entry_toggle', args=[entry.pk]))

    response = client.post(reverse('entry_clear_done'), follow=True)

    assert 'Deleted 1 done entries.' in response.content.decode()
    assert not Subtask.objects.exists()
