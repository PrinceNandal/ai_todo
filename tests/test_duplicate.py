"""S53: duplicate an entry."""

from datetime import date, time

import pytest
from django.test import Client
from django.urls import reverse

from entries.models import Entry, Tag

pytestmark = pytest.mark.django_db


@pytest.fixture
def entry():
    entry = Entry.objects.create(
        title='Weekly report', note='Send to Anna', priority='high', summary='Short',
        due_date=date(2026, 12, 4), due_time=time(16), ai_priority=True, ai_tags=True,
    )
    entry.set_done(True)
    entry.save()
    entry.tags.add(Tag.objects.create(name='work'))
    first = entry.add_subtask('Collect numbers')
    first.done = True
    first.save()
    entry.add_subtask('Write it')
    return entry


def duplicate(client, entry, **kwargs):
    return client.post(reverse('entry_duplicate', args=[entry.pk]), **kwargs)


def test_copies_the_content_and_opens_the_copy(client, entry):
    response = duplicate(client, entry)

    copy = Entry.objects.exclude(pk=entry.pk).get()
    assert response.url == reverse('entry_edit', args=[copy.pk])
    assert (copy.title, copy.note, copy.priority) == ('Weekly report (copy)', 'Send to Anna', 'high')
    assert [t.name for t in copy.tags.all()] == ['work']
    assert [(s.title, s.done) for s in copy.subtasks.all()] == [
        ('Collect numbers', False), ('Write it', False),
    ]
    assert Tag.objects.count() == 1


def test_does_not_copy_date_state_summary_or_ai_marks(client, entry):
    duplicate(client, entry)

    copy = Entry.objects.exclude(pk=entry.pk).get()
    assert (copy.done, copy.done_at, copy.due_date, copy.due_time) == (False, None, None, None)
    assert (copy.summary, copy.ai_priority, copy.ai_tags) == ('', False, False)


def test_the_original_stays_as_it_was(client, entry):
    duplicate(client, entry)

    entry.refresh_from_db()
    assert (entry.title, entry.done, entry.summary) == ('Weekly report', True, 'Short')
    assert [s.done for s in entry.subtasks.all()] == [True, False]


def test_message_names_the_original(client, entry):
    page = duplicate(client, entry, follow=True).content.decode()

    assert 'Copied &quot;Weekly report&quot;.' in page


def test_a_long_title_still_fits(client):
    entry = Entry.objects.create(title='x' * 200)

    duplicate(client, entry)

    copy = Entry.objects.exclude(pk=entry.pk).get()
    assert copy.title == 'x' * 193 + ' (copy)'


def test_button_is_on_the_edit_page(client, entry):
    page = client.get(reverse('entry_edit', args=[entry.pk])).content.decode()

    assert reverse('entry_duplicate', args=[entry.pk]) in page


def test_post_only_with_csrf(client, entry):
    url = reverse('entry_duplicate', args=[entry.pk])

    assert client.get(url).status_code == 405
    assert Client(enforce_csrf_checks=True).post(url).status_code == 403
    assert Entry.objects.count() == 1


def test_unknown_entry_is_404(client):
    assert client.post(reverse('entry_duplicate', args=[999])).status_code == 404
