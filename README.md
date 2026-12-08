
# TaskFlow API

![CI](https://github.com/GuiBueno1997/python-taskflow-api/actions/workflows/ci.yml/badge.svg)

A full-stack task management application built with **Python, FastAPI, PostgreSQL, and JavaScript**.

TaskFlow is a portfolio project focused on RESTful API development, backend engineering, database integration, authentication, and frontend communication.

## Features

### Backend

- RESTful API built with FastAPI.
- User registration and authentication.
- JWT-based authentication with access and refresh tokens.
- Secure password hashing using Argon2.
- Task CRUD operations.
- Subtask creation, retrieval, updating, and deletion.
- User-specific task ownership and data isolation.
- Task and subtask filtering by completion status.
- Request validation using Pydantic.
- PostgreSQL integration using SQLAlchemy.

### Frontend

- Login and account registration.
- Task dashboard.
- Create and delete tasks.
- Mark tasks as completed or pending.
- Create and delete subtasks.
- Mark subtasks as completed or pending.
- Dynamic communication with the REST API using JavaScript Fetch.

### Quality and Automation

- Automated tests using Pytest.
- 100% application code coverage.
- Continuous Integration with GitHub Actions.

## Tech Stack

| Technology      | Purpose                              |
| --------------- | ------------------------------------ |
| Python 3.10     | Backend programming language         |
| FastAPI         | REST API framework                   |
| SQLAlchemy 2.0  | ORM and database integration         |
| PostgreSQL      | Relational database                  |
| Psycopg 3       | PostgreSQL adapter                   |
| Pydantic        | Data validation and schemas          |
| PyJWT           | JWT token generation and validation  |
| pwdlib / Argon2 | Password hashing                     |
| HTML5           | Frontend structure                   |
| CSS3            | Frontend styling                     |
| JavaScript      | Frontend logic and API communication |
| Pytest          | Automated testing                    |
| GitHub Actions  | Continuous Integration               |

## Project Structure

```text
TaskFlow_API/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── init_db.py
│   ├── models.py
│   ├── schemas.py
│   └── security.py
│
├── frontend/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── script.js
│   └── index.html
│
├── scripts/
│   ├── create_task.py
│   ├── read_tasks.py
│   ├── update_task.py
│   └── delete_task.py
│
├── tests/
│   ├── conftest.py
│   └── test_main.py
│
├── postman/
│   ├── collections/
│   ├── environments/
│   └── globals/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Authentication

TaskFlow uses JWT (JSON Web Tokens) to protect user-specific resources.

Authentication features include:

- User registration with unique usernames.
- Password hashing using Argon2.
- Login using username and password.
- Access tokens with a 15-minute expiration.
- Refresh tokens with a 7-day expiration.
- Protected endpoints using OAuth2 Bearer authentication.
- User ownership validation to prevent unauthorized access to tasks and subtasks.

### Authentication Flow

1. A user creates an account through the registration endpoint.
2. The user logs in with their credentials.
3. The API validates the credentials and returns access and refresh tokens.
4. The frontend uses the access token to access protected endpoints.
5. The refresh endpoint can issue a new access token.

## API Endpoints

### General

| Method | Endpoint    | Description         | Authentication |
| ------ | ----------- | ------------------- | -------------- |
| GET    | `/`       | API welcome message | No             |
| GET    | `/health` | Health check        | No             |

### Authentication

| Method | Endpoint      | Description                      |
| ------ | ------------- | -------------------------------- |
| POST   | `/register` | Register a new user              |
| POST   | `/token`    | Authenticate and generate tokens |
| POST   | `/refresh`  | Generate a new access token      |
| GET    | `/users/me` | Retrieve the authenticated user  |

### Tasks

All task endpoints require a valid access token.

| Method | Endpoint             | Description                             |
| ------ | -------------------- | --------------------------------------- |
| POST   | `/tasks`           | Create a task                           |
| GET    | `/tasks`           | Retrieve the authenticated user's tasks |
| GET    | `/tasks/{task_id}` | Retrieve a specific task                |
| PUT    | `/tasks/{task_id}` | Update a task                           |
| PATCH  | `/tasks/{task_id}` | Partially update a task                 |
| DELETE | `/tasks/{task_id}` | Delete a task                           |

### Subtasks

All subtask endpoints require a valid access token and verify ownership of the parent task.

| Method | Endpoint                                   | Description                 |
| ------ | ------------------------------------------ | --------------------------- |
| POST   | `/tasks/{task_id}/subtasks`              | Create a subtask            |
| GET    | `/tasks/{task_id}/subtasks`              | Retrieve a task's subtasks  |
| GET    | `/tasks/{task_id}/subtasks/{subtask_id}` | Retrieve a specific subtask |
| PATCH  | `/tasks/{task_id}/subtasks/{subtask_id}` | Update a subtask            |
| DELETE | `/tasks/{task_id}/subtasks/{subtask_id}` | Delete a subtask            |

### Query Parameters

The task and subtask listing endpoints support:

- `completed`: Filter by completion status (`true` or `false`).
- `limit`: Maximum number of records returned (default: 10, maximum: 100).

Example:

```http
GET /tasks?completed=false&limit=5
```

## Database Configuration

TaskFlow uses PostgreSQL and SQLAlchemy.

Create a PostgreSQL database:

```sql
CREATE DATABASE taskflow_db;
```

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/taskflow_db
SECRET_KEY=replace-with-a-random-secret-key
ALGORITHM=HS256
```

Replace the database credentials and secret key with your own values.

The `.env.example` file provides a configuration template.

**Important:** Never commit your actual `.env` file, database credentials, or production secret keys to GitHub.

### Initialize database tables

```bash
python -m app.init_db
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/GuiBueno1997/python-taskflow-api.git
cd python-taskflow-api
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using the configuration described in the Database Configuration section.

### 5. Initialize the database

```bash
python -m app.init_db
```

## Running the Application

### Start the API

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### Start the frontend

Open the `frontend/index.html` file using a local development server, such as VS Code Live Server.

The frontend is configured to communicate with the API running at:

```text
http://localhost:8000
```

The current CORS configuration allows these frontend origins:

- `http://127.0.0.1:5500`
- `http://localhost:5500`

### API Documentation

FastAPI automatically generates interactive API documentation.

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Testing

The project includes automated tests using Pytest and FastAPI TestClient.

The test suite uses an isolated in-memory SQLite database, preventing automated tests from modifying the development PostgreSQL database.

### Run automated tests

```bash
python -m pytest -v
```

### Run tests with coverage

```bash
python -m pytest --cov=app --cov-report=term-missing
```

### Test Results

- 61 automated tests.
- 100% application code coverage.
- Coverage includes authentication, authorization, task management, subtasks, validation, and database-related behavior.

## Continuous Integration

GitHub Actions automatically runs the automated test suite when code is pushed to the `main` branch or when a pull request targets `main`.

The CI workflow:

1. Checks out the repository.
2. Sets up Python 3.10.
3. Installs project dependencies.
4. Runs automated tests with coverage.

## Current Limitations

- Database schema migrations with Alembic are not yet implemented.
- The frontend is a lightweight vanilla HTML, CSS, and JavaScript application.
- The frontend currently uses a local API URL and is configured for local development.

## Future Improvements

- Implement database migrations with Alembic.
- Improve frontend session management and refresh token handling.
- Expand frontend user profile and account management features.
- Improve deployment and production configuration.
- Explore additional backend architecture and design patterns.

## Author

**Guilherme Bueno**

GitHub: [GuiBueno1997](https://github.com/GuiBueno1997)
