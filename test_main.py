from fastapi.testclient import TestClient
from main import app
import pytest

client = TestClient(app)

@pytest.mark.parametrize("route", ["/", "/login", "/signup"])
def test_read_main(route):
    response = client.get(route)
    assert response.status_code == 200

def test_user_login():
    response = client.post(
        "/login_account", 
        data ={
            "user" : "applepapa", 
            "password" :"12345"
        },
        follow_redirects = False
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/analyse"