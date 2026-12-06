from datetime import timedelta

from app.models import User

from app.security import verify_password, decode_access_token, create_access_token


def test_home(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to TaskFlow API!",
        "status": "online",
    }


def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_get_task_not_found(authenticated_client):
    response = authenticated_client.get("/tasks/999999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


def test_create_task(authenticated_client):
    task_data = {
        "title": "Learn automated testing",
        "description": "Testing POST endpoint with Pytest",
        "completed": False,
    }

    response = authenticated_client.post("/tasks", json=task_data)

    assert response.status_code == 201

    data = response.json()

    assert data["id"] is not None
    assert data["title"] == task_data["title"]
    assert data["description"] == task_data["description"]
    assert data["completed"] is False


def test_get_task(authenticated_client):
    task_data = {
        "title": "Practice GET endpoint",
        "description": "Testing task retrieval",
        "completed": False,
    }

    create_response = authenticated_client.post("/tasks", json=task_data)

    task_id = create_response.json()["id"]

    response = authenticated_client.get(f"/tasks/{task_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == task_id
    assert data["title"] == task_data["title"]
    assert data["description"] == task_data["description"]
    assert data["completed"] is False


def test_update_task(authenticated_client):
    original_task = {
        "title": "Original task",
        "description": "Original description",
        "completed": False,
    }

    create_response = authenticated_client.post("/tasks", json=original_task)
    task_id = create_response.json()["id"]

    updated_task = {
        "title": "Updated task",
        "description": "Updated description",
        "completed": True,
    }

    response = authenticated_client.put(f"/tasks/{task_id}", json=updated_task)

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == task_id
    assert data["title"] == "Updated task"
    assert data["description"] == "Updated description"
    assert data["completed"] is True


def test_partial_update_task(authenticated_client):
    original_task = {
        "title": "Original task",
        "description": "Original description",
        "completed": False,
    }

    create_response = authenticated_client.post("/tasks", json=original_task)
    task_id = create_response.json()["id"]

    update_data = {"completed": True}

    response = authenticated_client.patch(f"/tasks/{task_id}", json=update_data)

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == task_id
    assert data["title"] == original_task["title"]
    assert data["description"] == original_task["description"]
    assert data["completed"] is True


def test_delete_task(authenticated_client):
    task_data = {
        "title": "Task to delete",
        "description": "Testing DELETE endpoint",
        "completed": False,
    }

    create_response = authenticated_client.post("/tasks", json=task_data)
    task_id = create_response.json()["id"]

    response = authenticated_client.delete(f"/tasks/{task_id}")

    assert response.status_code == 200
    assert response.json() == {"message": "Task deleted successfully!"}

    get_response = authenticated_client.get(f"/tasks/{task_id}")

    assert get_response.status_code == 404
    assert get_response.json() == {"detail": "Task not found"}


def test_list_tasks_filter_completed(authenticated_client):
    tasks = [
        {
            "title": "Completed task",
            "description": "This task is completed",
            "completed": True,
        },
        {
            "title": "Pending task",
            "description": "This task is pending",
            "completed": False,
        },
        {
            "title": "Another completed task",
            "description": "This task is also completed",
            "completed": True,
        },
    ]

    for task in tasks:
        authenticated_client.post("/tasks", json=task)

    response = authenticated_client.get("/tasks?completed=true")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2

    for task in data:
        assert task["completed"] is True


def test_list_tasks_limit(authenticated_client):
    for number in range(5):
        task_data = {
            "title": f"Task {number}",
            "description": "Testing pagination limit",
            "completed": False,
        }

        authenticated_client.post("/tasks", json=task_data)

    response = authenticated_client.get("/tasks?limit=3")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 3


def test_create_task_without_title(authenticated_client):
    task_data = {"description": "Testing missing required field", "completed": False}

    response = authenticated_client.post("/tasks", json=task_data)

    assert response.status_code == 422


def test_create_task_without_completed(authenticated_client):
    response = authenticated_client.post(
        "/tasks", json={"title": "Study Python", "description": "Practice FastAPI"}
    )

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == "Study Python"
    assert data["description"] == "Practice FastAPI"
    assert data["completed"] is False


def test_list_tasks_invalid_limit_zero(authenticated_client):
    response = authenticated_client.get("/tasks?limit=0")

    assert response.status_code == 422


def test_list_tasks_invalid_limit_above_maximum(authenticated_client):
    response = authenticated_client.get("/tasks?limit=101")

    assert response.status_code == 422


def test_update_nonexistent_task(authenticated_client):
    task_data = {
        "title": "Updated task",
        "description": "Testing missing task",
        "completed": False,
    }

    response = authenticated_client.put("/tasks/999999", json=task_data)

    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


def test_partial_update_nonexistent_task(authenticated_client):
    update_data = {"completed": True}

    response = authenticated_client.patch("/tasks/999999", json=update_data)

    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


def test_delete_nonexistent_task(authenticated_client):
    response = authenticated_client.delete("/tasks/999999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


def test_get_subtasks(authenticated_client):
    # Create a parent task
    task_response = authenticated_client.post(
        "/tasks",
        json={
            "title": "Learn FastAPI",
            "description": "Parent task",
            "completed": False,
        },
    )

    assert task_response.status_code == 201
    task_id = task_response.json()["id"]

    # Create completed subtask
    authenticated_client.post(
        f"/tasks/{task_id}/subtasks",
        json={"title": "Study SQLAlchemy", "completed": True},
    )

    # Create pending subtask
    authenticated_client.post(
        f"/tasks/{task_id}/subtasks",
        json={"title": "Study Pydantic", "completed": False},
    )

    # Get only completed subtasks
    response = authenticated_client.get(
        f"/tasks/{task_id}/subtasks?completed=true&limit=5"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["title"] == "Study SQLAlchemy"
    assert data[0]["completed"] is True
    assert data[0]["task_id"] == task_id


def test_get_subtasks_with_invalid_task_id(authenticated_client):
    response = authenticated_client.get("/tasks/999999/subtasks")

    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


def test_partial_update_completed_false(authenticated_client):
    # Create a task
    create_response = authenticated_client.post(
        "/tasks",
        json={
            "title": "Study Python",
            "description": "Practice FastAPI",
            "completed": True,
        },
    )

    task_id = create_response.json()["id"]

    # Update completed to False
    response = authenticated_client.patch(
        f"/tasks/{task_id}", json={"completed": False}
    )

    assert response.status_code == 200
    assert response.json()["completed"] is False
    assert response.json()["title"] == "Study Python"


def test_partial_update_description_null(authenticated_client):
    # Create a task
    create_response = authenticated_client.post(
        "/tasks",
        json={
            "title": "Study Python",
            "description": "Practice FastAPI",
            "completed": False,
        },
    )

    task_id = create_response.json()["id"]

    # Update description to None
    response = authenticated_client.patch(
        f"/tasks/{task_id}", json={"description": None}
    )

    assert response.status_code == 200
    assert response.json()["description"] is None
    assert response.json()["title"] == "Study Python"


def test_partial_update_empty_payload(authenticated_client):
    # Create a task
    create_response = authenticated_client.post(
        "/tasks",
        json={
            "title": "Study Python",
            "description": "Practice FastAPI",
            "completed": False,
        },
    )

    task_id = create_response.json()["id"]

    # Try to update with an empty payload
    response = authenticated_client.patch(f"/tasks/{task_id}", json={})

    assert response.status_code == 422
    assert response.json()["detail"] == "At least one field must be provided"


def test_create_task_with_extra_field(authenticated_client):
    response = authenticated_client.post(
        "/tasks",
        json={
            "title": "Study Python",
            "description": "Practice FastAPI",
            "completed": False,
            "admin": True,
        },
    )

    assert response.status_code == 422
    assert "extra_forbidden" in str(response.json())


def test_partial_update_with_extra_field(authenticated_client):
    create_response = authenticated_client.post(
        "/tasks",
        json={
            "title": "Study Python",
            "description": "Practice FastAPI",
            "completed": False,
        },
    )

    task_id = create_response.json()["id"]

    response = authenticated_client.patch(
        f"/tasks/{task_id}", json={"completedd": True}
    )

    assert response.status_code == 422
    assert "extra_forbidden" in str(response.json())


# User registration tests


def test_register_user(client):
    response = client.post(
        "/register", json={"username": "testuser", "password": "secret123"}
    )

    assert response.status_code == 201

    data = response.json()

    assert data["username"] == "testuser"
    assert data["is_active"] is True

    # Password information must not be exposed
    assert "password" not in data
    assert "hashed_password" not in data


def test_register_duplicate_username(client):
    user_data = {"username": "testuser", "password": "secret123"}

    first_response = client.post("/register", json=user_data)
    second_response = client.post("/register", json=user_data)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_register_user_stores_password_hash(authenticated_client, db_session):
    password = "secret123"

    authenticated_client.post(
        "/register", json={"username": "testuser", "password": password}
    )

    user = db_session.query(User).filter(User.username == "testuser").first()

    assert user is not None
    assert user.hashed_password != password
    assert verify_password(password, user.hashed_password)


def test_register_user_with_extra_field(authenticated_client):
    response = authenticated_client.post(
        "/register",
        json={"username": "testuser", "password": "secret123", "is_admin": True},
    )

    assert response.status_code == 422


def test_access_token_without_sub(authenticated_client):
    from app.security import create_access_token

    token = create_access_token(data={})

    response = authenticated_client.get(
        "/users/me", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Could not validate credentials"


def test_access_with_invalid_token(client):
    response = client.get(
        "/users/me", headers={"Authorization": "Bearer invalid.token.here"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Could not validate credentials"


def test_inactive_user_cannot_access_protected_route(client, db_session):
    from app.models import User
    from app.security import create_access_token

    client.post("/register", json={"username": "inactiveuser", "password": "secret123"})

    user = db_session.query(User).filter(User.username == "inactiveuser").first()

    user.is_active = False
    db_session.commit()

    token = create_access_token(data={"sub": str(user.id)})

    response = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 401
    assert response.json()["detail"] == "Could not validate credentials"


def test_inactive_user_cannot_refresh_token(client, db_session):
    client.post(
        "/register", json={"username": "inactive_refresh_user", "password": "secret123"}
    )

    user = (
        db_session.query(User).filter(User.username == "inactive_refresh_user").first()
    )

    user.is_active = False
    db_session.commit()

    refresh_token = create_access_token(
        data={"sub": str(user.id)}, token_type="refresh"
    )

    response = client.post("/refresh", json={"refresh_token": refresh_token})

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid refresh token"


def test_login_with_incorrect_password(client):
    client.post(
        "/register", json={"username": "wrongpassword", "password": "correct123"}
    )

    response = client.post(
        "/token", data={"username": "wrongpassword", "password": "incorrect123"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect username or password"


def test_login_with_nonexistent_user(client):
    response = client.post(
        "/token", data={"username": "unknownuser", "password": "secret123"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect username or password"


def test_get_db_closes_session():
    from unittest.mock import MagicMock, patch
    from app.database import get_db

    mock_db = MagicMock()

    with patch("app.database.SessionLocal", return_value=mock_db):
        db_generator = get_db()

        db = next(db_generator)

        assert db is mock_db

        db_generator.close()

        mock_db.close.assert_called_once()


def test_init_db_creates_tables(capsys):
    from unittest.mock import patch
    import runpy

    with patch("sqlalchemy.schema.MetaData.create_all") as mock_create_all:
        runpy.run_module("app.init_db", run_name="__main__")

        mock_create_all.assert_called_once()

        output = capsys.readouterr()

        assert "Database tables created successfully!" in output.out


def test_users_can_only_list_their_own_tasks(authenticated_client, second_user_token):
    # Save the first user's access token
    first_user_token = authenticated_client.headers["Authorization"]

    # Create a task for the first user
    first_task_response = authenticated_client.post(
        "/tasks",
        json={
            "title": "Study Python",
            "description": "First user's task",
            "completed": False,
        },
    )

    assert first_task_response.status_code == 201
    first_task_id = first_task_response.json()["id"]

    # Switch to the second user's token
    authenticated_client.headers.update({"Authorization": second_user_token})

    # Create a task for the second user
    second_task_response = authenticated_client.post(
        "/tasks",
        json={
            "title": "Study FastAPI",
            "description": "Second user's task",
            "completed": False,
        },
    )

    assert second_task_response.status_code == 201
    second_task_id = second_task_response.json()["id"]

    # Verify the second user only sees their own task
    response = authenticated_client.get("/tasks")

    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 1
    assert tasks[0]["id"] == second_task_id
    assert tasks[0]["id"] != first_task_id

    # Switch back to the first user's token
    authenticated_client.headers.update({"Authorization": first_user_token})

    # Verify the first user only sees their own task
    response = authenticated_client.get("/tasks")

    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 1
    assert tasks[0]["id"] == first_task_id
    assert tasks[0]["id"] != second_task_id


def test_user_cannot_access_another_users_task(authenticated_client, second_user_token):
    # Save the first user's access token
    first_user_token = authenticated_client.headers["Authorization"]

    # Create a task for the first user
    create_response = authenticated_client.post(
        "/tasks",
        json={
            "title": "Private task",
            "description": "This task belongs to the first user",
            "completed": False,
        },
    )

    assert create_response.status_code == 201
    task_id = create_response.json()["id"]

    # Switch to the second user's token
    authenticated_client.headers.update({"Authorization": second_user_token})

    # Try to access the first user's task
    response = authenticated_client.get(f"/tasks/{task_id}")

    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


def test_user_cannot_update_another_users_task(authenticated_client, second_user_token):
    # Save the first user's access token
    first_user_token = authenticated_client.headers["Authorization"]

    # Create a task for the first user
    create_response = authenticated_client.post(
        "/tasks",
        json={
            "title": "Original task",
            "description": "Owned by the first user",
            "completed": False,
        },
    )

    assert create_response.status_code == 201
    task_id = create_response.json()["id"]

    # Switch to the second user's token
    authenticated_client.headers.update({"Authorization": second_user_token})

    # Try to update the first user's task
    response = authenticated_client.put(
        f"/tasks/{task_id}",
        json={
            "title": "Hacked task",
            "description": "Trying to modify another user's task",
            "completed": True,
        },
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}

    # Switch back to the first user's token
    authenticated_client.headers.update({"Authorization": first_user_token})

    # Verify the original task was not modified
    verification_response = authenticated_client.get(f"/tasks/{task_id}")

    assert verification_response.status_code == 200
    assert verification_response.json()["title"] == "Original task"
    assert verification_response.json()["completed"] is False


def test_user_cannot_patch_another_users_task(authenticated_client, second_user_token):
    # Save the first user's access token
    first_user_token = authenticated_client.headers["Authorization"]

    # Create a task for the first user
    create_response = authenticated_client.post(
        "/tasks",
        json={
            "title": "Original task",
            "description": "Owned by the first user",
            "completed": False,
        },
    )

    assert create_response.status_code == 201
    task_id = create_response.json()["id"]

    # Switch to the second user's token
    authenticated_client.headers.update({"Authorization": second_user_token})

    # Try to partially update the first user's task
    response = authenticated_client.patch(f"/tasks/{task_id}", json={"completed": True})

    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}

    # Switch back to the first user's token
    authenticated_client.headers.update({"Authorization": first_user_token})

    # Verify the original task was not modified
    verification_response = authenticated_client.get(f"/tasks/{task_id}")

    assert verification_response.status_code == 200
    assert verification_response.json()["completed"] is False


def test_user_cannot_delete_another_users_task(authenticated_client, second_user_token):
    # Save the first user's access token
    first_user_token = authenticated_client.headers["Authorization"]

    # Create a task for the first user
    create_response = authenticated_client.post(
        "/tasks",
        json={
            "title": "Task to protect",
            "description": "Owned by the first user",
            "completed": False,
        },
    )

    assert create_response.status_code == 201
    task_id = create_response.json()["id"]

    # Switch to the second user's token
    authenticated_client.headers.update({"Authorization": second_user_token})

    # Try to delete the first user's task
    response = authenticated_client.delete(f"/tasks/{task_id}")

    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}

    # Switch back to the first user's token
    authenticated_client.headers.update({"Authorization": first_user_token})

    # Verify the task still exists
    verification_response = authenticated_client.get(f"/tasks/{task_id}")

    assert verification_response.status_code == 200
    assert verification_response.json()["title"] == "Task to protect"


def test_create_task_rejects_user_id_from_request(authenticated_client):
    response = authenticated_client.post(
        "/tasks",
        json={
            "title": "Study Python",
            "description": "Practice FastAPI",
            "completed": False,
            "user_id": 999999,
        },
    )

    assert response.status_code == 422
    assert "extra_forbidden" in str(response.json())

    tasks_response = authenticated_client.get("/tasks")
    assert tasks_response.status_code == 200
    assert tasks_response.json() == []


def test_refresh_token_cannot_access_protected_endpoint(authenticated_client):
    login_response = authenticated_client.post(
        "/token", data={"username": "testuser", "password": "secret123"}
    )

    assert login_response.status_code == 200

    refresh_token = login_response.json()["refresh_token"]

    authenticated_client.headers.update({"Authorization": f"Bearer {refresh_token}"})

    response = authenticated_client.get("/tasks")

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid token type"


def test_refresh_token_generates_new_access_token(authenticated_client):
    login_response = authenticated_client.post(
        "/token", data={"username": "testuser", "password": "secret123"}
    )

    refresh_token = login_response.json()["refresh_token"]

    response = authenticated_client.post(
        "/refresh", json={"refresh_token": refresh_token}
    )

    assert response.status_code == 200

    response_data = response.json()

    assert "access_token" in response_data
    assert response_data["token_type"] == "bearer"

    new_access_token = response_data["access_token"]

    payload = decode_access_token(new_access_token)

    assert payload["type"] == "access"
    assert payload["sub"] == "1"


def test_access_token_cannot_be_used_to_refresh(authenticated_client):
    login_response = authenticated_client.post(
        "/token", data={"username": "testuser", "password": "secret123"}
    )

    access_token = login_response.json()["access_token"]

    response = authenticated_client.post(
        "/refresh", json={"refresh_token": access_token}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid token type"


def test_refresh_rejects_invalid_token(authenticated_client):
    response = authenticated_client.post(
        "/refresh", json={"refresh_token": "invalid.token.value"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid refresh token"


def test_refresh_rejects_expired_token(authenticated_client):
    expired_token = create_access_token(
        data={"sub": "1"}, expires_delta=timedelta(seconds=-1), token_type="refresh"
    )

    response = authenticated_client.post(
        "/refresh", json={"refresh_token": expired_token}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid refresh token"


def test_create_subtask(authenticated_client):
    # Create a parent task
    task_response = authenticated_client.post(
        "/tasks",
        json={
            "title": "Learn FastAPI",
            "description": "Parent task",
            "completed": False,
        },
    )

    assert task_response.status_code == 201
    task_id = task_response.json()["id"]

    # Create a subtask
    subtask_response = authenticated_client.post(
        f"/tasks/{task_id}/subtasks",
        json={
            "title": "Study SQLAlchemy",
            "description": "Learn database relationships",
            "completed": False,
        },
    )

    assert subtask_response.status_code == 201

    data = subtask_response.json()

    assert data["id"] is not None
    assert data["title"] == "Study SQLAlchemy"
    assert data["description"] == "Learn database relationships"
    assert data["completed"] is False
    assert data["task_id"] == task_id


def test_create_subtask_with_invalid_task_id(authenticated_client):
    response = authenticated_client.post(
        "/tasks/999999/subtasks",
        json={
            "title": "Invalid subtask",
            "description": "This task does not exist",
            "completed": False,
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_user_cannot_create_subtask_for_another_users_task(
    authenticated_client, second_user_token
):
    # Save the first user's access token
    first_user_token = authenticated_client.headers["Authorization"]

    # Create a task for the first user
    task_response = authenticated_client.post(
        "/tasks",
        json={
            "title": "Private task",
            "description": "Owned by the first user",
            "completed": False,
        },
    )

    assert task_response.status_code == 201
    task_id = task_response.json()["id"]

    # Switch to the second user's token
    authenticated_client.headers.update({"Authorization": second_user_token})

    # Try to create a subtask inside the first user's task
    response = authenticated_client.post(
        f"/tasks/{task_id}/subtasks",
        json={
            "title": "Unauthorized subtask",
            "description": "Should not be created",
            "completed": False,
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_get_specific_subtask(authenticated_client):
    # Create a parent task
    task_response = authenticated_client.post(
        "/tasks",
        json={
            "title": "Learn FastAPI",
            "description": "Parent task",
            "completed": False,
        },
    )

    assert task_response.status_code == 201
    task_id = task_response.json()["id"]

    # Create a subtask
    subtask_response = authenticated_client.post(
        f"/tasks/{task_id}/subtasks",
        json={
            "title": "Study SQLAlchemy",
            "description": "Learn relationships",
            "completed": False,
        },
    )

    assert subtask_response.status_code == 201
    subtask_id = subtask_response.json()["id"]

    # Retrieve the specific subtask
    response = authenticated_client.get(f"/tasks/{task_id}/subtasks/{subtask_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == subtask_id
    assert data["title"] == "Study SQLAlchemy"
    assert data["description"] == "Learn relationships"
    assert data["completed"] is False
    assert data["task_id"] == task_id


def test_user_cannot_get_subtask_from_another_task(authenticated_client):
    # Create the first task
    first_task_response = authenticated_client.post(
        "/tasks", json={"title": "First task", "completed": False}
    )

    first_task_id = first_task_response.json()["id"]

    # Create a subtask inside the first task
    subtask_response = authenticated_client.post(
        f"/tasks/{first_task_id}/subtasks",
        json={"title": "Private subtask", "completed": False},
    )

    subtask_id = subtask_response.json()["id"]

    # Create a second task
    second_task_response = authenticated_client.post(
        "/tasks", json={"title": "Second task", "completed": False}
    )

    second_task_id = second_task_response.json()["id"]

    # Try to access the first task's subtask through the second task
    response = authenticated_client.get(
        f"/tasks/{second_task_id}/subtasks/{subtask_id}"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Subtask not found"


def test_update_subtask(authenticated_client):
    # Create a parent task
    task_response = authenticated_client.post(
        "/tasks", json={"title": "Learn FastAPI", "completed": False}
    )

    task_id = task_response.json()["id"]

    # Create a subtask
    subtask_response = authenticated_client.post(
        f"/tasks/{task_id}/subtasks",
        json={
            "title": "Study SQLAlchemy",
            "description": "Initial description",
            "completed": False,
        },
    )

    subtask_id = subtask_response.json()["id"]

    # Update only the subtask status
    response = authenticated_client.patch(
        f"/tasks/{task_id}/subtasks/{subtask_id}", json={"completed": True}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == subtask_id
    assert data["title"] == "Study SQLAlchemy"
    assert data["description"] == "Initial description"
    assert data["completed"] is True
    assert data["task_id"] == task_id


def test_update_subtask_completed_to_false(authenticated_client):
    # Create a parent task
    task_response = authenticated_client.post("/tasks", json={"title": "Learn FastAPI"})

    task_id = task_response.json()["id"]

    # Create a completed subtask
    subtask_response = authenticated_client.post(
        f"/tasks/{task_id}/subtasks",
        json={"title": "Study SQLAlchemy", "completed": True},
    )

    subtask_id = subtask_response.json()["id"]

    # Update completed from True to False
    response = authenticated_client.patch(
        f"/tasks/{task_id}/subtasks/{subtask_id}", json={"completed": False}
    )

    assert response.status_code == 200
    assert response.json()["completed"] is False
    assert response.json()["title"] == "Study SQLAlchemy"


def test_user_cannot_update_another_users_subtask(
    authenticated_client, second_user_token
):
    # Create a task for the first user
    task_response = authenticated_client.post("/tasks", json={"title": "Private task"})

    task_id = task_response.json()["id"]

    # Create a subtask for the first user
    subtask_response = authenticated_client.post(
        f"/tasks/{task_id}/subtasks",
        json={"title": "Private subtask", "completed": False},
    )

    subtask_id = subtask_response.json()["id"]

    # Switch to the second user's token
    authenticated_client.headers.update({"Authorization": second_user_token})

    # Try to update the first user's subtask
    response = authenticated_client.patch(
        f"/tasks/{task_id}/subtasks/{subtask_id}", json={"completed": True}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_delete_subtask(authenticated_client):
    # Create a parent task
    task_response = authenticated_client.post("/tasks", json={"title": "Learn FastAPI"})

    task_id = task_response.json()["id"]

    # Create a subtask
    subtask_response = authenticated_client.post(
        f"/tasks/{task_id}/subtasks",
        json={"title": "Study SQLAlchemy", "completed": False},
    )

    subtask_id = subtask_response.json()["id"]

    # Delete the subtask
    response = authenticated_client.delete(f"/tasks/{task_id}/subtasks/{subtask_id}")

    assert response.status_code == 204
    assert response.content == b""

    # Verify that the subtask no longer exists
    get_response = authenticated_client.get(f"/tasks/{task_id}/subtasks/{subtask_id}")

    assert get_response.status_code == 404
    assert get_response.json()["detail"] == "Subtask not found"


def test_user_cannot_delete_another_users_subtask(
    authenticated_client, second_user_token
):
    # Create a task for the first user
    task_response = authenticated_client.post("/tasks", json={"title": "Private task"})

    task_id = task_response.json()["id"]

    # Create a subtask for the first user
    subtask_response = authenticated_client.post(
        f"/tasks/{task_id}/subtasks",
        json={"title": "Private subtask", "completed": False},
    )

    subtask_id = subtask_response.json()["id"]

    # Switch to the second user's token
    authenticated_client.headers.update({"Authorization": second_user_token})

    # Try to delete the first user's subtask
    response = authenticated_client.delete(f"/tasks/{task_id}/subtasks/{subtask_id}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


def test_deleting_task_also_deletes_subtasks(authenticated_client):
    # Create a parent task
    task_response = authenticated_client.post("/tasks", json={"title": "Learn FastAPI"})

    task_id = task_response.json()["id"]

    # Create a subtask
    subtask_response = authenticated_client.post(
        f"/tasks/{task_id}/subtasks",
        json={"title": "Study SQLAlchemy", "completed": False},
    )

    subtask_id = subtask_response.json()["id"]

    # Delete the parent task
    delete_response = authenticated_client.delete(f"/tasks/{task_id}")

    assert delete_response.status_code == 200
    assert delete_response.json() == {"message": "Task deleted successfully!"}

    # Verify that the subtask was also deleted
    get_response = authenticated_client.get(f"/tasks/{task_id}/subtasks/{subtask_id}")

    assert get_response.status_code == 404
    assert get_response.json()["detail"] == "Task not found"


def test_update_subtask_not_found(authenticated_client):
    # Create a parent task
    task_response = authenticated_client.post(
        "/tasks",
        json={"title": "Learn FastAPI"},
    )
    task_id = task_response.json()["id"]

    # Try to update a subtask that does not exist
    response = authenticated_client.patch(
        f"/tasks/{task_id}/subtasks/999999",
        json={"completed": True},
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Subtask not found"}


def test_delete_subtask_not_found(authenticated_client):
    # Create a parent task
    task_response = authenticated_client.post(
        "/tasks",
        json={"title": "Learn FastAPI"},
    )
    task_id = task_response.json()["id"]

    # Try to delete a subtask that does not exist
    response = authenticated_client.delete(f"/tasks/{task_id}/subtasks/999999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Subtask not found"}


def test_read_current_user(authenticated_client):
    response = authenticated_client.get("/users/me")

    assert response.status_code == 200
    assert response.json()["username"] == "testuser"
