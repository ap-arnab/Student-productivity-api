from fastapi import FastAPI, Depends,HTTPException , status
from fastapi.security import OAuth2PasswordRequestForm
from database import init_db, get_connection
from model import UserRegister, UserResponse, TaskCreate, TaskResponse, TaskUpdate, DashboardResponse
from auth import hash_password, verify_password, create_token, create_refresh_token, verify_refresh_token
from dependency import get_current_user
from contextlib import asynccontextmanager
from datetime import datetime, timezone

@asynccontextmanager
async def lifespan(app:FastAPI):
    init_db()
    yield

app = FastAPI(lifespan=lifespan)

@app.post("/register")
def register(data:UserRegister):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM users WHERE username = ?", (data.username,))
    if cursor.fetchone():
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="username already exists"
        )
    hashed = hash_password(data.password)
    cursor.execute("INSERT INTO users (username, email, hashed_password) VALUES (?, ?, ?)",(data.username, data.email, hashed))
    conn.commit()
    conn.close()

    return {"message":"User registered successfully"}

@app.post("/login")
def login(form_data:OAuth2PasswordRequestForm=Depends()):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE username = ?", (form_data.username,))
    user = cursor.fetchone()
    conn.close()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    # verify password
    if not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail= "Invalid credentials"
        )

    # token creation
    access_token = create_token(data={"sub":str(user["username"])})
    refresh_token = create_refresh_token(data={"sub":str(user["username"])})

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

@app.post("/refresh")
def refresh(refresh_token:str):
    username = verify_refresh_token(refresh_token)
    new_token = create_token(data={"sub":username})

    return {"access_token":new_token, "token_type":"bearer"}

# get users/me
@app.get("/users/me", response_model=UserResponse)
def get_me(current_user:dict=Depends(get_current_user)):
    return current_user

@app.post("/tasks")
def create_task(data:TaskCreate, current_user:dict=Depends(get_current_user)):
    conn = get_connection()
    cursor = conn.cursor()

    created_at = datetime.now(timezone.utc).isoformat()
    cursor.execute("INSERT INTO tasks (title, description, priority, due_date, created_at, user_id) VALUES (?, ?, ?, ?, ?, ?)", (data.title, data.description, data.priority, data.due_date, created_at, current_user["id"]))

    conn.commit()
    conn.close()

    return {"message":"Task created"}

@app.get("/tasks", response_model=list[TaskResponse])
def get_tasks(current_user:dict=Depends(get_current_user)):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tasks WHERE user_id = ?", (current_user["id"],))
    tasks = cursor.fetchall()
    conn.close()

    return [dict(task) for task in tasks]

@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id:int, current_user:dict=Depends(get_current_user)):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tasks WHERE user_id = ? AND id = ?", (current_user["id"], task_id))
    task = cursor.fetchone()
    conn.close()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No task found"
        )
    
    return dict(task)

@app.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id:int, data:TaskUpdate, current_user:dict=Depends(get_current_user)):
    conn = get_connection()
    cursor = conn.cursor()

    updated_data = data.model_dump(exclude_unset=True)

    if not updated_data:
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update"
        )

    set_clause = ", ".join(
        [f"{field} = ?" for field in updated_data.keys()]
    )

    values = list(updated_data.values())

    values.extend([task_id, current_user["id"]])

    cursor.execute(
        f"""
        UPDATE tasks
        SET {set_clause}
        WHERE id = ? AND user_id = ?
        """,
        values
    )

    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    conn.commit()

    cursor.execute(
        "SELECT * FROM tasks WHERE id = ? AND user_id = ?",
        (task_id, current_user["id"])
    )

    updated_task = cursor.fetchone()
    conn.close()

    return dict(updated_task)

@app.delete("/tasks/{task_id}")
def delete_task(task_id:int, current_user:dict=Depends(get_current_user)):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    task = cursor.fetchone()

    if task is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Task not found")
    
    if task["user_id"] != current_user["id"]:
        conn.close()
        raise HTTPException(
            status_code= status.HTTP_403_FORBIDDEN,
            detail= "You are not allowed to delete this post"
        )

    cursor.execute("DELETE FROM tasks WHERE user_id = ? AND id = ?", (current_user["id"], task_id,))

    conn.commit()
    conn.close()

    return {"message":"Task deleted"}


@app.get("/dashboard", response_model=DashboardResponse)
def get_dashboard(current_user:dict=Depends(get_current_user)):
    today = datetime.now(timezone.utc).date().isoformat()
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) AS total FROM tasks WHERE user_id = ?", (current_user["id"],))
    total = cursor.fetchone()["total"]

    cursor.execute("""
                    SELECT COUNT(*) AS completed
                    FROM tasks
                    WHERE user_id = ? AND completed = 1
                    """, (current_user["id"],))
    completed = cursor.fetchone()["completed"]

    cursor.execute("""
                    SELECT COUNT(*) AS overdue
                    FROM tasks
                    WHERE user_id = ?
                    AND due_date < ?
                    AND completed = 0""", (current_user["id"], today,))

    over_due = cursor.fetchone()["overdue"]

    pending = total - completed
    conn.close()

    return {
        "total_tasks": total,
        "completed_tasks": completed,
        "pending_tasks": pending,
        "over_due": over_due
    }
