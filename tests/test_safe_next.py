import pytest
from django.urls import reverse

from entries.models import Entry, Tag

pytestmark = pytest.mark.django_db


def test_list_actions_send_the_full_current_url_as_next(client):
    entry = Entry.objects.create(title='Task')
    entry.tags.add(Tag.objects.create(name='uni'))
    current = reverse('entry_list') + '?q=Ta&show=open&sort=due&tag=uni'

    response = client.get(current)
    content = response.content.decode()

    assert 'name="next" value="/?q=Ta&amp;show=open&amp;sort=due&amp;tag=uni"' in content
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


def test_safe_relative_next_redirect_is_used(client):
    entry = Entry.objects.create(title='Task')
    next_url = reverse('entry_list') + '?q=task&show=open&sort=due&tag=uni'

    response = client.post(
        reverse('entry_toggle', args=[entry.pk]),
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
    Entry.objects.create(title='Matching')

    page = client.get(
        reverse('entry_list'),
        {'q': 'Match', 'show': 'open', 'sort': 'due', 'tag': 'uni'},
    )
    content = page.content.decode()

    assert 'name="tag" value="uni"' in content
    assert 'name="show" value="open"' in content
    assert 'sort=due' in content
