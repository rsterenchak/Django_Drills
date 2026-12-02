from events.models import Event


def url(event):
    return f"/api/events/{event.id}/"


def test_detail_returns_the_event(api, event, user):
    response = api().get(url(event("Riverside 5K")))

    assert response.status_code == 200
    data = response.data["event"]
    assert data["title"] == "Riverside 5K"
    assert data["category"] == "Sports"
    assert data["tags"] == ["running", "outdoors"]
    assert data["startsAt"] == "2031-03-15T08:00:00Z"
    assert data["durationMinutes"] == 60
    assert data["capacity"] == 100
    assert data["goingCount"] == 1
    assert data["seatsLeft"] == 99
    assert data["organiser"] == {
        "id": user("cara").id,
        "name": "Cara Novak",
        "email": "cara@example.com",
        "bio": "Trail runner and gallery volunteer.",
    }


def test_detail_of_a_missing_event_is_404(api):
    response = api().get("/api/events/999999/")

    assert response.status_code == 404
    assert response.data == {"error": "Event not found"}


def test_unpublished_event_is_hidden_from_everyone_else(api, event):
    hidden = url(event("Members-only Planning Session"))

    assert api().get(hidden).status_code == 404
    assert api("ben").get(hidden).status_code == 404


def test_unpublished_event_is_visible_to_its_organiser(api, event):
    response = api("ava").get(url(event("Members-only Planning Session")))

    assert response.status_code == 200
    assert response.data["event"]["published"] is False


def test_update_changes_only_the_fields_sent(api, event):
    target = event("Open Mic at the Mill")

    response = api("ben").put(
        url(target), {"title": "Open Mic Night", "durationMinutes": 150}, format="json"
    )

    assert response.status_code == 200
    assert response.data["message"] == "Event updated successfully"
    data = response.data["event"]
    assert data["title"] == "Open Mic Night"
    assert data["durationMinutes"] == 150
    assert data["category"] == "Music"
    assert data["capacity"] == 40
    assert data["tags"] == ["live", "acoustic"]

    target.refresh_from_db()
    assert target.title == "Open Mic Night"
    assert target.duration_minutes == 150


def test_update_by_someone_else_is_403(api, event):
    target = event("Open Mic at the Mill")

    response = api("ava").put(url(target), {"title": "Hijacked"}, format="json")

    assert response.status_code == 403
    assert response.data == {"error": "Only the organiser can change this event"}
    target.refresh_from_db()
    assert target.title == "Open Mic at the Mill"


def test_update_requires_a_caller(api, event):
    response = api().put(
        url(event("Open Mic at the Mill")), {"title": "Anonymous"}, format="json"
    )

    assert response.status_code == 401


def test_update_rejects_bad_values(api, event):
    response = api("ben").put(
        url(event("Open Mic at the Mill")), {"capacity": 0}, format="json"
    )

    assert response.status_code == 400
    assert "capacity" in response.data["errors"]


def test_unpublishing_removes_the_event_from_the_public_list(api, event):
    target = event("Open Mic at the Mill")

    response = api("ben").put(url(target), {"published": False}, format="json")

    assert response.status_code == 200
    assert response.data["event"]["published"] is False
    listing = api().get("/api/events/")
    assert "Open Mic at the Mill" not in [e["title"] for e in listing.data["events"]]


def test_raising_capacity_seats_the_waitlist(api, event):
    # Seeded with two seats, both taken, and Dev waiting.
    workshop = event("Dumpling Workshop")

    response = api("ben").put(url(workshop), {"capacity": 3}, format="json")

    assert response.status_code == 200
    assert response.data["event"]["goingCount"] == 3
    assert response.data["event"]["seatsLeft"] == 0
    attendees = api().get(f"{url(workshop)}attendees/")
    assert [u["name"] for u in attendees.data["going"]] == [
        "Ava Lin",
        "Cara Novak",
        "Dev Patel",
    ]
    assert attendees.data["waitlist"] == []


def test_delete_removes_the_event(api, event):
    target = event("Sketching in the Park")

    response = api("cara").delete(url(target))

    assert response.status_code == 204
    assert not Event.objects.filter(pk=target.id).exists()
    assert api().get(url(target)).status_code == 404


def test_delete_by_someone_else_is_403(api, event):
    target = event("Sketching in the Park")

    response = api("ben").delete(url(target))

    assert response.status_code == 403
    assert Event.objects.filter(pk=target.id).exists()
