def titles(response):
    return [e["title"] for e in response.data["events"]]


def find(response, title):
    return next(e for e in response.data["events"] if e["title"] == title)


def test_list_returns_published_events_soonest_first(api):
    response = api().get("/api/events/")

    assert response.status_code == 200
    assert titles(response) == [
        "Intro to Python Night",
        "Open Mic at the Mill",
        "Riverside 5K",
        "Dumpling Workshop",
        "Debugging Clinic",
        "Sketching in the Park",
    ]
    assert response.data["count"] == 6


def test_list_hides_unpublished_events(api):
    # Even the organiser does not see an unpublished event in the public list.
    response = api("ava").get("/api/events/")

    assert "Members-only Planning Session" not in titles(response)


def test_list_filters_by_category(api):
    response = api().get("/api/events/", {"category": "Tech"})

    assert titles(response) == ["Intro to Python Night", "Debugging Clinic"]
    assert response.data["count"] == 2


def test_list_category_filter_ignores_case(api):
    response = api().get("/api/events/", {"category": "tech"})

    assert titles(response) == ["Intro to Python Night", "Debugging Clinic"]


def test_list_searches_titles_and_descriptions(api):
    by_title = api().get("/api/events/", {"search": "open mic"})
    by_description = api().get("/api/events/", {"search": "bandstand"})

    assert titles(by_title) == ["Open Mic at the Mill"]
    assert titles(by_description) == ["Sketching in the Park"]


def test_list_filters_by_tag(api):
    response = api().get("/api/events/", {"tag": "beginners"})

    assert titles(response) == ["Intro to Python Night", "Dumpling Workshop"]


def test_list_combines_filters(api):
    response = api().get("/api/events/", {"category": "Tech", "tag": "debugging"})

    assert titles(response) == ["Debugging Clinic"]
    assert response.data["count"] == 1


def test_list_with_no_match_is_empty(api):
    response = api().get("/api/events/", {"search": "zeppelin"})

    assert response.status_code == 200
    assert response.data == {"events": [], "count": 0}


def test_list_reports_how_full_each_event_is(api):
    response = api().get("/api/events/")

    # Two seats, both taken, one person waiting.
    workshop = find(response, "Dumpling Workshop")
    assert workshop["capacity"] == 2
    assert workshop["goingCount"] == 2
    assert workshop["seatsLeft"] == 0

    python_night = find(response, "Intro to Python Night")
    assert python_night["goingCount"] == 1
    assert python_night["seatsLeft"] == 29


def test_my_events_are_newest_first_and_include_unpublished(api):
    response = api("ava").get("/api/events/mine/")

    assert response.status_code == 200
    assert titles(response) == [
        "Members-only Planning Session",
        "Debugging Clinic",
        "Intro to Python Night",
    ]
    assert response.data["count"] == 3


def test_my_events_is_empty_for_someone_with_none(api):
    response = api("dev").get("/api/events/mine/")

    assert response.data == {"events": [], "count": 0}


def test_my_events_requires_a_caller(api):
    response = api().get("/api/events/mine/")

    assert response.status_code == 401
    assert response.data == {"error": "Authentication required"}
