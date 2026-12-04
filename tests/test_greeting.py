"""S47: Today greeting and count."""

import datetime

import pytest
from django.urls import reverse
from django.utils import timezone

from entries.models import Entry

pytestmark = pytest.mark.django_db

FRIDAY = datetime.date(2026, 12, 4)


def at_hour(monkeypatch, hour):
    moment = timezone.make_aware(datetime.datetime(2026, 12, 4, hour, 30))
    monkeypatch.setattr('entries.views.timezone.localdate', lambda *args: FRIDAY)
    monkeypatch.setattr('entries.views.timezone.localtime', lambda *args: moment)


def today_page(client):
    return client.get(reverse('entry_list'), {'when': 'today'}).content.decode()


@pytest.mark.parametrize('hour, word', [(8, 'morning'), (11, 'morning'), (12, 'afternoon'),
                                        (17, 'afternoon'), (18, 'evening'), (23, 'evening')])
def test_greeting_follows_the_local_hour(client, monkeypatch, hour, word):
    at_hour(monkeypatch, hour)
    assert f'Good {word}.' in today_page(client)


def test_label_and_count_in_words(client, monkeypatch):
    at_hour(monkeypatch, 15)
    noon = timezone.make_aware(datetime.datetime(2026, 12, 4, 12))
    for title in ('Overdue', 'Today A', 'Today B'):
        due = FRIDAY - datetime.timedelta(days=1) if title == 'Overdue' else FRIDAY
        Entry.objects.create(title=title, due_date=due)
    Entry.objects.create(title='Done today', due_date=FRIDAY, done=True, done_at=noon)
    Entry.objects.create(title='Done undated', done=True, done_at=noon)
    Entry.objects.create(title='Tomorrow', due_date=FRIDAY + datetime.timedelta(days=1))
    Entry.objects.create(title='No date')

    content = today_page(client)

    assert 'Fri · 4 Dec · 2 of 5 done' in content
    assert 'Good afternoon.<br>Three things left today.' in content


def test_one_thing_is_singular(client, monkeypatch):
    at_hour(monkeypatch, 9)
    Entry.objects.create(title='Pay rent', due_date=FRIDAY)
    assert 'One thing left today.' in today_page(client)


def test_nothing_left_today(client, monkeypatch):
    at_hour(monkeypatch, 9)
    content = today_page(client)
    assert 'Nothing left today.' in content
    assert '0 of 0 done' in content


def test_more_than_ten_uses_digits(client, monkeypatch):
    at_hour(monkeypatch, 9)
    Entry.objects.bulk_create(Entry(title=f'Task {n}', due_date=FRIDAY) for n in range(11))
    assert '11 things left today.' in today_page(client)


def test_greeting_only_on_today_and_progress_not_repeated(client, monkeypatch):
    at_hour(monkeypatch, 9)
    all_page = client.get(reverse('entry_list')).content.decode()
    assert 'Good morning.' not in all_page
    assert 'Done today: 0 · This week: 0' in all_page

    # S55: the dashboard says done today in the label only, as in design B.
    content = today_page(client)
    assert 'Done today:' not in content
    assert 'This week:' not in content
