"""CRUD operations for task management."""

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from app.models import Task, TaskStatus
from app.schemas import TaskCreate, TaskUpdate, TaskStatusUpdate
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)


class TaskCRUD:
    """CRUD operations for Task model."""

    @staticmethod
    def create_task(db: Session, task: TaskCreate) -> Task:
        """Create a new task."""
        try:
            db_task = Task(
                title=task.title,
                description=task.description,
                status=task.status,
                due_date=task.due_date
            )
            db.add(db_task)
            db.commit()
            db.refresh(db_task)
            logger.info(f"Created task with ID: {db_task.id}")
            return db_task
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Error creating task: {str(e)}")
            raise

    @staticmethod
    def get_task(db: Session, task_id: int) -> Optional[Task]:
        """Retrieve a task by ID."""
        try:
            return db.query(Task).filter(Task.id == task_id).first()
        except SQLAlchemyError as e:
            logger.error(f"Error retrieving task {task_id}: {str(e)}")
            raise

    @staticmethod
    def get_all_tasks(db: Session, skip: int = 0, limit: int = 100) -> List[Task]:
        """Retrieve all tasks with pagination."""
        try:
            return db.query(Task).offset(skip).limit(limit).all()
        except SQLAlchemyError as e:
            logger.error(f"Error retrieving tasks: {str(e)}")
            raise

    @staticmethod
    def get_tasks_count(db: Session) -> int:
        """Get total count of tasks."""
        try:
            return db.query(Task).count()
        except SQLAlchemyError as e:
            logger.error(f"Error counting tasks: {str(e)}")
            raise

    @staticmethod
    def update_task(db: Session, task_id: int, task_update: TaskUpdate) -> Optional[Task]:
        """Update a task."""
        try:
            db_task = db.query(Task).filter(Task.id == task_id).first()
            if not db_task:
                return None
            
            update_data = task_update.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_task, field, value)
            
            db.commit()
            db.refresh(db_task)
            logger.info(f"Updated task with ID: {task_id}")
            return db_task
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Error updating task {task_id}: {str(e)}")
            raise

    @staticmethod
    def update_task_status(db: Session, task_id: int, status_update: TaskStatusUpdate) -> Optional[Task]:
        """Update only the status of a task."""
        try:
            db_task = db.query(Task).filter(Task.id == task_id).first()
            if not db_task:
                return None
            
            db_task.status = status_update.status
            db.commit()
            db.refresh(db_task)
            logger.info(f"Updated task status for ID {task_id} to {status_update.status.value}")
            return db_task
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Error updating task status {task_id}: {str(e)}")
            raise

    @staticmethod
    def delete_task(db: Session, task_id: int) -> bool:
        """Delete a task."""
        try:
            db_task = db.query(Task).filter(Task.id == task_id).first()
            if not db_task:
                return False
            
            db.delete(db_task)
            db.commit()
            logger.info(f"Deleted task with ID: {task_id}")
            return True
        except SQLAlchemyError as e:
            db.rollback()
            logger.error(f"Error deleting task {task_id}: {str(e)}")
            raise
