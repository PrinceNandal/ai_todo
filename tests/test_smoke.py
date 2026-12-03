import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_home_page_loads(client):
    response = client.get(reverse('entry_list'))

    assert response.status_code == 200
    assert b'Notes &amp; Todos' in response.content
