def test_categories_count_published_events(api):
    response = api().get("/api/categories/")

    assert response.status_code == 200
    # Tech has three seeded events, but one of them is unpublished.
    assert response.data == {
        "categories": [
            {"name": "Tech", "count": 2},
            {"name": "Music", "count": 1},
            {"name": "Sports", "count": 1},
            {"name": "Food", "count": 1},
            {"name": "Art", "count": 1},
        ]
    }


def test_categories_with_no_events_are_listed_with_zero(api, event):
    event("Sketching in the Park").delete()

    response = api().get("/api/categories/")

    counts = {c["name"]: c["count"] for c in response.data["categories"]}
    assert counts["Art"] == 0
    assert list(counts) == ["Tech", "Music", "Sports", "Food", "Art"]
