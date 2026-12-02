def comments_url(event):
    return f"/api/events/{event.id}/comments/"


def test_comments_are_listed_oldest_first(api, event):
    response = api().get(comments_url(event("Riverside 5K")))

    assert response.status_code == 200
    assert response.data["count"] == 2
    assert [c["body"] for c in response.data["comments"]] == [
        "Is the path stroller-friendly?",
        "Yes, it is paved the whole way.",
    ]
    assert [c["author"]["name"] for c in response.data["comments"]] == [
        "Ava Lin",
        "Cara Novak",
    ]


def test_an_event_with_no_comments_has_an_empty_list(api, event):
    response = api().get(comments_url(event("Debugging Clinic")))

    assert response.data == {"comments": [], "count": 0}


def test_comment_is_added_with_its_author(api, event, user):
    target = event("Debugging Clinic")

    response = api("dev").post(
        comments_url(target), {"body": "Can I bring a JavaScript bug?"}, format="json"
    )

    assert response.status_code == 201
    assert response.data["message"] == "Comment added"
    comment = response.data["comment"]
    assert comment["body"] == "Can I bring a JavaScript bug?"
    assert comment["author"] == {
        "id": user("dev").id,
        "name": "Dev Patel",
        "email": "dev@example.com",
        "bio": "",
    }
    assert comment["createdAt"]
    assert api().get(comments_url(target)).data["count"] == 1


def test_comment_requires_a_caller(api, event):
    response = api().post(
        comments_url(event("Debugging Clinic")), {"body": "Hello"}, format="json"
    )

    assert response.status_code == 401


def test_comment_rejects_an_empty_body(api, event):
    response = api("dev").post(
        comments_url(event("Debugging Clinic")), {"body": "   "}, format="json"
    )

    assert response.status_code == 400
    assert "body" in response.data["errors"]


def test_comments_on_a_missing_event_are_404(api):
    response = api().get("/api/events/999999/comments/")

    assert response.status_code == 404
    assert response.data == {"error": "Event not found"}
