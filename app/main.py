from datetime import timedelta

from fastapi import FastAPI, Query, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer

from sqlalchemy.orm import Session

from app.database import get_db

from app.models import Task, User, Subtask

import jwt

from fastapi.middleware.cors import CORSMiddleware

from app.schemas import (
    TaskCreate,
    TaskUpdate,
    TaskResponse,
    SubtaskCreate,
    SubtaskUpdate,
    SubtaskResponse,
    UserCreate,
    UserResponse,
    RefreshTokenRequest,
)

from app.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    decode_access_token,
)


from jwt.exceptions import InvalidTokenError

# Creating our API application
app = FastAPI(
    title="TaskFlow API",
    description="A RESTful Task Management API built with Python",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "Welcome to TaskFlow API!", "status": "online"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


# OAuth2 configuration
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="token",
)


# Get the authenticated user from JWT
def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(token)

        if payload.get("type") != "access":
            raise HTTPException(
                status_code=401,
                detail="Invalid token type",
                headers={"WWW-Authenticate": "Bearer"},
            )
        user_id = payload.get("sub")

        if user_id is None:
            raise credentials_exception

        user_id = int(user_id)

    except (InvalidTokenError, TypeError, ValueError):
        raise credentials_exception

    user = db.query(User).filter(User.id == user_id).first()

    if user is None or not user.is_active:
        raise credentials_exception

    return user


# Get current authenticated user
@app.get("/users/me", response_model=UserResponse)
def read_current_user(current_user: User = Depends(get_current_user)):
    return current_user


# Create a new task 3.0
@app.post("/tasks", status_code=201, response_model=TaskResponse)
def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    new_task = Task(
        title=task.title,
        description=task.description,
        completed=task.completed,
        user_id=current_user.id,
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


# Update a task belonging to the authenticated user
@app.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    task: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.user_id == current_user.id)
        .first()
    )

    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    db_task.title = task.title
    db_task.description = task.description
    db_task.completed = task.completed

    db.commit()
    db.refresh(db_task)

    return db_task


# Partially update a task belonging to the authenticated user
@app.patch("/tasks/{task_id}", response_model=TaskResponse)
def patch_task(
    task_id: int,
    task: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.user_id == current_user.id)
        .first()
    )

    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    update_data = task.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=422, detail="At least one field must be provided"
        )

    for key, value in update_data.items():
        setattr(db_task, key, value)

    db.commit()
    db.refresh(db_task)

    return db_task


# Delete a task belonging to the authenticated user
@app.delete("/tasks/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.user_id == current_user.id)
        .first()
    )

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(task)
    db.commit()

    return {"message": "Task deleted successfully!"}


# Get all tasks
# Get all tasks belonging to the authenticated user
@app.get("/tasks", response_model=list[TaskResponse])
def get_tasks(
    limit: int = Query(default=10, gt=0, le=100),
    completed: bool | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Task).filter(Task.user_id == current_user.id)

    # Apply completed filter when provided
    if completed is not None:
        query = query.filter(Task.completed == completed)

    return query.limit(limit).all()


# Partially update a subtask
@app.patch("/tasks/{task_id}/subtasks/{subtask_id}", response_model=SubtaskResponse)
def update_subtask(
    task_id: int,
    subtask_id: int,
    subtask_update: SubtaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Verify that the task belongs to the authenticated user
    task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.user_id == current_user.id)
        .first()
    )

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Find the specific subtask
    subtask = (
        db.query(Subtask)
        .filter(Subtask.id == subtask_id, Subtask.task_id == task_id)
        .first()
    )

    if not subtask:
        raise HTTPException(status_code=404, detail="Subtask not found")

    # Get only the fields provided by the client
    update_data = subtask_update.model_dump(exclude_unset=True)

    # Apply the updates
    for field, value in update_data.items():
        setattr(subtask, field, value)

    db.commit()
    db.refresh(subtask)

    return subtask


# Delete a subtask
@app.delete("/tasks/{task_id}/subtasks/{subtask_id}", status_code=204)
def delete_subtask(
    task_id: int,
    subtask_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Verify that the task belongs to the authenticated user
    task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.user_id == current_user.id)
        .first()
    )

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Find the specific subtask
    subtask = (
        db.query(Subtask)
        .filter(Subtask.id == subtask_id, Subtask.task_id == task_id)
        .first()
    )

    if not subtask:
        raise HTTPException(status_code=404, detail="Subtask not found")

    db.delete(subtask)
    db.commit()


# Get a specific task belonging to the authenticated user
@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.user_id == current_user.id)
        .first()
    )

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return task


# Create a subtask belonging to a task owned by the authenticated user
@app.post("/tasks/{task_id}/subtasks", status_code=201, response_model=SubtaskResponse)
def create_subtask(
    task_id: int,
    subtask: SubtaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Find the task and verify ownership
    task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.user_id == current_user.id)
        .first()
    )

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Create the subtask linked to the task
    new_subtask = Subtask(
        title=subtask.title,
        description=subtask.description,
        completed=subtask.completed,
        task_id=task.id,
    )

    db.add(new_subtask)
    db.commit()
    db.refresh(new_subtask)

    return new_subtask


# Get all subtasks belonging to a task
@app.get("/tasks/{task_id}/subtasks", response_model=list[SubtaskResponse])
def get_subtasks(
    task_id: int,
    completed: bool | None = None,
    limit: int = Query(default=10, gt=0, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Verify that the task belongs to the authenticated user
    task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.user_id == current_user.id)
        .first()
    )

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Find subtasks belonging to the task
    query = db.query(Subtask).filter(Subtask.task_id == task_id)

    # Apply completed filter when provided
    if completed is not None:
        query = query.filter(Subtask.completed == completed)

    return query.limit(limit).all()


# Get a specific subtask from a task
@app.get("/tasks/{task_id}/subtasks/{subtask_id}", response_model=SubtaskResponse)
def get_subtask(
    task_id: int,
    subtask_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Verify that the task belongs to the authenticated user
    task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.user_id == current_user.id)
        .first()
    )

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Find the specific subtask inside the task
    subtask = (
        db.query(Subtask)
        .filter(Subtask.id == subtask_id, Subtask.task_id == task_id)
        .first()
    )

    if not subtask:
        raise HTTPException(status_code=404, detail="Subtask not found")

    return subtask


# Register a new user
@app.post("/register", status_code=201, response_model=UserResponse)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    # Check if username already exists
    existing_user = db.query(User).filter(User.username == user.username).first()

    if existing_user:
        raise HTTPException(status_code=409, detail="Username already registered")

    # Hash the password
    hashed_password = get_password_hash(user.password)

    # Create new user
    new_user = User(username=user.username, hashed_password=hashed_password)

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


# Authenticate user and generate access token
@app.post("/token")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)
):
    # Find user by username
    user = db.query(User).filter(User.username == form_data.username).first()

    # Check if user exists and password is correct
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Generate JWT access token
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(minutes=15),
        token_type="access",
    )

    # Generate JWT refresh token
    refresh_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(days=7),
        token_type="refresh",
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


@app.post("/refresh")
def refresh_access_token(
    token_data: RefreshTokenRequest, db: Session = Depends(get_db)
):
    try:
        payload = decode_access_token(token_data.refresh_token)

        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Invalid token type")

        user_id = int(payload.get("sub"))

    except (jwt.InvalidTokenError, TypeError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    user = db.query(User).filter(User.id == user_id).first()

    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    new_access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(minutes=15),
        token_type="access",
    )

    return {"access_token": new_access_token, "token_type": "bearer"}
