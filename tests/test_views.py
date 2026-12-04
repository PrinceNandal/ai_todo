import datetime

import pytest
from django.urls import reverse
from django.utils import timezone

from entries.models import Entry, Tag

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


def test_list_has_a_quick_add_form(client):
    response = client.get(reverse('entry_list'))

    assert response.status_code == 200
    assert reverse('entry_quick_add') in response.content.decode()
    assert b'name="text"' in response.content


def test_quick_add_saves_parsed_title_date_and_time(client, monkeypatch):
    parsed = {
        'title': 'Go shopping',
        'due_date': '2026-12-04',
        'due_time': '16:00',
    }
    calls = []

    def parse(text, today):
        calls.append((text, today))
        return parsed

    monkeypatch.setattr('entries.views.parse_quick_add', parse)
    monkeypatch.setattr(
        'entries.views.timezone.localdate', lambda: datetime.date(2026, 12, 3)
    )

    response = client.post(
        reverse('entry_quick_add'), {'text': 'I have to go shopping tomorrow at 4 p.m.'}
    )

    assert response.status_code == 302
    assert response.url == reverse('entry_list')
    assert calls == [('I have to go shopping tomorrow at 4 p.m.', datetime.date(2026, 12, 3))]
    entry = Entry.objects.get()
    assert entry.title == 'Go shopping'
    assert entry.due_date == datetime.date(2026, 12, 4)
    assert entry.due_time == datetime.time(16, 0)


def test_quick_add_falls_back_to_raw_text_with_notice(client, monkeypatch):
    text = 'I have to go shopping tomorrow at 4 p.m.'
    monkeypatch.setattr('entries.views.parse_quick_add', lambda text, today: None)

    response = client.post(reverse('entry_quick_add'), {'text': text}, follow=True)

    assert response.status_code == 200
    assert 'AI was not used; the text was saved as-is.' in response.content.decode()
    entry = Entry.objects.get()
    assert entry.title == text
    assert entry.due_date is None
    assert entry.due_time is None


@pytest.mark.parametrize('text', ['', ' ' * 201, 'x' * 201])
def test_quick_add_rejects_empty_or_overlong_text(client, monkeypatch, text):
    parse = lambda value, today: pytest.fail('AI should not be called for invalid text')
    monkeypatch.setattr('entries.views.parse_quick_add', parse)

    response = client.post(reverse('entry_quick_add'), {'text': text}, follow=True)

    assert response.status_code == 200
    assert Entry.objects.count() == 0


def test_get_on_quick_add_url_creates_nothing(client):
    response = client.get(reverse('entry_quick_add'))

    assert response.status_code == 405
    assert Entry.objects.count() == 0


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


def test_list_shows_saved_entries_with_details(client):
    Entry.objects.create(
        title='Go shopping',
        note='Milk and bread',
        due_date=datetime.date(2026, 12, 4),
        due_time=datetime.time(16, 0),
        priority=Entry.Priority.HIGH,
    )
    Entry.objects.create(title='Call mum')

    content = client.get(reverse('entry_list')).content.decode()

    assert 'Go shopping' in content
    assert 'Milk and bread' in content
    assert 'Fri 4 Dec 2026' in content
    assert '16:00' in content
    assert '>! High</span>' in content
    assert 'Call mum' in content
    assert 'Nothing here yet' not in content


def test_list_shows_open_entries_first_then_newest(client):
    Entry.objects.create(title='Old open')
    Entry.objects.create(title='Finished', done=True)
    Entry.objects.create(title='New open')

    content = client.get(reverse('entry_list')).content.decode()

    assert content.index('New open') < content.index('Old open') < content.index('Finished')


def test_list_has_done_and_undo_buttons(client):
    open_entry = Entry.objects.create(title='Open entry')
    done_entry = Entry.objects.create(title='Done entry', done=True)

    content = client.get(reverse('entry_list')).content.decode()

    assert reverse('entry_toggle', args=[open_entry.pk]) in content
    assert reverse('entry_toggle', args=[done_entry.pk]) in content
    assert '<span class="visually-hidden">Done: Open entry</span></button>' in content
    assert '<span class="visually-hidden">Undo: Done entry</span></button>' in content
    assert 'class="entry done"' in content


def test_toggle_flips_done_state_both_ways_and_redirects(client):
    entry = Entry.objects.create(title='Toggle me')

    response = client.post(reverse('entry_toggle', args=[entry.pk]))

    assert response.status_code == 302
    assert response.url == reverse('entry_list')
    entry.refresh_from_db()
    assert entry.done is True

    response = client.post(reverse('entry_toggle', args=[entry.pk]))

    assert response.status_code == 302
    assert response.url == reverse('entry_list')
    entry.refresh_from_db()
    assert entry.done is False


def test_toggle_unknown_entry_gives_404(client):
    response = client.post(reverse('entry_toggle', args=[999]))

    assert response.status_code == 404


def test_get_on_toggle_url_changes_nothing(client):
    entry = Entry.objects.create(title='Still open')

    response = client.get(reverse('entry_toggle', args=[entry.pk]))

    assert response.status_code == 405
    entry.refresh_from_db()
    assert entry.done is False


def test_long_note_is_shortened_in_the_list(client):
    Entry.objects.create(title='Long', note='word ' * 100)

    content = client.get(reverse('entry_list')).content.decode()

    assert 'word ' * 100 not in content
    assert '…' in content


def test_empty_list_shows_friendly_message(client):
    response = client.get(reverse('entry_list'))

    assert b'Nothing here yet' in response.content
    assert response.content.count(b'class="quick-add-example"') == 3


@pytest.mark.parametrize(
    'query',
    ['', '?q=missing', '?tag=missing', '?show=open', '?show=done'],
    ids=['unfiltered', 'search', 'tag', 'open filter', 'done filter'],
)
def test_first_run_examples_only_show_on_an_unfiltered_empty_list(client, query):
    content = client.get(reverse('entry_list') + query).content.decode()

    if query:
        assert 'class="quick-add-example"' not in content
    else:
        assert 'data-quick-add-example="Dentist tomorrow 4pm"' in content
        assert 'data-quick-add-example="Pay rent on Friday, urgent"' in content
        assert 'data-quick-add-example="Buy books for uni"' in content
        assert 'type="button" class="quick-add-example"' in content


def test_first_run_examples_stay_hidden_when_entries_exist_even_if_filter_is_empty(client):
    Entry.objects.create(title='Existing entry')

    content = client.get(reverse('entry_list') + '?q=missing').content.decode()

    assert 'No entries match "missing".' in content
    assert 'class="quick-add-example"' not in content


def test_delete_removes_only_that_entry(client):
    keep = Entry.objects.create(title='Keep')
    remove = Entry.objects.create(title='Remove')

    response = client.post(reverse('entry_delete', args=[remove.pk]))

    assert response.status_code == 302
    assert response.url == reverse('entry_list')
    assert list(Entry.objects.all()) == [keep]


def test_delete_unknown_entry_gives_404(client):
    response = client.post(reverse('entry_delete', args=[999]))

    assert response.status_code == 404


def test_get_on_delete_url_deletes_nothing(client):
    entry = Entry.objects.create(title='Still here')

    response = client.get(reverse('entry_delete', args=[entry.pk]))

    assert response.status_code == 405
    assert Entry.objects.filter(pk=entry.pk).exists()


def test_list_has_a_delete_button_with_confirm(client):
    entry = Entry.objects.create(title='Pay rent')

    content = client.get(reverse('entry_list')).content.decode()

    assert reverse('entry_delete', args=[entry.pk]) in content
    assert """data-confirm-message='Delete "Pay rent"?'""" in content
    assert 'confirm(this.dataset.confirmMessage)' in content


def test_quick_add_placeholder_and_form_labels_have_no_colon(client):
    add_content = client.get(reverse('entry_list')).content.decode()
    edit_entry = Entry.objects.create(title='Edit me')
    edit_content = client.get(reverse('entry_edit', args=[edit_entry.pk])).content.decode()

    assert 'placeholder="Add a todo… e.g. Dentist tomorrow 4pm"' in add_content
    assert '<label for="id_title">Title</label>' in add_content
    assert '<label for="id_due_date">Due date</label>' in add_content
    assert '<label for="id_title">Title</label>' in edit_content


def test_add_form_has_optional_date_and_time_pickers(client):
    form = client.get(reverse('entry_list')).context['form']

    for name, input_type in [('due_date', 'date'), ('due_time', 'time')]:
        assert f'type="{input_type}"' in str(form[name])
        assert not form.fields[name].required


def test_date_and_time_are_saved_and_shown(client):
    response = client.post(
        reverse('entry_list'),
        {'title': 'Go shopping', 'due_date': '2026-12-04', 'due_time': '16:00'},
        follow=True,
    )

    entry = Entry.objects.get()
    assert entry.due_date == datetime.date(2026, 12, 4)
    assert entry.due_time == datetime.time(16, 0)
    content = response.content.decode()
    assert 'Due Fri 4 Dec 2026' in content
    assert 'at 16:00' in content


@pytest.mark.parametrize(
    ('data', 'due_date', 'due_time'),
    [
        ({'due_date': '', 'due_time': ''}, None, None),
        ({'due_date': '2026-12-04', 'due_time': ''}, datetime.date(2026, 12, 4), None),
        ({'due_date': '', 'due_time': '16:00'}, timezone.localdate(), datetime.time(16, 0)),
    ],
    ids=['neither', 'date only', 'time only'],
)
def test_date_and_time_can_be_left_empty(client, data, due_date, due_time):
    client.post(reverse('entry_list'), {'title': 'Call mum', **data})

    entry = Entry.objects.get()
    assert entry.due_date == due_date
    assert entry.due_time == due_time


@pytest.mark.parametrize(
    ('field', 'value'),
    [('due_date', '2026-02-30'), ('due_date', 'tomorrow'), ('due_time', '25:00')],
)
def test_invalid_date_or_time_shows_error_and_saves_nothing(client, field, value):
    response = client.post(reverse('entry_list'), {'title': 'Bad', field: value})

    assert response.status_code == 200
    assert response.context['form'].errors[field][0] in response.content.decode()
    assert Entry.objects.count() == 0


def test_date_and_time_are_kept_when_the_title_is_missing(client):
    response = client.post(
        reverse('entry_list'),
        {'title': '', 'due_date': '2026-12-04', 'due_time': '16:00'},
    )

    assert b'value="2026-12-04"' in response.content
    assert b'value="16:00"' in response.content


def test_list_has_an_edit_link(client):
    entry = Entry.objects.create(title='Edit me')

    content = client.get(reverse('entry_list')).content.decode()

    assert f'href="{reverse("entry_edit", args=[entry.pk])}"' in content


def test_edit_page_shows_the_current_values_and_cancel(client):
    entry = Entry.objects.create(
        title='Go shopping', note='milk', due_date=datetime.date(2026, 12, 4),
        due_time=datetime.time(16, 0),
    )

    response = client.get(reverse('entry_edit', args=[entry.pk]))

    assert response.status_code == 200
    content = response.content.decode()
    assert 'value="Go shopping"' in content
    assert 'milk</textarea>' in content
    assert 'value="2026-12-04"' in content
    assert 'value="16:00"' in content
    assert f'href="{reverse("entry_list")}">Cancel' in content


def test_edit_saves_the_changes_and_redirects(client):
    entry = Entry.objects.create(title='Old title', note='old note', done=True)

    response = client.post(
        reverse('entry_edit', args=[entry.pk]),
        {'title': 'New title', 'note': 'new note', 'due_date': '2026-12-05', 'due_time': ''},
    )

    assert response.status_code == 302
    assert response.url == reverse('entry_list')
    entry.refresh_from_db()
    assert entry.title == 'New title'
    assert entry.note == 'new note'
    assert entry.due_date == datetime.date(2026, 12, 5)
    assert entry.done is True  # editing does not touch the done state
    assert Entry.objects.count() == 1


def test_edit_with_empty_title_shows_error_and_changes_nothing(client):
    entry = Entry.objects.create(title='Keep me', note='keep note')

    response = client.post(
        reverse('entry_edit', args=[entry.pk]), {'title': '  ', 'note': 'changed'}
    )

    assert response.status_code == 200
    assert b'Please enter a title.' in response.content
    entry.refresh_from_db()
    assert entry.title == 'Keep me'
    assert entry.note == 'keep note'


def test_edit_unknown_entry_gives_404(client):
    assert client.get(reverse('entry_edit', args=[999])).status_code == 404
    assert client.post(reverse('entry_edit', args=[999]), {'title': 'x'}).status_code == 404


def test_add_form_has_priority_select_with_let_ai_choose_preselected(client):
    form = client.get(reverse('entry_list')).context['form']

    html = str(form['priority'])
    assert html.startswith('<select')
    assert [value for value, _ in form.fields['priority'].choices] == ['', 'low', 'medium', 'high']
    assert '<option value="" selected>Let AI choose</option>' in html


def test_edit_form_has_no_let_ai_choose(client):
    entry = Entry.objects.create(title='Task', priority='high')

    form = client.get(reverse('entry_edit', args=[entry.pk])).context['form']

    html = str(form['priority'])
    assert [value for value, _ in form.fields['priority'].choices] == ['low', 'medium', 'high']
    assert 'Let AI choose' not in html
    assert '<option value="high" selected>' in html


@pytest.mark.parametrize('priority', ['low', 'medium', 'high'])
def test_chosen_priority_is_saved_and_shown(client, priority):
    response = client.post(
        reverse('entry_list'), {'title': 'Task', 'priority': priority}, follow=True
    )

    assert Entry.objects.get().priority == priority
    content = response.content.decode()
    if priority == 'medium':
        assert 'class="priority priority-medium"' not in content
    elif priority == 'high':
        assert 'class="priority priority-high">! High</span>' in content
    else:
        assert 'class="priority priority-low">Low priority</span>' in content


@pytest.mark.parametrize('data', [{}, {'priority': ''}], ids=['missing', 'empty'])
def test_priority_defaults_to_medium(client, data):
    client.post(reverse('entry_list'), {'title': 'Task', **data})

    assert Entry.objects.get().priority == 'medium'


def test_invalid_priority_shows_error_and_saves_nothing(client):
    response = client.post(reverse('entry_list'), {'title': 'Bad', 'priority': 'urgent'})

    assert response.status_code == 200
    assert response.context['form'].errors['priority'][0] in response.content.decode()
    assert Entry.objects.count() == 0


@pytest.mark.parametrize(
    ('query', 'shown', 'hidden'),
    [
        ('?show=open', ['Open task'], ['Done task']),
        ('?show=done', ['Done task'], ['Open task']),
        ('', ['Open task', 'Done task'], []),
        ('?show=banana', ['Open task', 'Done task'], []),
    ],
    ids=['open', 'done', 'all', 'unknown value shows all'],
)
def test_filter_shows_the_right_entries(client, query, shown, hidden):
    Entry.objects.create(title='Open task')
    Entry.objects.create(title='Done task', done=True)

    content = client.get(reverse('entry_list') + query).content.decode()

    for title in shown:
        assert title in content
    for title in hidden:
        assert title not in content


@pytest.mark.parametrize(
    ('query', 'active'),
    [('?show=done', 'Done'), ('', 'All'), ('?show=x', 'All')],
)
def test_active_filter_link_is_highlighted(client, query, active):
    content = client.get(reverse('entry_list') + query).content.decode()

    assert f'class="active" aria-current="true">{active} (' in content
    assert content.count('class="active"') == 1


def test_the_open_view_is_highlighted_on_the_open_count(client):
    content = client.get(reverse('entry_list') + '?show=open').content.decode()

    assert 'class="open-link active" href="?show=open" aria-current="true">0 open</a>' in content
    assert 'class="active"' not in content


def test_empty_filter_says_so(client):
    Entry.objects.create(title='Open task')

    content = client.get(reverse('entry_list') + '?show=done').content.decode()

    assert 'No done entries.' in content


def test_filter_links_show_global_open_done_and_all_counts(client):
    Entry.objects.create(title='Open one')
    Entry.objects.create(title='Open two')
    Entry.objects.create(title='Done one', done=True)

    content = client.get(reverse('entry_list')).content.decode()

    assert '>2 open</a>' in content
    assert '>Done (1)</a>' in content
    assert '>All (3)</a>' in content


def test_filter_counts_follow_search_and_tag(client):
    tagged_open = Entry.objects.create(title='Matching open')
    Entry.objects.create(title='Other open')
    tagged_done = Entry.objects.create(title='Matching done', done=True)
    tag = Tag.objects.create(name='uni')
    tagged_open.tags.add(tag)
    tagged_done.tags.add(tag)

    content = client.get(
        reverse('entry_list'), {'q': 'Matching', 'tag': 'uni'}
    ).content.decode()

    assert '>1 open</a>' in content
    assert '>Done (1)</a>' in content
    assert '>All (2)</a>' in content


def test_filter_counts_show_zero_for_an_empty_list(client):
    content = client.get(reverse('entry_list')).content.decode()

    assert '>0 open</a>' in content
    assert '>Done (0)</a>' in content
    assert '>All (0)</a>' in content


@pytest.mark.parametrize(
    ('field', 'value'),
    [('title', 'Shopping list'), ('note', 'Buy milk')],
    ids=['title', 'note'],
)
def test_search_matches_title_or_note(client, field, value):
    Entry.objects.create(title='Shopping list', note='weekly')
    Entry.objects.create(title='Call mum', note='Buy milk')
    Entry.objects.create(title='Read book', note='evening')

    content = client.get(reverse('entry_list'), {'q': value}).content.decode()

    assert value in content
    expected_title = 'Shopping list' if field == 'title' else 'Call mum'
    assert expected_title in content
    assert 'Read book' not in content
    assert f'value="{value}"' in content


def test_search_is_case_insensitive(client):
    Entry.objects.create(title='Call Mum', note='Buy Milk')

    content = client.get(reverse('entry_list'), {'q': 'mILk'}).content.decode()

    assert 'Call Mum' in content
    assert 'value="mILk"' in content


@pytest.mark.parametrize(
    ('show', 'shown', 'hidden'),
    [
        ('open', 'Open milk', 'Done milk'),
        ('done', 'Done milk', 'Open milk'),
    ],
)
def test_search_combines_with_done_filter(client, show, shown, hidden):
    Entry.objects.create(title='Open milk')
    Entry.objects.create(title='Done milk', done=True)
    Entry.objects.create(title='Open book')

    content = client.get(
        reverse('entry_list'), {'q': 'milk', 'show': show}
    ).content.decode()

    assert shown in content
    assert hidden not in content
    assert 'Open book' not in content
    assert f'value="milk"' in content
    assert f'?q=milk&amp;show={"done" if show == "open" else "open"}' in content
    assert 'href="/?q=milk">All (' in content


def test_empty_search_shows_everything(client):
    Entry.objects.create(title='Open task')
    Entry.objects.create(title='Done task', done=True)

    content = client.get(reverse('entry_list'), {'q': ''}).content.decode()

    assert 'Open task' in content
    assert 'Done task' in content
    assert 'No entries match.' not in content


def test_search_without_matches_shows_message(client):
    Entry.objects.create(title='Shopping', note='milk')

    content = client.get(reverse('entry_list'), {'q': 'missing'}).content.decode()

    assert 'No entries match "missing".' in content
    assert 'Shopping' not in content


# S14: AI summary of long notes (the AI is always mocked)

LONG_NOTE = 'word ' * 70  # 350 characters


def test_summarize_button_only_for_long_notes(client):
    long_entry = Entry.objects.create(title='Long', note=LONG_NOTE)
    short_entry = Entry.objects.create(title='Short', note='short note')

    content = client.get(reverse('entry_list')).content.decode()

    assert reverse('entry_summarize', args=[long_entry.pk]) in content
    assert reverse('entry_summarize', args=[short_entry.pk]) not in content


def test_summary_is_saved_and_shown(client, monkeypatch):
    monkeypatch.setattr('entries.views.ai.summarize_note', lambda note: 'Short version.')
    entry = Entry.objects.create(title='Long', note=LONG_NOTE)

    response = client.post(reverse('entry_summarize', args=[entry.pk]), follow=True)

    entry.refresh_from_db()
    assert entry.summary == 'Short version.'
    assert entry.note == LONG_NOTE
    assert 'Summary: Short version.' in response.content.decode()


def test_ai_failure_shows_message_and_changes_nothing(client, monkeypatch):
    monkeypatch.setattr('entries.views.ai.summarize_note', lambda note: None)
    entry = Entry.objects.create(title='Long', note=LONG_NOTE)

    response = client.post(reverse('entry_summarize', args=[entry.pk]), follow=True)

    assert 'Summary not available right now' in response.content.decode()
    entry.refresh_from_db()
    assert entry.summary == ''
    assert entry.note == LONG_NOTE


def test_short_note_is_never_sent_to_the_ai(client, monkeypatch):
    def fail(note):
        raise AssertionError('AI must not be called')

    monkeypatch.setattr('entries.views.ai.summarize_note', fail)
    entry = Entry.objects.create(title='Short', note='short')

    response = client.post(reverse('entry_summarize', args=[entry.pk]))

    assert response.status_code == 302


def test_summarize_get_and_unknown_id(client):
    entry = Entry.objects.create(title='Long', note=LONG_NOTE)

    assert client.get(reverse('entry_summarize', args=[entry.pk])).status_code == 405
    assert client.post(reverse('entry_summarize', args=[999])).status_code == 404


def test_editing_the_note_clears_the_old_summary(client):
    entry = Entry.objects.create(title='Long', note=LONG_NOTE, summary='Old summary.')

    client.post(reverse('entry_edit', args=[entry.pk]), {'title': 'Long', 'note': 'new note'})

    entry.refresh_from_db()
    assert entry.summary == ''


def test_editing_only_the_title_keeps_the_summary(client):
    note = 'line one\n' + LONG_NOTE
    entry = Entry.objects.create(title='Long', note=note, summary='Old summary.')

    # The browser sends \r\n line endings; that is not a change of the note.
    client.post(
        reverse('entry_edit', args=[entry.pk]),
        {'title': 'New', 'note': note.replace('\n', '\r\n')},
    )

    entry.refresh_from_db()
    assert entry.summary == 'Old summary.'


def titles(client, query):
    response = client.get(reverse('entry_list') + query)
    return [entry.title for entry in response.context['entries']]


@pytest.fixture
def dated_entries():
    day = datetime.date(2026, 12, 10)
    Entry.objects.create(title='later', due_date=day + datetime.timedelta(days=5))
    Entry.objects.create(title='soon 16h', due_date=day, due_time=datetime.time(16, 0))
    Entry.objects.create(title='soon 9h', due_date=day, due_time=datetime.time(9, 0))
    Entry.objects.create(title='soon no time', due_date=day)
    Entry.objects.create(title='undated')
    Entry.objects.create(title='done early', done=True, due_date=day - datetime.timedelta(days=5))


NEWEST = ['undated', 'soon no time', 'soon 9h', 'soon 16h', 'later', 'done early']
BY_DUE = ['soon 9h', 'soon 16h', 'soon no time', 'later', 'undated', 'done early']


@pytest.mark.parametrize(
    ('query', 'expected'),
    [('', NEWEST), ('?sort=banana', NEWEST), ('?sort=due', BY_DUE)],
    ids=['default', 'unknown', 'due'],
)
def test_sort_order(client, dated_entries, query, expected):
    assert titles(client, query) == expected


def test_sort_works_together_with_the_filter(client, dated_entries):
    assert titles(client, '?show=open&sort=due') == BY_DUE[:-1]


def test_sort_and_filter_links_keep_each_other_and_other_parameters(client):
    content = client.get(reverse('entry_list') + '?show=open&sort=due&q=milk').content.decode()

    # Filter links keep the sort, sort links keep the filter; both keep a search.
    assert 'href="?show=done&amp;sort=due&amp;q=milk"' in content
    assert 'href="/?sort=due&amp;q=milk"' in content
    assert 'href="?show=open&amp;q=milk"' in content


@pytest.mark.parametrize(
    ('query', 'current'),
    [('', 'Newest'), ('?sort=due', 'Due date'), ('?sort=x', 'Newest')],
)
def test_current_sort_link_is_highlighted(client, query, current):
    content = client.get(reverse('entry_list') + query).content.decode()

    assert f'class="current" aria-current="true">{current}</a>' in content
    assert content.count('class="current"') == 1


def test_search_keeps_the_sort(client):
    content = client.get(reverse('entry_list') + '?sort=due').content.decode()

    assert '<input type="hidden" name="sort" value="due">' in content


def test_sort_works_together_with_search_and_tag(client, dated_entries):
    for entry in Entry.objects.filter(title__in=['later', 'soon 9h', 'undated']):
        entry.tags.create(name=f'uni-{entry.pk}')
    assert titles(client, '?q=soon&sort=due') == ['soon 9h', 'soon 16h', 'soon no time']
    tag = Entry.objects.get(title='later').tags.get().name
    assert titles(client, f'?tag={tag}&sort=due') == ['later']
