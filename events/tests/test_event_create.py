import pytest

from events.models import Event

EVENT_KEYS = {
    "id",
    "title",
    "description",
    "summary",
    "category",
    "tags",
    "startsAt",
    "durationMinutes",
    "capacity",
    "goingCount",
    "seatsLeft",
    "published",
    "organiser",
    "createdAt",
    "updatedAt",
}


def test_create_returns_201_and_the_event(api, user, payload):
    response = api("ava").post("/api/events/", payload(), format="json")

    assert response.status_code == 201
    assert response.data["message"] == "Event created successfully"

    event = response.data["event"]
    assert set(event) == EVENT_KEYS
    assert event["title"] == "Board Game Evening"
    assert event["description"] == "Bring a game or borrow one of ours."
    assert event["summary"] == "Games, snacks, good company."
    assert event["category"] == "Food"
    assert event["tags"] == ["games", "social"]
    assert event["startsAt"] == "2031-05-01T18:30:00Z"
    assert event["durationMinutes"] == 180
    assert event["capacity"] == 20
    assert event["goingCount"] == 0
    assert event["seatsLeft"] == 20
    assert event["published"] is True
    assert event["organiser"] == {
        "id": user("ava").id,
        "name": "Ava Lin",
        "email": "ava@example.com",
        "bio": "Runs a weekend coding club.",
    }
    assert event["createdAt"]
    assert event["updatedAt"]


def test_create_with_only_required_fields_fills_defaults(api, payload):
    body = payload()
    for optional in ("summary", "tags", "durationMinutes"):
        del body[optional]

    response = api("ben").post("/api/events/", body, format="json")

    assert response.status_code == 201
    event = response.data["event"]
    assert event["tags"] == []
    assert event["durationMinutes"] == 60
    # A short description is its own summary.
    assert event["summary"] == "Bring a game or borrow one of ours."
    assert event["published"] is True
    assert event["organiser"]["name"] == "Ben Okafor"


def test_create_generates_a_summary_from_a_long_description(api, payload):
    description = (
        "We start with a walk through the old town, stop for lunch at the "
        "covered market, and finish with a tour of the print workshop where "
        "you can set a line of type yourself."
    )
    body = payload(description=description)
    del body["summary"]

    response = api("ava").post("/api/events/", body, format="json")

    assert response.status_code == 201
    # Cut at the last whole word inside 120 characters, then an ellipsis.
    assert response.data["event"]["summary"] == (
        "We start with a walk through the old town, stop for lunch at the "
        "covered market, and finish with a tour of the print..."
    )


def test_create_keeps_a_summary_the_organiser_wrote(api, payload):
    response = api("ava").post(
        "/api/events/", payload(summary="Short and mine."), format="json"
    )

    assert response.status_code == 201
    assert response.data["event"]["summary"] == "Short and mine."


def test_create_saves_the_event_for_the_caller(api, user, payload):
    response = api("cara").post("/api/events/", payload(), format="json")

    saved = Event.objects.get(pk=response.data["event"]["id"])
    assert saved.organiser == user("cara")
    assert saved.duration_minutes == 180
    assert saved.published is True


def test_created_event_appears_in_the_public_list(api, payload):
    created = api("ava").post("/api/events/", payload(), format="json")

    listing = api().get("/api/events/")

    ids = [e["id"] for e in listing.data["events"]]
    assert created.data["event"]["id"] in ids


def test_create_requires_a_caller(api, payload):
    response = api().post("/api/events/", payload(), format="json")

    assert response.status_code == 401
    assert response.data == {"error": "Authentication required"}


def test_create_ignores_a_caller_that_does_not_exist(api, payload):
    client = api()
    client.credentials(HTTP_X_USER_ID="999999")

    response = client.post("/api/events/", payload(), format="json")

    assert response.status_code == 401


def test_create_ignores_a_caller_id_that_is_not_a_number(api, payload):
    client = api()
    client.credentials(HTTP_X_USER_ID="ava")

    response = client.post("/api/events/", payload(), format="json")

    assert response.status_code == 401


@pytest.mark.parametrize("field", ["title", "description", "category", "startsAt", "capacity"])
def test_create_rejects_a_missing_required_field(api, payload, field):
    body = payload()
    del body[field]

    response = api("ava").post("/api/events/", body, format="json")

    assert response.status_code == 400
    assert field in response.data["errors"]


def test_create_rejects_a_blank_title(api, payload):
    response = api("ava").post("/api/events/", payload(title="   "), format="json")

    assert response.status_code == 400
    assert "title" in response.data["errors"]


def test_create_rejects_an_unknown_category(api, payload):
    response = api("ava").post(
        "/api/events/", payload(category="Gardening"), format="json"
    )

    assert response.status_code == 400
    assert "category" in response.data["errors"]


@pytest.mark.parametrize("category", ["Tech", "Music", "Sports", "Food", "Art"])
def test_create_accepts_every_listed_category(api, payload, category):
    response = api("ava").post(
        "/api/events/", payload(category=category), format="json"
    )

    assert response.status_code == 201
    assert response.data["event"]["category"] == category


def test_create_rejects_a_capacity_of_zero(api, payload):
    response = api("ava").post("/api/events/", payload(capacity=0), format="json")

    assert response.status_code == 400
    assert "capacity" in response.data["errors"]
