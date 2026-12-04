"""S38: accessible buttons, announced messages, visible meaning of the AI mark."""

import pytest
from django.urls import reverse

from entries.models import Entry

pytestmark = pytest.mark.django_db


def page(client, url=None, **params):
    return client.get(url or reverse('entry_list'), params).content.decode()


def test_card_buttons_name_their_entry(client):
    entry = Entry.objects.create(title='Pay rent', note='x' * 300)

    html = page(client)

    for label in ['Edit', 'Summarize', 'Delete']:
        assert f'{label}<span class="visually-hidden">: Pay rent</span>' in html
    assert '<span class="visually-hidden">Done: Pay rent</span>' in html  # the check dot
    entry.done = True
    entry.save()
    assert '<span class="visually-hidden">Undo: Pay rent</span>' in page(client)


def test_navs_are_labelled_and_mark_the_current_link(client):
    html = page(client, show='open', sort='due')

    assert 'aria-label="Filter entries"' in html
    assert 'aria-label="Sort entries"' in html
    assert html.count('aria-current="true"') == 2
    assert 'aria-current="true">0 open</a>' in html
    assert 'class="active" aria-current="true">All (' in page(client)
    assert 'class="current" aria-current="true">Due date' in html


def test_messages_are_announced(client):
    response = client.post(reverse('entry_list'), {'title': 'Pay rent'}, follow=True)

    html = response.content.decode()
    assert '<div role="status">\n      <ul class="messages">' in html


def messages_after(response):
    return [str(m) for m in response.context['messages']]


def test_each_action_says_what_it_did(client):
    add = client.post(reverse('entry_list'), {'title': 'Pay rent'}, follow=True)
    assert messages_after(add) == ['Added "Pay rent".']
    entry = Entry.objects.get()

    done = client.post(reverse('entry_toggle', args=[entry.pk]), follow=True)
    assert messages_after(done) == ['Marked "Pay rent" as done.']
    undo = client.post(reverse('entry_toggle', args=[entry.pk]), follow=True)
    assert messages_after(undo) == ['Marked "Pay rent" as open again.']

    edit = client.post(reverse('entry_edit', args=[entry.pk]), {'title': 'Pay the rent'}, follow=True)
    assert messages_after(edit) == ['Saved "Pay the rent".']

    delete = client.post(reverse('entry_delete', args=[entry.pk]), follow=True)
    assert messages_after(delete) == ['Deleted "Pay the rent".']


@pytest.mark.parametrize('done, expected', [
    (0, 'No done entries to delete.'),
    (1, 'Deleted 1 done entry.'),
    (2, 'Deleted 2 done entries.'),
])
def test_clear_done_message_uses_the_right_plural(client, done, expected):
    for i in range(done):
        Entry.objects.create(title=f'Task {i}', done=True)

    response = client.post(reverse('entry_clear_done'), follow=True)

    assert messages_after(response) == [expected]


def test_ai_mark_is_explained_in_visible_text(client):
    entry = Entry.objects.create(title='Pay rent', ai_priority=True)

    assert 'The AI chose the priority or tags' in page(client)
    assert 'The AI chose the priority.' in page(client, reverse('entry_edit', args=[entry.pk]))


def test_no_ai_explanation_without_ai_marks(client):
    entry = Entry.objects.create(title='Pay rent')

    assert 'The AI chose' not in page(client)
    assert 'The AI chose' not in page(client, reverse('entry_edit', args=[entry.pk]))


def test_no_legend_for_ai_tags_mark_without_tags(client):
    Entry.objects.create(title='Pay rent', ai_tags=True)

    assert 'ai-legend' not in page(client)


def test_tempo_mobile_controls_keep_touch_targets(client):
    html = page(client)

    assert '@media (max-width: 36rem)' in html
    assert 'min-height: 44px' in html
    assert 'width: 44px; height: 44px' in html
    assert 'a { min-height: 44px; display: inline-flex; align-items: center;' in html
    assert 'input[type=time], input[type=file], select { min-height: 44px; }' in html
