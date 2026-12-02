def test_login_returns_the_user(api, user):
    response = api().post(
        "/api/auth/login/",
        {"email": "ava@example.com", "password": "password123"},
        format="json",
    )

    assert response.status_code == 200
    assert response.data["message"] == "Login successful"
    assert response.data["user"] == {
        "id": user("ava").id,
        "name": "Ava Lin",
        "email": "ava@example.com",
        "bio": "Runs a weekend coding club.",
    }


def test_login_ignores_email_case(api):
    response = api().post(
        "/api/auth/login/",
        {"email": "Ava@Example.com", "password": "password123"},
        format="json",
    )

    assert response.status_code == 200
    assert response.data["user"]["email"] == "ava@example.com"


def test_login_rejects_a_wrong_password(api):
    response = api().post(
        "/api/auth/login/",
        {"email": "ava@example.com", "password": "not-the-password"},
        format="json",
    )

    assert response.status_code == 401
    assert response.data == {"error": "Invalid email or password"}


def test_login_rejects_an_unknown_email(api):
    response = api().post(
        "/api/auth/login/",
        {"email": "nobody@example.com", "password": "password123"},
        format="json",
    )

    assert response.status_code == 401
    assert response.data == {"error": "Invalid email or password"}


def test_login_requires_both_fields(api):
    response = api().post(
        "/api/auth/login/", {"email": "ava@example.com"}, format="json"
    )

    assert response.status_code == 400
    assert response.data == {"error": "Email and password are required"}
