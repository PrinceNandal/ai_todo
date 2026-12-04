"""S17: manual tags (comma-separated in the form, clickable filter in the list)."""

import pytest
from django.urls import reverse

from entries.models import Entry, Tag

pytestmark = pytest.mark.django_db


def tag_names(entry):
    return [t.name for t in entry.tags.all()]


def add(client, **data):
    return client.post(reverse('entry_list'), {'title': 'Task', **data})


def test_add_form_has_an_optional_tags_field(client):
    form = client.get(reverse('entry_list')).context['form']

    assert 'tags' in form.fields
    assert not form.fields['tags'].required


def test_tags_are_saved_lower_case_without_empties_or_duplicates(client):
    response = add(client, tags=' Uni, shopping,, UNI ,  ')

    assert response.status_code == 302
    assert tag_names(Entry.objects.get()) == ['shopping', 'uni']


def test_entry_without_tags(client):
    add(client, tags='')

    assert tag_names(Entry.objects.get()) == []


def test_existing_tags_are_reused(client):
    add(client, tags='uni')
    add(client, tags='uni, home')

    assert Tag.objects.count() == 2


def test_too_long_tag_shows_error_and_saves_nothing(client):
    response = add(client, tags='ok, ' + 'x' * 31)

    assert response.status_code == 200
    assert 'at most 30 characters' in response.content.decode()
    assert Entry.objects.count() == 0


def test_tags_are_shown_as_links(client):
    add(client, tags='uni')

    content = client.get(reverse('entry_list')).content.decode()

    assert '<a class="tag" href="?tag=uni">uni</a>' in content


def test_edit_page_shows_the_current_tags(client):
    add(client, tags='uni, home')
    entry = Entry.objects.get()

    content = client.get(reverse('entry_edit', args=[entry.pk])).content.decode()

    assert 'value="home, uni"' in content


@pytest.mark.parametrize(
    ('new_tags', 'expected'),
    [('uni, sport', ['sport', 'uni']), ('', [])],
    ids=['change', 'remove all'],
)
def test_edit_changes_the_tags(client, new_tags, expected):
    add(client, tags='uni, home')
    entry = Entry.objects.get()

    client.post(reverse('entry_edit', args=[entry.pk]), {'title': 'Task', 'tags': new_tags})

    assert tag_names(entry) == expected


def test_tag_filter_shows_only_entries_with_that_tag(client):
    add(client, title='Read paper', tags='uni')
    add(client, title='Buy milk', tags='shopping')
    add(client, title='No tags')

    response = client.get(reverse('entry_list') + '?tag=UNI')

    # Check the listed entries: the "Added ..." messages also name the titles.
    assert [e.title for e in response.context['entries']] == ['Read paper']
    assert 'Show all tags' in response.content.decode()


def test_tag_filter_works_with_open_done_filter(client):
    add(client, title='Open uni', tags='uni')
    add(client, title='Done uni', tags='uni')
    Entry.objects.filter(title='Done uni').update(done=True)

    response = client.get(reverse('entry_list') + '?show=open&tag=uni')

    assert [e.title for e in response.context['entries']] == ['Open uni']


def test_unknown_tag_says_so(client):
    add(client, tags='uni')

    content = client.get(reverse('entry_list') + '?tag=sport').content.decode()

    assert 'No entries with the tag "sport".' in content
