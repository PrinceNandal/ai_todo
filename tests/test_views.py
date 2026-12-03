import pytest
from django.urls import reverse

from entries.models import Entry

pytestmark = pytest.mark.django_db


def test_home_page_shows_the_add_form(client):
    response = client.get(reverse('entry_list'))

    assert response.status_code == 200
    assert b'name="title"' in response.content
    assert b'name="note"' in response.content


def test_valid_post_creates_one_entry_and_redirects(client):
    response = client.post(
        reverse('entry_list'), {'title': 'Go shopping', 'note': 'Milk'}
    )

    assert response.status_code == 302
    assert response.url == reverse('entry_list')
    entry = Entry.objects.get()
    assert entry.title == 'Go shopping'
    assert entry.note == 'Milk'


def test_note_is_optional(client):
    client.post(reverse('entry_list'), {'title': 'Call mum'})

    assert Entry.objects.get().note == ''


def test_refresh_after_adding_does_not_add_twice(client):
    response = client.post(reverse('entry_list'), {'title': 'Once'}, follow=True)
    client.get(response.redirect_chain[-1][0])

    assert Entry.objects.count() == 1


@pytest.mark.parametrize('title', ['', '   '])
def test_empty_title_shows_error_and_creates_nothing(client, title):
    response = client.post(reverse('entry_list'), {'title': title, 'note': 'keep me'})

    assert response.status_code == 200
    assert b'Please enter a title.' in response.content
    assert b'keep me' in response.content
    assert Entry.objects.count() == 0


def test_too_long_title_creates_nothing(client):
    response = client.post(reverse('entry_list'), {'title': 'x' * 201})

    assert response.status_code == 200
    assert Entry.objects.count() == 0
