import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.database import Base, engine, get_db
from app.models.organization import Organization
from app.models.role import Role
from app.models.user import User
from app.core.security import get_password_hash
from sqlalchemy.orm import sessionmaker

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture
def db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def organization(db):
    org = Organization(name="Test Organization", slug="test-org")
    db.add(org)
    db.commit()
    
    for role_name in ["REPORTER", "ADMIN", "PARTICIPANT"]:
        role = Role(name=role_name, organization_id=org.id)
        db.add(role)
    
    db.commit()
    return org


@pytest.fixture
def user(db, organization):
    reporter_role = db.query(Role).filter(Role.name == "REPORTER", Role.organization_id == organization.id).first()
    user = User(
        email="test@example.com",
        full_name="Test User",
        hashed_password=get_password_hash("testpass123"),
        organization_id=organization.id,
        is_active=True
    )
    user.roles.append(reporter_role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def auth_headers(client, user):
    response = client.post(
        "/api/v1/users/login",
        json={"email": "test@example.com", "password": "testpass123"}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def cross_org_organization(db):
    org = Organization(name="Cross Org", slug="cross-org")
    db.add(org)
    db.commit()
    
    for role_name in ["REPORTER", "ADMIN", "PARTICIPANT"]:
        role = Role(name=role_name, organization_id=org.id)
        db.add(role)
    
    db.commit()
    return org


@pytest.fixture
def cross_org_user(db, cross_org_organization):
    reporter_role = db.query(Role).filter(Role.name == "REPORTER", Role.organization_id == cross_org_organization.id).first()
    user = User(
        email="cross@example.com",
        full_name="Cross Org User",
        hashed_password=get_password_hash("testpass123"),
        organization_id=cross_org_organization.id,
        is_active=True
    )
    user.roles.append(reporter_role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def cross_org_user_headers(client, cross_org_user):
    response = client.post(
        "/api/v1/users/login",
        json={"email": "cross@example.com", "password": "testpass123"}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
