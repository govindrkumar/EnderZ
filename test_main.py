from fastapi.testclient import TestClient
from main import app
import pytest

client = TestClient(app)

@pytest.mark.parametrize("route", ["/", "/login", "/signup"])
def test_read_main(route):
    response = client.get(route)
    assert response.status_code == 200