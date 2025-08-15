"""Main FastAPI application for the task management system."""

from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from app.database import get_db, engine, Base
from app.schemas import (
    TaskCreate, TaskUpdate, TaskStatusUpdate, TaskResponse, 
    TaskListResponse, ErrorResponse
)
from app.crud import TaskCRUD
from app.models import TaskStatus
import logging
from typing import Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="HMCTS Task Management API",
    description="A simple API for managing caseworker tasks",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", summary="Root endpoint")
async def root():
    """Root endpoint returning API information."""
    return {
        "message": "HMCTS Task Management API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", summary="Health check")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "task-management-api"}


@app.post(
    "/tasks", 
    response_model=TaskResponse,
    status_code=201,
    summary="Create a new task",
    responses={
        201: {"description": "Task created successfully"},
        400: {"model": ErrorResponse, "description": "Invalid request data"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def create_task(
    task: TaskCreate, 
    db: Session = Depends(get_db)
) -> TaskResponse:
    """
    Create a new task with the following properties:
    - **title**: Task title (required, 1-200 characters)
    - **description**: Task description (optional, max 1000 characters)
    - **status**: Task status (default: todo)
    - **due_date**: Task due date and time (required)
    """
    try:
        db_task = TaskCRUD.create_task(db=db, task=task)
        return TaskResponse.model_validate(db_task)
    except SQLAlchemyError as e:
        logger.error(f"Database error creating task: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail="Failed to create task due to database error"
        )
    except Exception as e:
        logger.error(f"Unexpected error creating task: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail="An unexpected error occurred"
        )


@app.get(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    summary="Retrieve a task by ID",
    responses={
        200: {"description": "Task retrieved successfully"},
        404: {"model": ErrorResponse, "description": "Task not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def get_task(
    task_id: int, 
    db: Session = Depends(get_db)
) -> TaskResponse:
    """
    Retrieve a specific task by its ID.
    """
    try:
        db_task = TaskCRUD.get_task(db=db, task_id=task_id)
        if not db_task:
            raise HTTPException(
                status_code=404, 
                detail=f"Task with ID {task_id} not found"
            )
        return TaskResponse.model_validate(db_task)
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        logger.error(f"Database error retrieving task {task_id}: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail="Failed to retrieve task due to database error"
        )
    except Exception as e:
        logger.error(f"Unexpected error retrieving task {task_id}: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail="An unexpected error occurred"
        )


@app.get(
    "/tasks",
    response_model=TaskListResponse,
    summary="Retrieve all tasks",
    responses={
        200: {"description": "Tasks retrieved successfully"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def get_all_tasks(
    skip: int = Query(0, ge=0, description="Number of tasks to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of tasks to return"),
    db: Session = Depends(get_db)
) -> TaskListResponse:
    """
    Retrieve all tasks with pagination support.
    
    - **skip**: Number of tasks to skip (default: 0)
    - **limit**: Maximum number of tasks to return (default: 100, max: 1000)
    """
    try:
        tasks = TaskCRUD.get_all_tasks(db=db, skip=skip, limit=limit)
        total = TaskCRUD.get_tasks_count(db=db)
        
        return TaskListResponse(
            tasks=[TaskResponse.model_validate(task) for task in tasks],
            total=total
        )
    except SQLAlchemyError as e:
        logger.error(f"Database error retrieving tasks: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail="Failed to retrieve tasks due to database error"
        )
    except Exception as e:
        logger.error(f"Unexpected error retrieving tasks: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail="An unexpected error occurred"
        )


@app.put(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    summary="Update a task",
    responses={
        200: {"description": "Task updated successfully"},
        404: {"model": ErrorResponse, "description": "Task not found"},
        400: {"model": ErrorResponse, "description": "Invalid request data"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def update_task(
    task_id: int, 
    task_update: TaskUpdate, 
    db: Session = Depends(get_db)
) -> TaskResponse:
    """
    Update a task. Only provided fields will be updated.
    
    - **title**: Task title (1-200 characters)
    - **description**: Task description (max 1000 characters)
    - **status**: Task status
    - **due_date**: Task due date and time
    """
    try:
        db_task = TaskCRUD.update_task(db=db, task_id=task_id, task_update=task_update)
        if not db_task:
            raise HTTPException(
                status_code=404, 
                detail=f"Task with ID {task_id} not found"
            )
        return TaskResponse.model_validate(db_task)
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        logger.error(f"Database error updating task {task_id}: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail="Failed to update task due to database error"
        )
    except Exception as e:
        logger.error(f"Unexpected error updating task {task_id}: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail="An unexpected error occurred"
        )


@app.patch(
    "/tasks/{task_id}/status",
    response_model=TaskResponse,
    summary="Update task status",
    responses={
        200: {"description": "Task status updated successfully"},
        404: {"model": ErrorResponse, "description": "Task not found"},
        400: {"model": ErrorResponse, "description": "Invalid status"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def update_task_status(
    task_id: int, 
    status_update: TaskStatusUpdate, 
    db: Session = Depends(get_db)
) -> TaskResponse:
    """
    Update only the status of a specific task.
    
    - **status**: New task status (todo, in_progress, completed, cancelled)
    """
    try:
        db_task = TaskCRUD.update_task_status(
            db=db, 
            task_id=task_id, 
            status_update=status_update
        )
        if not db_task:
            raise HTTPException(
                status_code=404, 
                detail=f"Task with ID {task_id} not found"
            )
        return TaskResponse.model_validate(db_task)
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        logger.error(f"Database error updating task status {task_id}: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail="Failed to update task status due to database error"
        )
    except Exception as e:
        logger.error(f"Unexpected error updating task status {task_id}: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail="An unexpected error occurred"
        )


@app.delete(
    "/tasks/{task_id}",
    status_code=204,
    summary="Delete a task",
    responses={
        204: {"description": "Task deleted successfully"},
        404: {"model": ErrorResponse, "description": "Task not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"}
    }
)
async def delete_task(
    task_id: int, 
    db: Session = Depends(get_db)
):
    """
    Delete a specific task by its ID.
    """
    try:
        success = TaskCRUD.delete_task(db=db, task_id=task_id)
        if not success:
            raise HTTPException(
                status_code=404, 
                detail=f"Task with ID {task_id} not found"
            )
        return None  # 204 No Content
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        logger.error(f"Database error deleting task {task_id}: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail="Failed to delete task due to database error"
        )
    except Exception as e:
        logger.error(f"Unexpected error deleting task {task_id}: {str(e)}")
        raise HTTPException(
            status_code=500, 
            detail="An unexpected error occurred"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
