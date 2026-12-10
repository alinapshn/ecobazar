def user_data():
    return {
        "email": "test@test.com",
        "password": "test123456"
    }

def test_user_registration(client):
    response = client.post("/auth/register", json=user_data())
    data = response.json()
    assert response.status_code == 201
    assert data["email"] == "test@test.com"
    assert "password" not in data
    assert "hashed_password" not in data

def test_user_registration_with_same_email_returns_409(client):
    data = user_data()
    client.post("/auth/register", json=data)
    data["email"] = "Test@Test.com"
    response = client.post("/auth/register", json=data)
    assert response.status_code == 409
    assert response.json()["detail"] == "user with this email already exists"

def test_user_registration_wrong_email_returns_422(client):
    data = user_data()
    data["email"] = "bad"
    response = client.post("/auth/register", json=data)
    assert response.status_code == 422

def test_user_registration_short_password_returns_422(client):
    data = user_data()
    data["password"] = "1"
    response = client.post("/auth/register", json=data)
    assert response.status_code == 422

def test_user_registration_long_bytes_password_returns_422(client):
    data = user_data()
    data["password"] = "я" * 37
    response = client.post("/auth/register", json=data)
    assert response.status_code == 422

