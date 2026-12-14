import pytest
import sys
from pathlib import Path

# Add src directory to path so we can import app
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


class TestGetActivities:
    """Tests for GET /activities endpoint"""

    def test_get_activities_returns_200(self):
        """Arrange: Setup is done by fixture
        Act: Send GET request to activities endpoint
        Assert: Response status is 200"""
        response = client.get("/activities")
        assert response.status_code == 200

    def test_get_activities_returns_dict(self):
        """Arrange: Setup is done by fixture
        Act: Get activities
        Assert: Response is a dictionary"""
        response = client.get("/activities")
        assert isinstance(response.json(), dict)

    def test_get_activities_contains_required_activities(self):
        """Arrange: Setup is done by fixture
        Act: Get activities
        Assert: Response contains all expected activities"""
        response = client.get("/activities")
        activities = response.json()
        assert "Chess Club" in activities
        assert "Programming Class" in activities
        assert "Gym Class" in activities

    def test_activity_has_required_fields(self):
        """Arrange: Setup is done by fixture
        Act: Get activities
        Assert: Each activity has required fields"""
        response = client.get("/activities")
        activities = response.json()
        chess_club = activities["Chess Club"]
        assert "description" in chess_club
        assert "schedule" in chess_club
        assert "max_participants" in chess_club
        assert "participants" in chess_club


class TestSignupForActivity:
    """Tests for POST /activities/{activity_name}/signup endpoint"""

    def test_signup_returns_200(self):
        """Arrange: Setup is done by fixture
        Act: Sign up for an activity
        Assert: Response status is 200"""
        response = client.post(
            "/activities/Basketball%20Team/signup?email=test@mergington.edu"
        )
        assert response.status_code == 200

    def test_signup_returns_success_message(self):
        """Arrange: Setup is done by fixture
        Act: Sign up for an activity
        Assert: Response contains success message"""
        response = client.post(
            "/activities/Basketball%20Team/signup?email=student1@mergington.edu"
        )
        assert "Signed up" in response.json()["message"]
        assert "Basketball Team" in response.json()["message"]

    def test_signup_to_nonexistent_activity_returns_404(self):
        """Arrange: Setup is done by fixture
        Act: Sign up for non-existent activity
        Assert: Response status is 404"""
        response = client.post(
            "/activities/Nonexistent%20Activity/signup?email=test@mergington.edu"
        )
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]

    def test_signup_duplicate_registration_returns_400(self):
        """Arrange: Setup is done by fixture
        Act: Sign up for activity twice with same email
        Assert: Second signup returns 400"""
        # First signup should succeed
        response1 = client.post(
            "/activities/Swimming%20Club/signup?email=duplicate@mergington.edu"
        )
        assert response1.status_code == 200

        # Second signup with same email should fail
        response2 = client.post(
            "/activities/Swimming%20Club/signup?email=duplicate@mergington.edu"
        )
        assert response2.status_code == 400
        assert "already signed up" in response2.json()["detail"]

    def test_signup_adds_participant_to_activity(self):
        """Arrange: Setup is done by fixture
        Act: Sign up for activity
        Assert: Participant is added to activity"""
        email = "verify@mergington.edu"
        response = client.post(f"/activities/Art%20Studio/signup?email={email}")
        assert response.status_code == 200

        # Verify participant was added
        activities = client.get("/activities").json()
        assert email in activities["Art Studio"]["participants"]


class TestUnregisterFromActivity:
    """Tests for DELETE /activities/{activity_name}/unregister endpoint"""

    def test_unregister_returns_200(self):
        """Arrange: Sign up for activity first
        Act: Unregister from activity
        Assert: Response status is 200"""
        email = "unreg@mergington.edu"
        client.post(f"/activities/Drama%20Club/signup?email={email}")

        response = client.delete(
            f"/activities/Drama%20Club/unregister?email={email}"
        )
        assert response.status_code == 200

    def test_unregister_returns_success_message(self):
        """Arrange: Sign up for activity first
        Act: Unregister from activity
        Assert: Response contains success message"""
        email = "unreg2@mergington.edu"
        client.post(f"/activities/Debate%20Team/signup?email={email}")

        response = client.delete(
            f"/activities/Debate%20Team/unregister?email={email}"
        )
        assert "Unregistered" in response.json()["message"]

    def test_unregister_nonexistent_activity_returns_404(self):
        """Arrange: Setup is done by fixture
        Act: Unregister from non-existent activity
        Assert: Response status is 404"""
        response = client.delete(
            "/activities/Nonexistent%20Activity/unregister?email=test@mergington.edu"
        )
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]

    def test_unregister_not_registered_returns_400(self):
        """Arrange: Setup is done by fixture
        Act: Try to unregister student who is not registered
        Assert: Response status is 400"""
        response = client.delete(
            "/activities/Science%20Club/unregister?email=notregistered@mergington.edu"
        )
        assert response.status_code == 400
        assert "not registered" in response.json()["detail"]

    def test_unregister_removes_participant_from_activity(self):
        """Arrange: Sign up for activity first
        Act: Unregister from activity
        Assert: Participant is removed from activity"""
        email = "verify_remove@mergington.edu"
        client.post(f"/activities/Science%20Club/signup?email={email}")

        response = client.delete(
            f"/activities/Science%20Club/unregister?email={email}"
        )
        assert response.status_code == 200

        # Verify participant was removed
        activities = client.get("/activities").json()
        assert email not in activities["Science Club"]["participants"]


class TestRootEndpoint:
    """Tests for GET / endpoint"""

    def test_root_returns_redirect(self):
        """Arrange: Setup is done by fixture
        Act: Send GET request to root endpoint
        Assert: Response redirects to static/index.html"""
        response = client.get("/", follow_redirects=False)
        assert response.status_code == 307
        assert "/static/index.html" in response.headers["location"]
