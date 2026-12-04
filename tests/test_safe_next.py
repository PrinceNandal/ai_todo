import pytest
from django.urls import reverse

from entries.models import Entry, Tag

pytestmark = pytest.mark.django_db


def test_list_actions_send_the_full_current_url_as_next(client):
    entry = Entry.objects.create(title='Task', note='word ' * 70)
    entry.tags.add(Tag.objects.create(name='uni'))
    current = reverse('entry_list') + '?q=Ta&show=open&sort=due&tag=uni'

    response = client.get(current)
    content = response.content.decode()

    expected_next = 'name="next" value="/?q=Ta&amp;show=open&amp;sort=due&amp;tag=uni"'
    # Includes the bulk form (S43).
    assert content.count(expected_next) == 9
    assert f'href="{reverse("entry_edit", args=[entry.pk])}?next=' in content


def test_day_plan_edit_link_keeps_current_list_url(client):
    entry = Entry.objects.create(title='Task')
    session = client.session
    session['day_plan'] = [{'id': entry.pk, 'reason': 'Today'}]
    session.save()
    current = reverse('entry_list') + '?q=Ta&show=open&sort=due&tag=uni'

    content = client.get(current).content.decode()

    assert (
        f'href="{reverse("entry_edit", args=[entry.pk])}?next=/%3Fq%3DTa%26show%3Dopen%26sort%3Ddue%26tag%3Duni"'
        in content
    )


def test_invalid_add_keeps_the_current_list_url(client):
    current = reverse('entry_list') + '?q=Ta&show=open&sort=due&tag=uni'

    response = client.post(
        reverse('entry_list'),
        {'title': '', 'next': current},
    )

    assert response.status_code == 200
    assert 'name="next" value="/?q=Ta&amp;show=open&amp;sort=due&amp;tag=uni"' in response.content.decode()

def test_safe_relative_next_redirect_is_used(client):
    entry = Entry.objects.create(title='Task')
    next_url = reverse('entry_list') + '?q=task&show=open&sort=due&tag=uni'

    response = client.post(
        reverse('entry_toggle', args=[entry.pk]),
        {'next': next_url},
    )

    assert response.status_code == 302
    assert response.url == next_url


@pytest.mark.parametrize('action', ['entry_delete', 'entry_summarize'])
def test_delete_and_summarize_keep_safe_next(client, monkeypatch, action):
    entry = Entry.objects.create(title='Task', note='word ' * 70)
    if action == 'entry_summarize':
        monkeypatch.setattr('entries.views.ai.summarize_note', lambda note: 'Short summary.')
    next_url = reverse('entry_list') + '?q=task&show=open&sort=due&tag=uni'

    response = client.post(
        reverse(action, args=[entry.pk]),
        {'next': next_url},
    )

    assert response.status_code == 302
    assert response.url == next_url


@pytest.mark.parametrize(
    'next_url',
    ['https://evil.example/phish', '//evil.example/phish', 'javascript:alert(1)'],
)
def test_external_next_falls_back_to_list(client, next_url):
    entry = Entry.objects.create(title='Task')

    response = client.post(
        reverse('entry_toggle', args=[entry.pk]),
        {'next': next_url},
    )

    assert response.status_code == 302
    assert response.url == reverse('entry_list')


def test_edit_save_and_cancel_preserve_safe_next(client):
    entry = Entry.objects.create(title='Old')
    next_url = reverse('entry_list') + '?q=Old&show=open&sort=due&tag=uni'

    page = client.get(
        reverse('entry_edit', args=[entry.pk]),
        {'next': next_url},
    )
    content = page.content.decode()
    assert 'name="next" value="/?q=Old&amp;show=open&amp;sort=due&amp;tag=uni"' in content
    assert 'href="/?q=Old&amp;show=open&amp;sort=due&amp;tag=uni"' in content

    response = client.post(
        reverse('entry_edit', args=[entry.pk]),
        {'title': 'New', 'next': next_url},
    )
    assert response.url == next_url


def test_filter_sort_search_and_tag_links_keep_other_parameters(client):
    entry = Entry.objects.create(title='Matching', note='word ' * 70)
    entry.tags.add(Tag.objects.create(name='uni'))

    page = client.get(
        reverse('entry_list'),
        {'q': 'Match', 'show': 'open', 'sort': 'due', 'tag': 'uni'},
    )
    content = page.content.decode()

    assert 'name="tag" value="uni"' in content
    assert 'name="show" value="open"' in content
    assert 'name="sort" value="due"' in content
    assert 'href="?q=Match&amp;show=done&amp;sort=due&amp;tag=uni"' in content
    assert 'href="/?q=Match&amp;sort=due&amp;tag=uni"' in content
    assert 'href="?q=Match&amp;show=open&amp;sort=due&amp;tag=uni" class="current" aria-current="true">Due date</a>' in content
    assert 'href="?q=Match&amp;show=open&amp;tag=uni">Newest</a>' in content
    assert 'href="?q=Match&amp;show=open&amp;sort=due&amp;tag=uni">uni</a>' in content
    assert 'href="/?q=Match&amp;show=open&amp;sort=due">Show all tags</a>' in content


def test_edit_page_actions_keep_next(client):
    """Snooze and the other edit-page actions come back to the edit page with the same next."""
    entry = Entry.objects.create(title='Task')
    next_url = reverse('entry_list') + '?show=open'

    response = client.post(reverse('entry_snooze', args=[entry.pk]), {'to': 'tomorrow', 'next': next_url})

    assert response.url == reverse('entry_edit', args=[entry.pk]) + '?next=%2F%3Fshow%3Dopen'
    page = client.get(response.url).content.decode()
    assert page.count('name="next" value="/?show=open"') >= 3
    assert 'href="/?show=open">Cancel' in page
