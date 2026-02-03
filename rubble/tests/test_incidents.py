def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Rubble - Incident Response Management API"}


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_create_incident(client, auth_headers):
    response = client.post(
        "/api/v1/incidents/",
        json={
            "title": "Test Incident",
            "description": "Test description",
            "severity": "high",
            "visibility": "ORGANIZATION"
        },
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Incident"
    assert data["severity"] == "high"
    assert data["visibility"] == "ORGANIZATION"


def test_list_incidents(client, auth_headers):
    response = client.get("/api/v1/incidents/", headers=auth_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_duplicate_incident(client, auth_headers):
    response1 = client.post(
        "/api/v1/incidents/",
        json={
            "title": "Duplicate Incident",
            "description": "Test description",
            "severity": "high",
            "visibility": "ORGANIZATION"
        },
        headers=auth_headers
    )
    assert response1.status_code == 200
    data1 = response1.json()
    assert data1["title"] == "Duplicate Incident"

    response2 = client.post(
        "/api/v1/incidents/",
        json={
            "title": "Duplicate Incident",
            "description": "Test description",
            "severity": "high",
            "visibility": "ORGANIZATION"
        },
        headers=auth_headers
    )
    assert response2.status_code == 200
    data2 = response2.json()
    assert data2["title"] == "Duplicate Incident"

    assert data1["id"] != data2["id"]


def test_cross_organization_access(client, auth_headers, cross_org_user_headers):
    response = client.post(
        "/api/v1/incidents/",
        json={
            "title": "Organization A Incident",
            "description": "Test description",
            "severity": "high",
            "visibility": "ORGANIZATION"
        },
        headers=auth_headers
    )
    assert response.status_code == 200
    incident_id = response.json()["id"]
    
    response = client.get(f"/api/v1/incidents/{incident_id}", headers=cross_org_user_headers)
    assert response.status_code == 404
