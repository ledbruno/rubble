def test_create_user(client):
    response = client.post(
        "/api/v1/users/",
        json={
            "email": "test@example.com",
            "full_name": "Test User",
            "password": "testpass123",
            "organization_id": 1,
            "role_names": ["REPORTER"]
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["full_name"] == "Test User"
    assert data["organization_id"] == 1


def test_create_user_with_admin_role(client):
    response = client.post(
        "/api/v1/users/",
        json={
            "email": "admin@example.com",
            "full_name": "Admin User",
            "password": "adminpass123",
            "organization_id": 1,
            "role_names": ["ADMIN"]
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "admin@example.com"
    assert data["organization_id"] == 1


def test_list_users(client):
    response = client.get("/api/v1/users/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
