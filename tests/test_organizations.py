def test_create_organization(client):
    response = client.post(
        "/api/v1/organizations/",
        json={"name": "New Organization", "slug": "new-org"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "New Organization"
    assert data["slug"] == "new-org"


def test_create_organization_auto_slug(client):
    response = client.post(
        "/api/v1/organizations/",
        json={"name": "Test Auto Org"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test Auto Org"
    assert data["slug"] == "test-auto-org"


def test_create_duplicate_organization(client):
    response1 = client.post(
        "/api/v1/organizations/",
        json={"name": "Duplicate Org", "slug": "duplicate-org"}
    )
    assert response1.status_code == 200

    response2 = client.post(
        "/api/v1/organizations/",
        json={"name": "Another Org", "slug": "duplicate-org"}
    )
    assert response2.status_code == 400


def test_list_organizations(client):
    client.post(
        "/api/v1/organizations/",
        json={"name": "Org 1", "slug": "org-1"}
    )
    client.post(
        "/api/v1/organizations/",
        json={"name": "Org 2", "slug": "org-2"}
    )
    
    response = client.get("/api/v1/organizations/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2


def test_get_organization(client):
    response = client.post(
        "/api/v1/organizations/",
        json={"name": "Get Org", "slug": "get-org"}
    )
    org_id = response.json()["id"]
    
    response = client.get(f"/api/v1/organizations/{org_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Get Org"
    assert data["id"] == org_id


def test_get_nonexistent_organization(client):
    response = client.get("/api/v1/organizations/99999")
    assert response.status_code == 404
