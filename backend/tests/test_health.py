"""First example test (Claude-written per working-mode rule 3).

Pattern to reuse for your own tests:
  1. Arrange: build a TestClient around the app.
  2. Act: call the endpoint.
  3. Assert: check status code AND body.
"""

from fastapi.testclient import TestClient

from scheduler.main import app

client = TestClient(app)


def test_health_returns_ok() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
