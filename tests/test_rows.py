"""S46: the todo list as Tempo rows with a check dot."""

import re
from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from entries.models import Entry, Tag

pytestmark = pytest.mark.django_db


def page(client, **query):
    return client.get(reverse('entry_list'), query).content.decode()


def row(html):
    return html[html.index('<li class="entry'):html.index('</ul>\n    ')]


def test_header_row_names_the_columns(client):
    Entry.objects.create(title='Pay rent')

    html = page(client)

    # S60: as design B2: Task, List (tags) and Due, then the row menu.
    assert '<span>Task</span><span>List</span><span>Due</span>' in html
    assert 'grid-template-columns: 28px minmax(0, 1fr) 180px 130px 36px' in html


def test_check_dot_is_the_done_button_and_comes_first(client):
    entry = Entry.objects.create(title='Pay rent')

    html = page(client)

    form = html[html.index('class="dot-form"'):]
    form = form[:form.index('</form>')]
    assert 'class="check-dot"' in form and 'Done: Pay rent' in form
    assert reverse('entry_toggle', args=[entry.pk]) in html
    assert 'name="next"' in form
    assert html.index('class="check-dot"') < html.index('class="title"')
    assert '.entry.done button.check-dot::before { background: var(--accent)' in html


def test_row_still_shows_every_state(client):
    entry = Entry.objects.create(
        title='Pay rent', priority='high', ai_priority=True, ai_tags=True, pinned=True,
        due_date=timezone.localdate() - timedelta(days=1),
    )
    entry.tags.add(Tag.objects.create(name='home'))
    step = entry.add_subtask('one')
    step.done = True
    step.save()
    entry.add_subtask('two')

    html = page(client)

    for text in ('! High', 'AI suggested', 'Overdue', 'Steps done: 1/2', '>Pinned<', '>home</a>', 'Unpin'):
        assert text in html
    assert html.index('class="tags-cell"') < html.index('class="due-cell') < html.index('class="actions"')


def test_row_actions_are_ordinary_links_and_buttons(client):
    Entry.objects.create(title='Pay rent', note='x' * 300)

    html = page(client)

    # S60: the actions sit in the row's "⋯" menu; the select box sits by the title.
    actions = html[html.index('class="actions"'):html.index('</li>')]
    for label in ('Edit<', 'Summarize<', 'Delete<', 'Suggest steps<'):
        assert label in actions
    row = html[html.index('<li class="entry'):html.index('</li>')]
    assert 'Select: Pay rent<' in row and 'form="bulk-form"' in row
    assert '<summary title="More actions">' in row
    assert 'tabindex="-1"' not in actions


@pytest.mark.parametrize(('query', 'pill'), [
    # Today and Upcoming are boards (S55, S59): no pills; a search on them shows the list.
    ({}, 'All (2)'), ({'when': 'today', 'q': 'n'}, 'Today'), ({'when': 'upcoming', 'q': 'n'}, 'Upcoming'),
    ({'show': 'done'}, 'Done (1)'),
])
def test_four_pills_sit_with_the_title(client, query, pill):
    Entry.objects.create(title='Open')
    Entry.objects.create(title='Finished', done=True)

    html = page(client, **query)

    heading = html[html.index('class="page-heading"'):html.index('class="panel quick-add"')]
    nav = heading[heading.index('aria-label="Filter entries"'):heading.index('</nav>')]
    labels = [text.strip() for text in re.findall(r'>([^<>]+)</a>', nav)]
    assert labels == ['All (2)', 'Today', 'Upcoming', 'Done (1)']
    assert f'class="active" aria-current="true">{pill}</a>' in nav


def test_pills_change_the_view_and_keep_search_tag_and_sort(client):
    html = page(client, q='a', tag='uni', sort='due', show='done')

    assert 'href="?q=a&amp;tag=uni&amp;sort=due&amp;when=today"' in html
    assert 'href="/?q=a&amp;tag=uni&amp;sort=due">All (' in html


def test_phone_layout_moves_tags_and_due_under_the_title(client):
    html = page(client)

    assert '.entry-head { display: none; }' in html
    # S60: title on the first line, list and due side by side on the second.
    assert '.task { grid-column: 2 / 4; grid-row: 1; }' in html
    assert '.tags-cell { grid-column: 2; grid-row: 2; }' in html
    assert '.due-cell { grid-column: 3; grid-row: 2; }' in html
    assert 'button.check-dot { width: 44px; height: 44px;' in html


def _luminance(colour):
    channels = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def test_done_titles_are_readable_in_light_and_dark(client):
    roots = re.findall(r':root(?:\[data-theme="dark"\])?\s*\{([^}]*)\}', page(client))
    assert len(roots) == 2
    for root in roots:
        text, panel = (
            _luminance(re.search(rf'{name}:\s*(#[0-9A-Fa-f]{{6}})', root)[1])
            for name in ('--done-text', '--panel')
        )
        assert (max(text, panel) + 0.05) / (min(text, panel) + 0.05) >= 4.5
