
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db


# Create an in-memory SQLite database for testing
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


# Override the database dependency
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():
    Base.metadata.create_all(bind=test_engine)

    original_overrides = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(original_overrides)

        Base.metadata.drop_all(bind=test_engine)

# Provide a database session for tests
@pytest.fixture
def db_session(client):
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

# Provide an authenticated client for protected endpoints
@pytest.fixture
def authenticated_client(client):
    # Register a test user
    register_response = client.post(
        "/register",
        json={
            "username": "testuser",
            "password": "secret123"
        }
    )
    assert register_response.status_code == 201

    # Authenticate the user and obtain an access token
    response = client.post(
        "/token",
        data={
            "username": "testuser",
            "password": "secret123"
        }
    )
    assert response.status_code == 200

    token = response.json()["access_token"]

    # Add the JWT token to the client's default headers
    client.headers.update({
        "Authorization": f"Bearer {token}"
    })

    return client

@pytest.fixture
def second_user_token(authenticated_client):
    # Register a second test user
    register_response = authenticated_client.post(
        "/register",
        json={
            "username": "seconduser",
            "password": "secret456"
        }
    )
    assert register_response.status_code == 201

    # Authenticate the second user
    login_response = authenticated_client.post(
        "/token",
        data={
            "username": "seconduser",
            "password": "secret456"
        }
    )
    assert login_response.status_code == 200

    return f"Bearer {login_response.json()['access_token']}"