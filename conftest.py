import pytest
from django.core.management import call_command
from rest_framework.test import APIClient

from events.models import Event, User


@pytest.fixture(autouse=True)
def fast_passwords(settings):
    # Seeding hashes four passwords per test. The default hasher is slow on
    # purpose, which would make the suite take most of a minute.
    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]


@pytest.fixture
def seeded(db):
    """Load the known users, events and RSVPs from the seed_data command."""
    call_command("seed_data", verbosity=0)


@pytest.fixture
def user(seeded):
    """user("ava") is the seeded user ava@example.com."""

    def find(name):
        return User.objects.get(email=f"{name}@example.com")

    return find


@pytest.fixture
def api(user):
    """api("ava") calls the API as Ava; api() calls it with no X-User-Id."""

    def make(name=None):
        client = APIClient()
        if name:
            client.credentials(HTTP_X_USER_ID=str(user(name).id))
        return client

    return make


@pytest.fixture
def event(seeded):
    """event("Riverside 5K") is the seeded event with that title."""

    def find(title):
        return Event.objects.get(title=title)

    return find


@pytest.fixture
def payload():
    """A complete, valid body for POST /api/events/; pass fields to override."""

    def build(**overrides):
        body = {
            "title": "Board Game Evening",
            "description": "Bring a game or borrow one of ours.",
            "summary": "Games, snacks, good company.",
            "category": "Food",
            "tags": ["games", "social"],
            "startsAt": "2031-05-01T18:30:00Z",
            "durationMinutes": 180,
            "capacity": 20,
        }
        body.update(overrides)
        return body

    return build
