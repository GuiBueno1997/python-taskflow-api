from pydantic import BaseModel, ConfigDict


# Schema for creating a task
class TaskCreate(BaseModel):
    title: str
    description: str | None = None
    completed: bool = False

    model_config = ConfigDict(extra="forbid")


# Schema for partially updating a task
class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    completed: bool | None = None

    model_config = ConfigDict(extra="forbid")


# Schema for returning a task
class TaskResponse(BaseModel):
    id: int
    title: str
    description: str | None = None
    completed: bool

    model_config = ConfigDict(from_attributes=True)


# Schema for creating a subtask
class SubtaskCreate(BaseModel):
    title: str
    description: str | None = None
    completed: bool = False

    model_config = ConfigDict(extra="forbid")


# Schema for partially updating a subtask
class SubtaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    completed: bool | None = None

    model_config = ConfigDict(extra="forbid")


# Schema for returning a subtask
class SubtaskResponse(BaseModel):
    id: int
    title: str
    description: str | None = None
    completed: bool
    task_id: int

    model_config = ConfigDict(from_attributes=True)


# Schema for creating a user
class UserCreate(BaseModel):
    username: str
    password: str

    model_config = ConfigDict(extra="forbid")


# Schema for returning a user
class UserResponse(BaseModel):
    id: int
    username: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class RefreshTokenRequest(BaseModel):
    refresh_token: str

    model_config = ConfigDict(extra="forbid")
