import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_home_page_loads(client):
    response = client.get(reverse('entry_list'))

    assert response.status_code == 200
    assert b'Notes &amp; Todos' in response.content


def test_no_function_is_defined_twice():
    """Merges have left a second copy of a view before; Python silently uses the last one."""
    import ast
    from pathlib import Path

    for name in ['views.py', 'ai.py', 'models.py', 'forms.py', 'backup.py']:
        tree = ast.parse((Path(__file__).parent.parent / 'src' / 'entries' / name).read_text())
        names = [n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))]
        assert len(names) == len(set(names)), name
