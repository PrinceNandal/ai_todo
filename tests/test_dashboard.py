"""S55-S57: the Today dashboard (design B): todos, voice panel, recent notes."""

import datetime
import re

import pytest
from django.urls import reverse
from django.utils import timezone

from entries.models import Entry, Tag

pytestmark = pytest.mark.django_db

FRIDAY = datetime.date(2026, 12, 4)


@pytest.fixture(autouse=True)
def friday(monkeypatch):
    monkeypatch.setattr('entries.views.timezone.localdate', lambda *args: FRIDAY)
    # Freeze the clock too (#181): set_done and the overdue check read now(), not localdate().
    monkeypatch.setattr('django.utils.timezone.now', lambda: timezone.make_aware(datetime.datetime(2026, 12, 4, 12, 0)))


def at(day, hour=12, minute=0):
    return timezone.make_aware(datetime.datetime(2026, 12, day, hour, minute))


def made(entry, moment):
    Entry.objects.filter(pk=entry.pk).update(created_at=moment)
    return entry


def today(client, **query):
    return client.get(reverse('entry_list'), {'when': 'today', **query})


def section(html, start, end):
    return html[html.index(start):html.index(end, html.index(start))]


# S55: layout and todo rows

def test_today_uses_the_dashboard_and_other_views_do_not(client):
    assert [t.name for t in today(client).templates][0] == 'entries/today.html'
    assert [t.name for t in client.get(reverse('entry_list')).templates][0] == 'entries/list.html'
    # A search on Today shows the normal list with results.
    assert [t.name for t in today(client, q='x').templates][0] == 'entries/list.html'


def test_dashboard_has_the_three_columns_and_no_list_tools(client):
    html = today(client).content.decode()

    assert html.index('id="todos-heading"') < html.index('id="voice"') < html.index('id="notes-heading"')
    assert '+ New note' in html
    for tool in ('id="quick-add-text"', 'id="bulk-form"', 'Plan my day', 'aria-label="Filter entries"'):
        assert tool not in html
    # The band lives in the voice panel on Today, not under the header.
    assert 'class="band"' not in html
    assert html.count('<span style="--i: ') == 36


def test_rows_list_today_overdue_and_done_today_in_time_order(client):
    Entry.objects.create(title='Demo prep', due_date=FRIDAY, due_time=datetime.time(17, 30))
    Entry.objects.create(title='Review PR', due_date=FRIDAY, due_time=datetime.time(11, 0))
    Entry.objects.create(title='Stories', due_date=FRIDAY, due_time=datetime.time(9, 0), done=True, done_at=at(4, 9))
    Entry.objects.create(title='Empty states', done=True, done_at=at(4, 10))
    Entry.objects.create(title='Late', due_date=FRIDAY - datetime.timedelta(days=2))
    Entry.objects.create(title='Any time today', due_date=FRIDAY)
    Entry.objects.create(title='Tomorrow', due_date=FRIDAY + datetime.timedelta(days=1))
    Entry.objects.create(title='Done yesterday', done=True, done_at=at(3))
    Entry.objects.create(title='No date')

    rows = section(today(client).content.decode(), 'class="today-rows"', '</ul>')
    found = re.findall(r'<a class="title"[^>]*>([^<]+)</a>\s*<span class="when">([^<]+)</span>', rows)

    assert found == [
        ('Stories', '09:00'), ('Review PR', '11:00'), ('Demo prep', '17:30'),
        ('Empty states', 'Done'), ('Late', 'Overdue'), ('Any time today', '—'),
    ]
    assert rows.count('<li class="done">') == 2


def test_check_dot_toggles_and_returns_to_today(client):
    entry = Entry.objects.create(title='Pay rent', due_date=FRIDAY)
    html = today(client).content.decode()
    assert 'Done: Pay rent' in html
    assert f'action="{reverse("entry_toggle", args=[entry.pk])}"' in html

    response = client.post(reverse('entry_toggle', args=[entry.pk]), {'next': '/?when=today'})

    assert response.url == '/?when=today'
    entry.refresh_from_db()
    assert entry.done
    assert 'Undo: Pay rent' in today(client).content.decode()


def test_nothing_due_today_message(client):
    assert 'Nothing due today.' in today(client).content.decode()


def test_header_nav_starts_with_today(client):
    html = client.get(reverse('entry_list')).content.decode()
    nav = section(html, 'class="main-nav"', '</nav>')
    assert nav.index('Today') < nav.index('All todos')


def test_new_note_opens_details_with_the_note_field_focused(client):
    html = today(client).content.decode()
    assert 'href="/?new=note#add-details"' in html

    page = client.get(reverse('entry_list'), {'new': 'note'}).content.decode()
    assert '<details class="panel" id="add-details" open>' in page
    assert "document.getElementById('id_note').focus();" in page
    assert '<details class="panel" id="add-details">' in client.get(reverse('entry_list')).content.decode()


# S56: recent notes

def test_two_newest_open_notes_with_label_and_a_pinned_card(client):
    old = made(Entry.objects.create(title='Old idea', note='old'), at(1, 8))
    meeting = made(Entry.objects.create(title='Sprint planning', note='Split the voice feature.'), at(4, 10, 30))
    meeting.tags.add(Tag.objects.create(name='meeting'))
    made(Entry.objects.create(title='Shortcut idea', note='Add milk to shopping.'), at(3, 18))
    made(Entry.objects.create(title='No note'), at(4, 11))
    made(Entry.objects.create(title='Done note', note='x', done=True), at(4, 12))
    made(Entry.objects.create(title='Demo day checklist', note='pinned note', pinned=True), at(2))

    notes = section(today(client).content.decode(), 'id="notes-heading"', '</section>')

    cards = re.findall(r'<small>([^<]+)</small>\s*<strong>([^<]+)</strong>', notes)
    assert cards == [
        ('meeting · 10:30', 'Sprint planning'),
        ('Note · Yesterday', 'Shortcut idea'),
        ('Pinned', 'Demo day checklist'),
    ]
    assert 'Split the voice feature.' in notes
    assert 'class="note-card pinned"' in notes
    assert old.title not in notes
    assert f'href="{reverse("entry_edit", args=[meeting.pk])}?next=' in notes


def test_older_note_shows_its_date(client):
    made(Entry.objects.create(title='Trip', note='Book the train.'), at(1, 9))
    assert 'Note · 1 Dec' in today(client).content.decode()


def test_no_notes_message(client):
    notes = section(today(client).content.decode(), 'id="notes-heading"', '</section>')
    assert 'No notes yet.' in notes
    assert 'note-card' not in notes


# S57: voice panel

def test_voice_panel_posts_to_quick_add_with_csrf_and_next(client):
    html = today(client).content.decode()
    form = section(html, 'id="voice-form"', '</form>')

    assert f'action="{reverse("entry_quick_add")}"' in section(html, '<form method="post" action="/quick-add/"', '>')
    assert 'name="csrfmiddlewaretoken"' in form
    assert 'name="text" id="voice-text"' in form
    assert 'name="next" value="/?when=today"' in form
    assert 'Tap to talk' in form
    assert 'aria-pressed="false"' in form


def test_voice_panel_has_fallback_status_and_still_wave(client):
    html = today(client).content.decode()

    assert 'Voice needs Chrome, Edge or Safari. Type in All todos instead.' in html
    assert 'id="voice-status" role="status">Ready<' in html
    assert 'window.SpeechRecognition || window.webkitSpeechRecognition' in html
    assert 'Microphone blocked' in html
    assert '.voice.listening .voice-wave span { animation-duration: 1.5s;' in html
    assert '@media (prefers-reduced-motion: reduce) { .voice-wave span { animation: none; } }' in html


def test_voice_text_goes_through_quick_add(client):
    response = client.post(reverse('entry_quick_add'), {'text': 'Send the CV', 'next': '/?when=today'})

    assert response.url == '/?when=today'
    assert Entry.objects.filter(title__icontains='Send the CV').exists()


def test_backup_is_gone(client):
    # Prince, 2026-12-04: the app has no backup page, link or URL.
    assert 'Backup' not in client.get(reverse('entry_list')).content.decode()
    assert client.get('/backup/').status_code == 404


@pytest.mark.parametrize('start', ['?when=today', '?when=upcoming', '?show=all', '?q=x&tag=work&when=today'])
def test_nav_links_are_clean_from_any_page(client, start):
    # Clicking All todos on Today used to keep when=today and reload Today.
    nav = section(client.get('/' + start).content.decode(), 'class="main-nav"', '</nav>')
    assert 'href="/?when=today"' in nav
    assert 'href="/?show=all"' in nav
    assert 'href="/?when=upcoming"' in nav


def test_voice_button_is_tap_to_start_and_stop_not_hold(client):
    """S68: no pointerdown / pointerleave: moving off the button must not stop the recording."""
    html = today(client).content.decode()

    assert 'Hold to talk' not in html
    assert 'pointerdown' not in html and 'pointerleave' not in html
    assert "button.addEventListener('click'" in html
    assert 'Tap to stop' in html


def test_voice_errors_say_what_went_wrong(client):
    """S69: no bare "did not work": each error code gets its own message."""
    html = today(client).content.decode()

    assert "recognition.lang = 'en-US'" in html
    for text in ['Microphone blocked', 'Did not hear anything', 'No microphone found',
                 'Speech service not reachable in this browser', "'Voice did not work (' + event.error + ')"]:
        assert text in html
    assert "console.warn('Speech recognition error:', event.error)" in html
