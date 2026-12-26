from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    test_activities = {
        "Test Club": {
            "description": "A test activity",
            "schedule": "Fridays",
            "max_participants": 2,
            "participants": ["first@example.com"],
        }
    }
    with patch.dict(activities, test_activities, clear=True):
        with TestClient(app) as test_client:
            yield test_client
