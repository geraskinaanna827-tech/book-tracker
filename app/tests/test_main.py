"""Тесты для Book Tracker API"""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_root():
    """Тест корневого эндпоинта"""
    response = client.get("/")
    assert response.status_code == 200

def test_register():
    """Тест регистрации пользователя"""
    response = client.post("/register", json={
        "username": "testuser",
        "password": "testpass123"
    })
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"

def test_duplicate_register():
    """Тест на повторную регистрацию"""
    client.post("/register", json={"username": "testuser2", "password": "pass"})
    response = client.post("/register", json={"username": "testuser2", "password": "pass"})
    assert response.status_code == 400

def test_login():
    """Тест входа в систему"""
    client.post("/register", json={"username": "loginuser", "password": "loginpass"})
    response = client.post("/token", data={
        "username": "loginuser",
        "password": "loginpass"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()