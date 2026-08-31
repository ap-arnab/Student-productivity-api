from pydantic import BaseModel, EmailStr
from typing import Literal

class UserRegister(BaseModel):
    username : str
    email : EmailStr
    password : str

class UserResponse(BaseModel):
    id : int
    username : str
    email : str

class TaskCreate(BaseModel):
    title : str
    description : str | None = None
    priority : Literal["low", "medium", "high"] = "medium"
    due_date : str | None = None

class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    priority : Literal["low", "medium", "high"] | None = None
    completed: bool | None = None
    due_date: str | None = None

class TaskResponse(BaseModel):
    id : int
    title : str
    description : str | None = None
    priority : Literal["low", "medium", "high"]
    completed : bool
    due_date : str | None = None
    created_at : str
    user_id : int

class DashboardResponse(BaseModel):
    total_tasks : int
    completed_tasks : int
    pending_tasks : int
    over_due : int