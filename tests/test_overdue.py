"""S20: open entries past their due date (and time) are marked Overdue."""

import datetime

import pytest
from django.urls import reverse
from django.utils import timezone

from entries.models import Entry

# A fixed "now": Thu 3 Dec 2026, 15:00 in Berlin.
NOW = datetime.datetime(2026, 12, 3, 15, 0, tzinfo=timezone.get_current_timezone())
TODAY = NOW.date()


@pytest.mark.parametrize(
    ('due_date', 'due_time', 'done', 'overdue'),
    [
        (TODAY - datetime.timedelta(days=1), None, False, True),
        (TODAY, datetime.time(14, 0), False, True),
        (TODAY, datetime.time(16, 0), False, False),
        (TODAY, None, False, False),
        (TODAY + datetime.timedelta(days=1), datetime.time(9, 0), False, False),
        (TODAY - datetime.timedelta(days=1), None, True, False),
        (None, datetime.time(9, 0), False, False),
    ],
    ids=[
        'past date', 'today past time', 'today future time', 'today no time',
        'tomorrow', 'done', 'no date',
    ],
)
def test_overdue_rules(due_date, due_time, done, overdue):
    entry = Entry(title='x', due_date=due_date, due_time=due_time, done=done)

    assert entry.overdue_at(NOW) is overdue


@pytest.mark.django_db
def test_list_marks_only_overdue_entries(client):
    Entry.objects.create(title='Late', due_date=datetime.date(2000, 1, 1))
    Entry.objects.create(title='Late but done', due_date=datetime.date(2000, 1, 1), done=True)
    Entry.objects.create(title='Future', due_date=datetime.date(2999, 1, 1))

    content = client.get(reverse('entry_list')).content.decode()

    items = {
        item.split('</strong>')[0].split('>')[-1]: item
        for item in content.split('<li class="entry')[1:]
    }
    assert 'Overdue' in items['Late']
    assert 'Overdue' not in items['Late but done']
    assert 'Overdue' not in items['Future']
