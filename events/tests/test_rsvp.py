def rsvp_url(event):
    return f"/api/events/{event.id}/rsvp/"


def attendees(api, event):
    data = api().get(f"/api/events/{event.id}/attendees/").data
    return (
        [u["name"] for u in data["going"]],
        [u["name"] for u in data["waitlist"]],
    )


def test_rsvp_takes_a_free_seat(api, event):
    python_night = event("Intro to Python Night")

    response = api("dev").post(rsvp_url(python_night))

    assert response.status_code == 201
    assert response.data["message"] == "You're going"
    assert response.data["rsvp"]["status"] == "going"
    assert response.data["rsvp"]["createdAt"]
    assert response.data["event"]["goingCount"] == 2
    assert response.data["event"]["seatsLeft"] == 28


def test_rsvp_to_a_full_event_joins_the_waitlist(api, event):
    workshop = event("Dumpling Workshop")

    response = api("ben").post(rsvp_url(workshop))

    assert response.status_code == 201
    assert response.data["message"] == "You're on the waitlist"
    assert response.data["rsvp"]["status"] == "waitlist"
    assert response.data["event"]["goingCount"] == 2
    assert response.data["event"]["seatsLeft"] == 0


def test_the_last_seat_is_a_seat_not_a_waitlist_place(api, payload):
    created = api("ava").post("/api/events/", payload(capacity=1), format="json")
    url = f"/api/events/{created.data['event']['id']}/rsvp/"

    first = api("ben").post(url)
    second = api("cara").post(url)

    assert first.data["rsvp"]["status"] == "going"
    assert first.data["event"]["seatsLeft"] == 0
    assert second.data["rsvp"]["status"] == "waitlist"


def test_rsvp_twice_is_409(api, event):
    python_night = event("Intro to Python Night")

    response = api("ben").post(rsvp_url(python_night))

    assert response.status_code == 409
    assert response.data == {"error": "You have already responded to this event"}
    assert attendees(api, python_night) == (["Ben Okafor"], [])


def test_rsvp_requires_a_caller(api, event):
    response = api().post(rsvp_url(event("Intro to Python Night")))

    assert response.status_code == 401
    assert response.data == {"error": "Authentication required"}


def test_rsvp_to_a_missing_event_is_404(api):
    response = api("dev").post("/api/events/999999/rsvp/")

    assert response.status_code == 404
    assert response.data == {"error": "Event not found"}


def test_rsvp_to_someone_elses_unpublished_event_is_404(api, event):
    response = api("ben").post(rsvp_url(event("Members-only Planning Session")))

    assert response.status_code == 404


def test_attendees_are_listed_in_the_order_they_responded(api, event):
    going, waitlist = attendees(api, event("Dumpling Workshop"))

    assert going == ["Ava Lin", "Cara Novak"]
    assert waitlist == ["Dev Patel"]


def test_cancel_frees_the_seat(api, event):
    python_night = event("Intro to Python Night")

    response = api("ben").delete(rsvp_url(python_night))

    assert response.status_code == 200
    assert response.data["message"] == "RSVP cancelled"
    assert response.data["event"]["goingCount"] == 0
    assert response.data["event"]["seatsLeft"] == 30
    assert attendees(api, python_night) == ([], [])


def test_cancel_gives_the_seat_to_whoever_waited_longest(api, event):
    # Dev is already waiting; Ben joins the waitlist behind him.
    workshop = event("Dumpling Workshop")
    api("ben").post(rsvp_url(workshop))

    response = api("ava").delete(rsvp_url(workshop))

    assert response.status_code == 200
    assert response.data["event"]["goingCount"] == 2
    going, waitlist = attendees(api, workshop)
    assert going == ["Cara Novak", "Dev Patel"]
    assert waitlist == ["Ben Okafor"]


def test_cancelling_a_waitlist_place_moves_nobody(api, event):
    workshop = event("Dumpling Workshop")

    response = api("dev").delete(rsvp_url(workshop))

    assert response.status_code == 200
    assert attendees(api, workshop) == (["Ava Lin", "Cara Novak"], [])


def test_cancel_without_an_rsvp_is_404(api, event):
    response = api("dev").delete(rsvp_url(event("Riverside 5K")))

    assert response.status_code == 404
    assert response.data == {"error": "You have no RSVP for this event"}
