"""S62: the calendar month grid (docs/epics.md, E05)."""

import datetime
import re

import pytest
from django.urls import reverse
from django.utils import timezone

from entries.models import Entry

pytestmark = pytest.mark.django_db

FRIDAY = datetime.date(2026, 12, 4)


@pytest.fixture(autouse=True)
def friday(monkeypatch):
    monkeypatch.setattr('entries.views.timezone.localdate', lambda *args: FRIDAY)
    # Freeze the clock too (#181): set_done and the overdue check read now(), not localdate().
    monkeypatch.setattr('django.utils.timezone.now', lambda: timezone.make_aware(datetime.datetime(2026, 12, 4, 12, 0)))


def page(client, month=None):
    query = {'month': month} if month is not None else {}
    return client.get(reverse('calendar'), query)


def html(client, month=None):
    return page(client, month).content.decode()


def cells(content):
    """Each in-month cell as (day number, [titles])."""
    found = []
    for cell in re.findall(r'<td class="(?:today)?"[^>]*>(.*?)</td>', content, re.DOTALL):
        day = int(re.search(r'<span aria-hidden="true">(\d+)</span>', cell).group(1))
        found.append((day, re.findall(r'title="[^"]*">([^<]+)</a>', cell)))
    return found


def day_cell(content, day):
    return dict(cells(content))[day]


def test_grid_shows_the_month_monday_first_with_todos_in_time_order(client):
    Entry.objects.create(title='Any time', due_date=FRIDAY)
    Entry.objects.create(title='Late', due_date=FRIDAY, due_time=datetime.time(17, 0))
    Entry.objects.create(title='Early', due_date=FRIDAY, due_time=datetime.time(9, 0))
    Entry.objects.create(title='Twentieth', due_date=datetime.date(2026, 12, 20))
    Entry.objects.create(title='January', due_date=datetime.date(2027, 1, 2))
    Entry.objects.create(title='No date')

    content = html(client)

    assert '<h1>December.</h1>' in content
    assert 'December 2026 · 5 open' not in content  # only this month's entries count
    assert 'December 2026 · 4 open' in content
    assert re.findall(r'<th scope="col">(\w+)</th>', content) == ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    assert [day for day, _ in cells(content)] == list(range(1, 32))
    assert day_cell(content, 4) == ['Early', 'Late', 'Any time']
    assert day_cell(content, 20) == ['Twentieth']
    # 1 Dec 2026 is a Tuesday: one dimmed November day before it, and 3 January days after the 31st.
    assert content.count('<td class="other" aria-hidden="true">') == 1 + 3
    assert 'January' not in re.sub(r'<td class="other".*?</td>', '', content.split('<tbody>')[1], flags=re.DOTALL)


def test_today_is_marked(client):
    content = html(client)
    assert '<td class="today" aria-current="date">' in content
    assert 'Friday 4 December' in content
    assert html(client, '2027-01').count('aria-current="date"') == 0


@pytest.mark.parametrize(('month', 'weeks', 'days'), [
    ('2026-11', 6, 30),   # starts on a Sunday: six rows
    ('2024-02', 5, 29),   # leap February
    ('2027-02', 4, 28),   # starts on a Monday, ends on a Sunday: four rows
])
def test_grid_shape(client, month, weeks, days):
    content = html(client, month)
    assert content.split('<tbody>')[1].count('<tr>') == weeks
    assert len(cells(content)) == days


def test_three_per_day_then_more(client):
    for hour in range(8, 13):
        Entry.objects.create(title=f'Task {hour}', due_date=FRIDAY, due_time=datetime.time(hour, 0))

    content = html(client)
    cell = content.split('aria-current="date">')[1].split('</td>')[0]
    shown, hidden = cell.split('<details>')

    assert re.findall(r'>(Task \d+)</a>', shown) == ['Task 8', 'Task 9', 'Task 10']
    assert '<summary>+2 more</summary>' in hidden
    assert re.findall(r'>(Task \d+)</a>', hidden) == ['Task 11', 'Task 12']


def test_done_and_overdue_are_marked(client):
    Entry.objects.create(title='Finished', due_date=datetime.date(2026, 12, 2), done=True)
    Entry.objects.create(title='Missed', due_date=datetime.date(2026, 12, 2))

    cell = html(client).split('>2</span></a>')[1].split('</td>')[0]

    assert re.search(r'<li class="done">.*Finished</a><span class="visually-hidden">, done</span>', cell)
    assert re.search(r'<li class="late">.*Missed</a><span class="visually-hidden">, overdue</span>', cell)


def test_month_pills_move_between_months(client):
    content = html(client)
    assert '<a href="?month=2026-11">‹ Nov</a>' in content
    assert '<a href="?month=2026-12" aria-current="true">Today</a>' in content
    assert '<a href="?month=2027-01">Jan ›</a>' in content

    january = html(client, '2027-01')
    assert '<h1>January.</h1>' in january
    assert '<a href="?month=2026-12">‹ Dec</a>' in january
    assert '<a href="?month=2027-02">Feb ›</a>' in january
    assert '<a href="?month=2026-12">Today</a>' in january


@pytest.mark.parametrize('bad', ['', 'abc', '2026-13', '2026-1', '2026-00', '0001-01', '9999-12', '2026-12-01', '-1-12'])
def test_invalid_month_shows_the_current_month(client, bad):
    response = page(client, bad)
    assert response.status_code == 200
    assert '<h1>December.</h1>' in response.content.decode()


def test_title_opens_edit_and_comes_back_to_the_month(client):
    entry = Entry.objects.create(title='Dentist', due_date=datetime.date(2027, 1, 12))

    content = html(client, '2027-01')
    assert f'href="{reverse("entry_edit", args=[entry.pk])}?next=/calendar/%3Fmonth%3D2027-01"' in content

    response = client.post(
        reverse('entry_edit', args=[entry.pk]),
        {'title': 'Dentist', 'priority': 'medium', 'repeat': '', 'due_date': '2027-01-12',
         'next': '/calendar/?month=2027-01'},
    )
    assert response.url == '/calendar/?month=2027-01'


def test_empty_month_message(client):
    assert 'Nothing due in December.' in html(client)
    Entry.objects.create(title='Something', due_date=FRIDAY)
    assert 'Nothing due in December.' not in html(client)


def test_header_nav_has_calendar_after_upcoming(client):
    nav = html(client).split('class="main-nav"')[1].split('</nav>')[0]
    assert nav.index('Upcoming') < nav.index('Calendar') < nav.index('Review')
    assert f'href="{reverse("calendar")}" aria-current="page">[ Calendar ]</a>' in nav

    other = client.get(reverse('entry_list')).content.decode().split('class="main-nav"')[1].split('</nav>')[0]
    assert f'href="{reverse("calendar")}">Calendar</a>' in other


def test_calendar_only_reads(client):
    assert client.post(reverse('calendar')).status_code == 405


# S63: phones and add for a day

def agenda(content):
    return content.split('<div class="agenda week">')[1]


def test_phone_agenda_lists_days_with_todos_and_today(client):
    Entry.objects.create(title='Pay rent', due_date=datetime.date(2026, 12, 2))
    Entry.objects.create(title='Dentist', due_date=datetime.date(2026, 12, 9), due_time=datetime.time(16, 0))
    Entry.objects.create(title='Sprint review', due_date=datetime.date(2026, 12, 1), done=True)

    part = agenda(html(client))
    labels = re.findall(r'class="dash-label">([^<]+)<span>(\d+)</span>', part)

    assert labels == [('Tue · 1 Dec', '1'), ('Wed · 2 Dec', '1'), ('Fri · 4 Dec', '0'), ('Wed · 9 Dec', '1')]
    assert 'Undo: Sprint review' in part
    assert re.search(r'Pay rent</a>\s*<span class="when late">Overdue</span>', part)
    assert re.search(r'Dentist</a>\s*<span class="when">16:00</span>', part)
    assert '<p class="free-text">Free</p>' in part  # today, nothing due
    assert part.index('Wed · 9 Dec') < part.index('No other todos this month.')


def test_phone_agenda_swaps_with_the_grid_below_36rem(client):
    content = html(client)
    assert '.agenda { display: none; }' in content
    assert '.month-wrap { display: none; }' in content


def test_agenda_toggle_returns_to_the_month(client):
    entry = Entry.objects.create(title='Dentist', due_date=datetime.date(2027, 1, 12))
    part = agenda(html(client, '2027-01'))
    assert f'action="{reverse("entry_toggle", args=[entry.pk])}"' in part
    assert 'name="next" value="/calendar/?month=2027-01"' in part


def test_day_links_open_the_add_form_with_that_date(client):
    content = html(client, '2027-01')
    link = '/?new=todo&amp;due=2027-01-12&amp;next=/calendar/%3Fmonth%3D2027-01#add-details'
    assert f'<a class="day-num" href="{link}" title="Add for 12 Jan">' in content
    assert f'<a class="add-day" href="{link}">+ Add for 12 Jan</a>' not in content  # no agenda card without todos
    assert 'Tuesday 12 January: add a todo' in content

    page = client.get('/', {'new': 'todo', 'due': '2027-01-12', 'next': '/calendar/?month=2027-01'}).content.decode()
    assert '<details class="panel" id="add-details" open>' in page
    assert 'name="due_date" value="2027-01-12"' in page
    # Focus waits for load: the jump to #add-details would otherwise take it back (found in S63).
    assert "window.addEventListener('load', function () { document.getElementById('id_title').focus(); });" in page
    assert 'name="next" value="/calendar/?month=2027-01"' in page


@pytest.mark.parametrize('bad', ['', 'tomorrow', '2027-13-01', '2027-02-30', '20270112', '2027-1-12'])
def test_invalid_due_opens_the_form_without_a_date(client, bad):
    page = client.get('/', {'new': 'todo', 'due': bad}).content.decode()
    assert '<details class="panel" id="add-details" open>' in page
    assert re.search(r'name="due_date"(?![^>]*value=)[^>]*>', page)


def test_adding_from_a_day_returns_to_the_calendar(client):
    response = client.post('/', {
        'title': 'Exam', 'due_date': '2027-01-12', 'priority': 'medium', 'repeat': '',
        'next': '/calendar/?month=2027-01',
    })
    assert response.url == '/calendar/?month=2027-01'
    assert 'Exam' in day_cell(html(client, '2027-01'), 12)
