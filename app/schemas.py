"""Pydantic schemas for request and response validation."""

from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional
from app.models import TaskStatus


class TaskBase(BaseModel):
    """Base task schema with common fields."""
    title: str = Field(..., min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(None, max_length=1000, description="Task description")
    due_date: datetime = Field(..., description="Task due date and time")


class TaskCreate(TaskBase):
    """Schema for creating a new task."""
    status: TaskStatus = Field(TaskStatus.TODO, description="Task status")


class TaskUpdate(BaseModel):
    """Schema for updating a task."""
    title: Optional[str] = Field(None, min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(None, max_length=1000, description="Task description")
    status: Optional[TaskStatus] = Field(None, description="Task status")
    due_date: Optional[datetime] = Field(None, description="Task due date and time")


class TaskStatusUpdate(BaseModel):
    """Schema for updating only the task status."""
    status: TaskStatus = Field(..., description="New task status")


class TaskResponse(TaskBase):
    """Schema for task response."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    status: TaskStatus
    created_at: datetime
    updated_at: datetime


class TaskListResponse(BaseModel):
    """Schema for task list response."""
    tasks: list[TaskResponse]
    total: int


class ErrorResponse(BaseModel):
    """Schema for error responses."""
    error: str
    message: str
    status_code: int
