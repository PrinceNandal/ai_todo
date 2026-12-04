import datetime

import pytest
from django.urls import reverse

from entries.models import Entry, Tag

pytestmark = pytest.mark.django_db

TODAY = datetime.date(2026, 12, 4)


@pytest.fixture(autouse=True)
def local_today(monkeypatch):
    monkeypatch.setattr('entries.views.timezone.localdate', lambda: TODAY)


def titles(response):
    return list(response.context['entries'].values_list('title', flat=True))


def test_today_includes_overdue_and_today_but_not_done_or_future(client):
    Entry.objects.create(title='Overdue', due_date=TODAY - datetime.timedelta(days=1))
    Entry.objects.create(title='Today', due_date=TODAY)
    Entry.objects.create(title='Tomorrow', due_date=TODAY + datetime.timedelta(days=1))
    Entry.objects.create(title='Done today', due_date=TODAY, done=True)
    Entry.objects.create(title='No date')

    response = client.get(reverse('entry_list'), {'when': 'today'})

    assert titles(response) == ['Today', 'Overdue']


def test_upcoming_covers_the_next_seven_days_exclusively(client):
    Entry.objects.create(title='Today', due_date=TODAY)
    Entry.objects.create(title='Tomorrow', due_date=TODAY + datetime.timedelta(days=1))
    Entry.objects.create(title='Last day', due_date=TODAY + datetime.timedelta(days=7))
    Entry.objects.create(title='Outside', due_date=TODAY + datetime.timedelta(days=8))
    Entry.objects.create(
        title='Done', due_date=TODAY + datetime.timedelta(days=2), done=True
    )

    response = client.get(reverse('entry_list'), {'when': 'upcoming'})

    assert set(titles(response)) == {'Tomorrow', 'Last day'}


def test_unknown_when_shows_all_entries(client):
    Entry.objects.create(title='Open without date')
    Entry.objects.create(title='Done', done=True)

    response = client.get(reverse('entry_list'), {'when': 'someday'})

    assert set(titles(response)) == {'Open without date', 'Done'}
    assert response.context['when'] == ''


def test_due_date_view_combines_with_search_tag_status_and_sort(client):
    work = Tag.objects.create(name='work')
    match = Entry.objects.create(
        title='Project report',
        due_date=TODAY + datetime.timedelta(days=2),
    )
    match.tags.add(work)
    Entry.objects.create(
        title='Project groceries',
        due_date=TODAY + datetime.timedelta(days=2),
    )
    Entry.objects.create(
        title='Project done',
        due_date=TODAY + datetime.timedelta(days=2),
        done=True,
    )

    response = client.get(
        reverse('entry_list'),
        {'when': 'upcoming', 'q': 'Project', 'tag': 'work', 'show': 'open', 'sort': 'due'},
    )

    assert titles(response) == ['Project report']
    content = response.content.decode()
    assert 'when=upcoming' in content
    assert 'q=Project' in content
    assert 'tag=work' in content
    assert 'show=open' in content
    assert 'sort=due' in content
    assert 'aria-label="Filter entries"' in content
    assert 'class="active" aria-current="true">Upcoming</a>' in content


@pytest.mark.parametrize(
    ('when', 'expected'),
    [('today', 'Nothing due today.'), ('upcoming', 'Nothing due in the next 7 days.')],
)
def test_empty_due_date_view_has_a_specific_message(client, when, expected):
    response = client.get(reverse('entry_list'), {'when': when})

    assert expected in response.content.decode()
