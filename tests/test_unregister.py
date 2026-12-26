import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.activities = patch.dict(activities, {
            "Test Club": {
                "description": "A test activity",
                "schedule": "Fridays",
                "max_participants": 2,
                "participants": ["first@example.com", "second@example.com"],
            }
        }, clear=True)
        self.activities.start()
        self.addCleanup(self.activities.stop)
        self.client = TestClient(app)

    def test_unregister_removes_only_the_requested_participant(self):
        response = self.client.delete(
            "/activities/Test%20Club/signup", params={"email": "first@example.com"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self.client.get("/activities").json()["Test Club"]["participants"],
            ["second@example.com"],
        )

    def test_unregister_missing_participant_or_activity(self):
        missing_participant = self.client.delete(
            "/activities/Test%20Club/signup", params={"email": "missing@example.com"}
        )
        missing_activity = self.client.delete(
            "/activities/Missing/signup", params={"email": "first@example.com"}
        )

        self.assertEqual(missing_participant.status_code, 404)
        self.assertEqual(missing_activity.status_code, 404)
        self.assertEqual(len(activities["Test Club"]["participants"]), 2)


if __name__ == "__main__":
    unittest.main()
