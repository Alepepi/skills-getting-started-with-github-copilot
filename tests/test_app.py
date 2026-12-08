from src.app import activities


def test_root_redirects_to_ui(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_participants(client):
    response = client.get("/activities")

    assert response.status_code == 200
    data = response.json()
    assert data["Chess Club"]["participants"] == [
        "michael@mergington.edu",
        "daniel@mergington.edu",
    ]


def test_signup_adds_student(client):
    email = "new.student@mergington.edu"

    response = client.post("/activities/Chess Club/signup", params={"email": email})

    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Chess Club"}
    assert email in activities["Chess Club"]["participants"]


def test_signup_unknown_activity_returns_404(client):
    response = client.post(
        "/activities/Unknown/signup", params={"email": "new.student@mergington.edu"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_signup_duplicate_student_returns_400(client):
    response = client.post(
        "/activities/Chess Club/signup", params={"email": "michael@mergington.edu"}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert activities["Chess Club"]["participants"].count("michael@mergington.edu") == 1


def test_signup_full_activity_returns_400(client):
    activities["Chess Club"]["max_participants"] = 2

    response = client.post(
        "/activities/Chess Club/signup", params={"email": "new.student@mergington.edu"}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Activity is full"


def test_signup_invalid_email_returns_400(client):
    response = client.post("/activities/Chess Club/signup", params={"email": "not-an-email"})

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid email address"


def test_signup_checks_capacity_before_email_format(client):
    # Current validation order: a full activity reports "full" even for a malformed email
    activities["Chess Club"]["max_participants"] = 2

    response = client.post("/activities/Chess Club/signup", params={"email": "not-an-email"})

    assert response.status_code == 400
    assert response.json()["detail"] == "Activity is full"


def test_unregister_removes_student(client):
    response = client.delete(
        "/activities/Chess Club/participants", params={"email": "michael@mergington.edu"}
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Unregistered michael@mergington.edu from Chess Club"
    }
    assert "michael@mergington.edu" not in activities["Chess Club"]["participants"]


def test_unregister_student_not_signed_up_returns_404(client):
    response = client.delete(
        "/activities/Chess Club/participants", params={"email": "nobody@mergington.edu"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"


def test_unregister_unknown_activity_returns_404(client):
    response = client.delete(
        "/activities/Unknown/participants", params={"email": "michael@mergington.edu"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
