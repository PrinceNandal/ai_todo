"""S59: Upcoming as a board of the next 7 days, in the Today dashboard style."""

import datetime
import re

import pytest
from django.urls import reverse

from entries.models import Entry

pytestmark = pytest.mark.django_db

FRIDAY = datetime.date(2026, 12, 4)


@pytest.fixture(autouse=True)
def friday(monkeypatch):
    monkeypatch.setattr('entries.views.timezone.localdate', lambda *args: FRIDAY)


def upcoming(client, **query):
    return client.get(reverse('entry_list'), {'when': 'upcoming', **query})


def day(n):
    return FRIDAY + datetime.timedelta(days=n)


def test_upcoming_uses_the_board_and_a_search_shows_the_list(client):
    assert [t.name for t in upcoming(client).templates][0] == 'entries/upcoming.html'
    assert [t.name for t in upcoming(client, q='x').templates][0] == 'entries/list.html'


def test_seven_day_cards_from_tomorrow_with_rows_in_time_order(client):
    Entry.objects.create(title='Gym', due_date=day(1), due_time=datetime.time(18, 0))
    Entry.objects.create(title='Call mum', due_date=day(1), due_time=datetime.time(9, 30))
    Entry.objects.create(title='Any time', due_date=day(1))
    Entry.objects.create(title='Hand in', due_date=day(7))
    Entry.objects.create(title='Today', due_date=FRIDAY)
    Entry.objects.create(title='Too far', due_date=day(8))
    Entry.objects.create(title='Done', due_date=day(2), done=True)

    html = upcoming(client).content.decode()
    labels = re.findall(r'class="dash-label">([^<]+)<span>(\d+)</span>', html)
    rows = re.findall(r'<a class="title"[^>]*>([^<]+)</a>\s*<span class="when">([^<]+)</span>', html)

    assert labels == [
        ('Tomorrow · 5 Dec', '3'), ('Sun · 6 Dec', '0'), ('Mon · 7 Dec', '0'), ('Tue · 8 Dec', '0'),
        ('Wed · 9 Dec', '0'), ('Thu · 10 Dec', '0'), ('Fri · 11 Dec', '1'),
    ]
    assert rows == [('Call mum', '09:30'), ('Gym', '18:00'), ('Any time', '—'), ('Hand in', '—')]
    assert html.count('class="day-card free"') == 5
    assert 'Upcoming.<br>Four things this week.' in html
    assert 'Sat 5 Dec – Fri 11 Dec · 4 open' in html


def test_empty_week(client):
    html = upcoming(client).content.decode()
    assert 'Nothing due in the next 7 days.' in html
    assert 'Nothing planned this week.' in html
    assert html.count('<p class="free-text">Free</p>') == 7


def test_no_list_tools_and_a_new_todo_link_that_focuses_the_title(client):
    html = upcoming(client).content.decode()
    for tool in ('id="quick-add-text"', 'id="bulk-form"', 'Plan my day', 'aria-label="Filter entries"'):
        assert tool not in html
    assert 'href="/?new=todo#add-details"' in html

    page = client.get(reverse('entry_list'), {'new': 'todo'}).content.decode()
    assert '<details class="panel" id="add-details" open>' in page
    assert "document.getElementById('id_title').focus();" in page


def test_check_dot_marks_done_and_returns_to_upcoming(client):
    entry = Entry.objects.create(title='Pay rent', due_date=day(2))
    assert 'Done: Pay rent' in upcoming(client).content.decode()

    response = client.post(reverse('entry_toggle', args=[entry.pk]), {'next': '/?when=upcoming'})

    assert response.url == '/?when=upcoming'
    entry.refresh_from_db()
    assert entry.done
