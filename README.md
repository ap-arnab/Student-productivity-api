# Student Task & Productivity API

A REST API built with FastAPI to help users manage their tasks and track productivity.

## Features

- User registration and login
- Password hashing with bcrypt
- JWT authentication (access and refresh tokens)
- Protected routes via OAuth2 bearer tokens
- Create, view, update, and delete tasks
- Task priority levels (low, medium, high)
- Task deadlines
- Mark tasks as completed
- Dashboard with task statistics (total, completed, pending, overdue)
- SQLite database

## Tech Stack

- Python
- FastAPI
- SQLite
- JWT (python-jose)
- Pydantic
- Passlib (bcrypt)

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/register` | Register a new user |
| POST | `/login` | Log in and receive access + refresh tokens |
| POST | `/refresh` | Get a new access token using a refresh token |
| GET | `/users/me` | Get the current logged-in user's profile |

### Tasks

| Method | Endpoint | Description |
|---|---|---|
| POST | `/tasks` | Create a new task |
| GET | `/tasks` | List all tasks for the current user |
| GET | `/tasks/{task_id}` | Get a single task by ID |
| PUT | `/tasks/{task_id}` | Update a task (also used to mark it complete) |
| DELETE | `/tasks/{task_id}` | Delete a task |

### Dashboard

| Method | Endpoint | Description |
|---|---|---|
| GET | `/dashboard` | Get task statistics (total, completed, pending, overdue) |

## Installation

1. Clone the repository:
   ```bash
   git clone <your-repository-url>
   cd <your-repository-folder>
   ```

2. Create and activate a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate   # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install fastapi uvicorn python-jose passlib[bcrypt] python-dotenv "pydantic[email]"
   ```

4. Create a `.env` file in the project root with:
   ```
   SECRET_KEY=your-secret-key-here
   ALGORITHM=HS256
   ```

5. Run the server:
   ```bash
   uvicorn main:app --reload
   ```

6. Open the interactive API docs at `http://127.0.0.1:8000/docs`

## Authentication Flow

1. Register a user via `POST /register`
2. Log in via `POST /login` to receive an `access_token` and `refresh_token`
3. Include the access token on protected routes as a Bearer token:
   ```
   Authorization: Bearer <access_token>
   ```
4. When the access token expires, use `POST /refresh` with the refresh token to get a new one

## Notes

- Task categories are not implemented in this version.
- `due_date` and `created_at` are stored as ISO-format date/time strings.
