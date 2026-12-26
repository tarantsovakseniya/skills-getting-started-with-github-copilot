from src.app import activities


def test_unregister_removes_only_the_requested_participant(client):
    # Arrange
    email = "first@example.com"
    activities["Test Club"]["participants"].append("second@example.com")

    # Act
    response = client.delete("/activities/Test%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from Test Club"}
    assert client.get("/activities").json()["Test Club"]["participants"] == ["second@example.com"]


def test_unregister_rejects_missing_participant(client):
    # Act
    response = client.delete(
        "/activities/Test%20Club/signup", params={"email": "missing@example.com"}
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
    assert activities["Test Club"]["participants"] == ["first@example.com"]


def test_unregister_rejects_missing_activity(client):
    # Act
    response = client.delete("/activities/Missing/signup", params={"email": "first@example.com"})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
    assert activities["Test Club"]["participants"] == ["first@example.com"]
