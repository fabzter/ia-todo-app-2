from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from domain.task import TaskPriority, TaskStatus


class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1)
    description: Optional[str] = None
    priority: TaskPriority = TaskPriority.MEDIUM


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None


class TaskInDB(TaskBase):
    id: int
    status: TaskStatus
    priority: TaskPriority
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Models for Authentication
class Token(BaseModel):
    access_token: str
    token_type: str


class UserSetupRequest(BaseModel):
    password: str = Field(..., min_length=8)


class UserLoginRequest(BaseModel):
    password: str


class AuthStatusResponse(BaseModel):
    user_exists: bool
