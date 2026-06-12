from fastapi.testclient import TestClient
from src.app import app

client = TestClient(app)


def test_get_activities_returns_list_of_activities():
    # Arrange
    expected_activities = {"Chess Club", "Programming Class", "Gym Class"}

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    activities = response.json()
    assert expected_activities.issubset(set(activities.keys()))


def test_signup_adds_participant_to_activity():
    # Arrange
    activity_name = "Chess Club"
    email = "alex@mergington.edu"

    # Act
    signup_response = client.post(f"/activities/{activity_name}/signup", params={"email": email})

    # Assert
    assert signup_response.status_code == 200
    assert signup_response.json()["message"] == f"Signed up {email} for {activity_name}"

    activity_response = client.get("/activities")
    assert activity_response.status_code == 200
    assert email in activity_response.json()[activity_name]["participants"]


def test_signup_rejects_duplicate_registration():
    # Arrange
    activity_name = "Programming Class"
    email = "emma@mergington.edu"

    # Act
    duplicate_response = client.post(f"/activities/{activity_name}/signup", params={"email": email})

    # Assert
    assert duplicate_response.status_code == 400
    assert duplicate_response.json()["detail"] == "Student already signed up"


def test_unregister_removes_participant_from_activity():
    # Arrange
    activity_name = "Gym Class"
    email = "olivia@mergington.edu"

    # Act
    unregister_response = client.delete(
        f"/activities/{activity_name}/participants", params={"email": email}
    )

    # Assert
    assert unregister_response.status_code == 200
    assert unregister_response.json()["message"] == f"Unregistered {email} from {activity_name}"

    activity_response = client.get("/activities")
    assert activity_response.status_code == 200
    assert email not in activity_response.json()[activity_name]["participants"]


def test_signup_returns_404_for_unknown_activity():
    # Arrange
    activity_name = "Nonexistent Activity"
    email = "user@mergington.edu"

    # Act
    response = client.post(f"/activities/{activity_name}/signup", params={"email": email})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_returns_404_for_unknown_activity():
    # Arrange
    activity_name = "Nonexistent Activity"
    email = "user@mergington.edu"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/participants", params={"email": email}
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
