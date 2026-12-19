from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_home_page():
    response = client.get("/")

    assert response.status_code == 200
    assert "Каталог мобильных приложений" in response.text

def test_login_page():
    response = client.get("/login")

    assert response.status_code == 200


def test_register_page():
    response = client.get("/register")

    assert response.status_code == 200


def test_admin_access_denied():
    response = client.get("/admin")

    assert response.status_code == 403


def test_applications_api():
    response = client.get("/api/applications")

    assert response.status_code == 200
    assert isinstance(response.json(), list)