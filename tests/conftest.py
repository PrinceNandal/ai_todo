import pytest


@pytest.fixture(autouse=True)
def no_real_ai(monkeypatch):
    """A developer's .env may hold a real key; tests must never use it."""
    monkeypatch.delenv('GEMINI_API_KEY', raising=False)
