from src.app import activities


def test_root_redirects_to_the_activity_page(client):
    # Act
    response = client.get("/", follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_list_activities_returns_activity_details(client):
    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "Test Club": {
            "description": "A test activity",
            "schedule": "Fridays",
            "max_participants": 2,
            "participants": ["first@example.com"],
        }
    }


def test_signup_adds_participant(client):
    # Arrange
    email = "second@example.com"

    # Act
    response = client.post("/activities/Test%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Test Club"}
    assert client.get("/activities").json()["Test Club"]["participants"] == [
        "first@example.com", email
    ]


def test_signup_rejects_duplicate_participant(client):
    # Arrange
    email = "first@example.com"

    # Act
    response = client.post("/activities/Test%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert activities["Test Club"]["participants"] == [email]


def test_signup_rejects_full_activity(client):
    # Arrange
    activities["Test Club"]["participants"].append("second@example.com")

    # Act
    response = client.post(
        "/activities/Test%20Club/signup", params={"email": "third@example.com"}
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Activity is full"
    assert activities["Test Club"]["participants"] == [
        "first@example.com", "second@example.com"
    ]


def test_signup_rejects_unknown_activity(client):
    # Act
    response = client.post("/activities/Missing/signup", params={"email": "second@example.com"})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
    assert activities["Test Club"]["participants"] == ["first@example.com"]
    assert "Missing" not in activities


def test_signup_requires_email(client):
    # Act
    response = client.post("/activities/Test%20Club/signup")

    # Assert
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "email"]
    assert activities["Test Club"]["participants"] == ["first@example.com"]
