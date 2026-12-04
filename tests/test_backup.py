"""S52: download all entries as JSON and import them again."""

import json
from datetime import date, datetime, time, timezone as dt_timezone

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone

from entries import backup
from entries.models import Entry, Subtask, Tag

pytestmark = pytest.mark.django_db


def make_sample():
    rent = Entry.objects.create(
        title='Pay rent', note='Landlord: Ümit', summary='Rent', priority='high',
        due_date=date(2026, 12, 8), due_time=time(9, 30), ai_tags=True, repeat='weekly', pinned=True,
    )
    rent.tags.set([Tag.objects.create(name='home'), Tag.objects.create(name='money')])
    rent.add_subtask('Check balance')
    rent.add_subtask('Transfer')
    milk = Entry(title='Buy milk')
    milk.set_done(True)
    milk.save()
    return rent, milk


def download(client):
    response = client.get(reverse('backup_download'))
    return response, json.loads(response.content)


def upload(client, content, name='backup.json'):
    if not isinstance(content, bytes):
        content = json.dumps(content).encode()
    file = SimpleUploadedFile(name, content, content_type='application/json')
    return client.post(reverse('backup_import'), {'file': file}, follow=True)


def messages_after(response):
    return [str(m) for m in response.context['messages']]


def snapshot():
    """Everything a user sees of the data, without ids."""
    return [
        (e.title, e.note, e.summary, e.done, e.done_at, e.due_date, e.due_time, e.priority, e.repeat, e.pinned,
         e.ai_priority, e.ai_tags, e.created_at, [t.name for t in e.tags.all()],
         [(s.title, s.done, s.order) for s in e.subtasks.all()])
        for e in Entry.objects.order_by('created_at', 'id')
    ]


def test_page_links_from_every_page(client):
    html = client.get(reverse('entry_list')).content.decode()
    assert f'href="{reverse("backup")}"' in html

    page = client.get(reverse('backup')).content.decode()
    assert 'Download backup' in page
    assert 'enctype="multipart/form-data"' in page


def test_download_is_a_dated_json_file_with_everything(client, monkeypatch):
    monkeypatch.setattr(timezone, 'localdate', lambda *a: date(2026, 12, 4))
    rent, milk = make_sample()

    response, data = download(client)

    assert response['Content-Type'] == 'application/json'
    assert response['Content-Disposition'] == 'attachment; filename="notes-todos-2026-12-04.json"'
    assert data['app'] == 'notes-todos' and data['version'] == 1
    first, second = data['entries']
    assert first == {
        'title': 'Pay rent', 'note': 'Landlord: Ümit', 'summary': 'Rent', 'done': False,
        'done_at': None, 'due_date': '2026-12-08', 'due_time': '09:30:00', 'priority': 'high', 'repeat': 'weekly', 'pinned': True,
        'tags': ['home', 'money'], 'ai_priority': False, 'ai_tags': True,
        'created_at': rent.created_at.isoformat(),
        'subtasks': [{'title': 'Check balance', 'done': False, 'order': 1},
                     {'title': 'Transfer', 'done': False, 'order': 2}],
    }
    assert second['title'] == 'Buy milk' and second['done'] is True
    assert second['done_at'] == milk.done_at.isoformat()


def test_round_trip_into_an_empty_database_gives_the_same_data(client):
    make_sample()
    before = snapshot()
    _, data = download(client)
    Entry.objects.all().delete()
    Tag.objects.all().delete()

    response = upload(client, data)

    assert messages_after(response) == ['Imported 2 entries.']
    assert response.redirect_chain[-1][0] == reverse('entry_list')
    assert snapshot() == before


def test_import_adds_and_reuses_tags_by_name(client):
    make_sample()
    _, data = download(client)

    upload(client, data)

    assert Entry.objects.count() == 4  # nothing overwritten
    assert Tag.objects.count() == 2
    assert Subtask.objects.count() == 4


def test_minimal_entry_gets_defaults(client):
    response = upload(client, {'app': 'notes-todos', 'version': 1, 'entries': [{'title': ' Call mum '}]})

    assert messages_after(response) == ['Imported 1 entry.']
    entry = Entry.objects.get()
    assert (entry.title, entry.priority, entry.done, entry.due_date) == ('Call mum', 'medium', False, None)


@pytest.mark.parametrize('content, reason', [
    (b'{not json', 'The file is not valid JSON.'),
    (b'\xff\xfe', 'The file is not valid JSON.'),
    (b'[' * 100_000, 'The file is not valid JSON.'),
    ([], 'This is not a Notes & Todos backup.'),
    ({'app': 'other', 'version': 1, 'entries': []}, 'This is not a Notes & Todos backup.'),
    ({'app': 'notes-todos', 'version': 2, 'entries': []}, 'This backup was made by another version of the app.'),
    ({'app': 'notes-todos', 'version': 1}, 'The backup has no list of entries.'),
])
def test_bad_file_saves_nothing(client, content, reason):
    response = upload(client, content)

    assert messages_after(response) == [f'{reason} Nothing was imported.']
    assert response.redirect_chain[-1][0] == reverse('backup')
    assert not Entry.objects.exists()


@pytest.mark.parametrize('bad, message', [
    ('not a dict', 'Entry 2: not an object.'),
    ({'title': ''}, 'Entry 2: the title must be 1-200 characters.'),
    ({'title': 'x' * 201}, 'Entry 2: the title must be 1-200 characters.'),
    ({'title': 'A', 'note': 5}, 'Entry 2: note must be text.'),
    ({'title': 'A', 'done': 'yes'}, 'Entry 2: done must be true or false.'),
    ({'title': 'A', 'priority': 'urgent'}, 'Entry 2: priority must be low, medium or high.'),
    ({'title': 'A', 'repeat': 'yearly'}, 'Entry 2: repeat must be none, daily, weekly or monthly.'),
    ({'title': 'A', 'due_date': '2026-13-01'}, 'Entry 2: due_date is not a valid ISO value.'),
    ({'title': 'A', 'due_time': 930}, 'Entry 2: due_time is not a valid ISO value.'),
    ({'title': 'A', 'done_at': '2026-12-04T10:00:00'}, 'Entry 2: done_at needs a time zone.'),
    ({'title': 'A', 'created_at': 'yesterday'}, 'Entry 2: created_at is not valid.'),
    ({'title': 'A', 'tags': 'home'}, 'Entry 2: tags must be a list of text.'),
    ({'title': 'A', 'tags': ['x' * 31]}, 'Entry 2: a tag is longer than 30 characters.'),
    ({'title': 'A', 'subtasks': [{'title': ''}]}, 'Entry 2: a step title must be 1-200 characters.'),
    ({'title': 'A', 'subtasks': [{'title': 'B', 'order': -1}]}, 'Entry 2: a step has a bad done or order value.'),
])
def test_one_bad_entry_saves_none_of_them(client, bad, message):
    data = {'app': 'notes-todos', 'version': 1, 'entries': [{'title': 'Good'}, bad]}

    response = upload(client, data)

    assert messages_after(response) == [f'{message} Nothing was imported.']
    assert not Entry.objects.exists()


def test_too_large_file_is_refused(client, monkeypatch):
    monkeypatch.setattr(backup, 'MAX_BYTES', 50)
    data = {'app': 'notes-todos', 'version': 1, 'entries': [{'title': 'x' * 100}]}

    response = upload(client, data)

    assert messages_after(response) == ['The file is larger than 1 MB. Nothing was imported.']
    assert not Entry.objects.exists()


def test_no_file_chosen(client):
    response = client.post(reverse('backup_import'), follow=True)

    assert messages_after(response) == ['Please choose a backup file.']


def test_import_is_post_only_and_needs_csrf(client):
    from django.test import Client
    assert client.get(reverse('backup_import')).status_code == 405
    file = SimpleUploadedFile('b.json', b'{}')
    response = Client(enforce_csrf_checks=True).post(reverse('backup_import'), {'file': file})
    assert response.status_code == 403


def test_imported_title_is_escaped_in_the_list(client):
    upload(client, {'app': 'notes-todos', 'version': 1, 'entries': [{'title': '<script>x</script>'}]})

    html = client.get(reverse('entry_list')).content.decode()
    assert '<script>x</script>' not in html
    assert '&lt;script&gt;x&lt;/script&gt;' in html
