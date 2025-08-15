"""Comprehensive unit tests for the Task Management API."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta
import json

from app.main import app
from app.database import get_db, Base
from app.models import TaskStatus

# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


# Override the database dependency
app.dependency_overrides[get_db] = override_get_db

# Create test client
client = TestClient(app)


@pytest.fixture(scope="function")
def setup_database():
    """Setup and teardown database for each test."""
    # Create tables
    Base.metadata.create_all(bind=engine)
    yield
    # Drop tables
    Base.metadata.drop_all(bind=engine)


class TestHealthAndRoot:
    """Test health and root endpoints."""

    def test_root_endpoint(self, setup_database):
        """Test the root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "HMCTS Task Management API"
        assert data["version"] == "1.0.0"

    def test_health_check(self, setup_database):
        """Test the health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "task-management-api"


class TestTaskCreation:
    """Test task creation functionality."""

    def test_create_task_success(self, setup_database):
        """Test successful task creation."""
        due_date = (datetime.now() + timedelta(days=1)).isoformat()
        task_data = {
            "title": "Test Task",
            "description": "This is a test task",
            "due_date": due_date,
            "status": "todo"
        }
        
        response = client.post("/tasks", json=task_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["title"] == task_data["title"]
        assert data["description"] == task_data["description"]
        assert data["status"] == "todo"
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    def test_create_task_without_description(self, setup_database):
        """Test creating task without optional description."""
        due_date = (datetime.now() + timedelta(days=1)).isoformat()
        task_data = {
            "title": "Task without description",
            "due_date": due_date
        }
        
        response = client.post("/tasks", json=task_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["title"] == task_data["title"]
        assert data["description"] is None
        assert data["status"] == "todo"

    def test_create_task_invalid_title_empty(self, setup_database):
        """Test creating task with empty title."""
        due_date = (datetime.now() + timedelta(days=1)).isoformat()
        task_data = {
            "title": "",
            "due_date": due_date
        }
        
        response = client.post("/tasks", json=task_data)
        assert response.status_code == 422

    def test_create_task_invalid_title_too_long(self, setup_database):
        """Test creating task with title too long."""
        due_date = (datetime.now() + timedelta(days=1)).isoformat()
        task_data = {
            "title": "x" * 201,  # Exceeds 200 character limit
            "due_date": due_date
        }
        
        response = client.post("/tasks", json=task_data)
        assert response.status_code == 422

    def test_create_task_missing_required_fields(self, setup_database):
        """Test creating task without required fields."""
        response = client.post("/tasks", json={})
        assert response.status_code == 422

    def test_create_task_invalid_date_format(self, setup_database):
        """Test creating task with invalid date format."""
        task_data = {
            "title": "Test Task",
            "due_date": "not-a-date"
        }
        
        response = client.post("/tasks", json=task_data)
        assert response.status_code == 422


class TestTaskRetrieval:
    """Test task retrieval functionality."""

    def test_get_task_by_id_success(self, setup_database):
        """Test successful task retrieval by ID."""
        # First create a task
        due_date = (datetime.now() + timedelta(days=1)).isoformat()
        task_data = {
            "title": "Test Task",
            "description": "Test description",
            "due_date": due_date
        }
        
        create_response = client.post("/tasks", json=task_data)
        task_id = create_response.json()["id"]
        
        # Then retrieve it
        response = client.get(f"/tasks/{task_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == task_id
        assert data["title"] == task_data["title"]
        assert data["description"] == task_data["description"]

    def test_get_task_not_found(self, setup_database):
        """Test retrieving non-existent task."""
        response = client.get("/tasks/999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_get_all_tasks_empty(self, setup_database):
        """Test retrieving all tasks when none exist."""
        response = client.get("/tasks")
        assert response.status_code == 200
        
        data = response.json()
        assert data["tasks"] == []
        assert data["total"] == 0

    def test_get_all_tasks_with_data(self, setup_database):
        """Test retrieving all tasks with existing data."""
        # Create multiple tasks
        due_date = (datetime.now() + timedelta(days=1)).isoformat()
        tasks = [
            {"title": "Task 1", "due_date": due_date},
            {"title": "Task 2", "due_date": due_date},
            {"title": "Task 3", "due_date": due_date}
        ]
        
        for task_data in tasks:
            client.post("/tasks", json=task_data)
        
        # Retrieve all tasks
        response = client.get("/tasks")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["tasks"]) == 3
        assert data["total"] == 3

    def test_get_all_tasks_with_pagination(self, setup_database):
        """Test task pagination."""
        # Create multiple tasks
        due_date = (datetime.now() + timedelta(days=1)).isoformat()
        for i in range(5):
            task_data = {"title": f"Task {i+1}", "due_date": due_date}
            client.post("/tasks", json=task_data)
        
        # Test pagination
        response = client.get("/tasks?skip=2&limit=2")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data["tasks"]) == 2
        assert data["total"] == 5


class TestTaskUpdates:
    """Test task update functionality."""

    def test_update_task_success(self, setup_database):
        """Test successful task update."""
        # Create a task first
        due_date = (datetime.now() + timedelta(days=1)).isoformat()
        task_data = {
            "title": "Original Title",
            "description": "Original description",
            "due_date": due_date
        }
        
        create_response = client.post("/tasks", json=task_data)
        task_id = create_response.json()["id"]
        
        # Update the task
        new_due_date = (datetime.now() + timedelta(days=2)).isoformat()
        update_data = {
            "title": "Updated Title",
            "description": "Updated description",
            "status": "in_progress",
            "due_date": new_due_date
        }
        
        response = client.put(f"/tasks/{task_id}", json=update_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["title"] == update_data["title"]
        assert data["description"] == update_data["description"]
        assert data["status"] == "in_progress"

    def test_update_task_partial(self, setup_database):
        """Test partial task update."""
        # Create a task first
        due_date = (datetime.now() + timedelta(days=1)).isoformat()
        task_data = {
            "title": "Original Title",
            "description": "Original description",
            "due_date": due_date
        }
        
        create_response = client.post("/tasks", json=task_data)
        task_id = create_response.json()["id"]
        original_data = create_response.json()
        
        # Update only the title
        update_data = {"title": "Updated Title Only"}
        
        response = client.put(f"/tasks/{task_id}", json=update_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["title"] == update_data["title"]
        assert data["description"] == original_data["description"]  # Should remain unchanged
        assert data["status"] == original_data["status"]  # Should remain unchanged

    def test_update_task_not_found(self, setup_database):
        """Test updating non-existent task."""
        update_data = {"title": "Updated Title"}
        
        response = client.put("/tasks/999", json=update_data)
        assert response.status_code == 404

    def test_update_task_status_only(self, setup_database):
        """Test updating only task status."""
        # Create a task first
        due_date = (datetime.now() + timedelta(days=1)).isoformat()
        task_data = {"title": "Test Task", "due_date": due_date}
        
        create_response = client.post("/tasks", json=task_data)
        task_id = create_response.json()["id"]
        
        # Update only the status
        status_data = {"status": "completed"}
        
        response = client.patch(f"/tasks/{task_id}/status", json=status_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "completed"

    def test_update_task_status_not_found(self, setup_database):
        """Test updating status of non-existent task."""
        status_data = {"status": "completed"}
        
        response = client.patch("/tasks/999/status", json=status_data)
        assert response.status_code == 404

    def test_update_task_invalid_status(self, setup_database):
        """Test updating task with invalid status."""
        # Create a task first
        due_date = (datetime.now() + timedelta(days=1)).isoformat()
        task_data = {"title": "Test Task", "due_date": due_date}
        
        create_response = client.post("/tasks", json=task_data)
        task_id = create_response.json()["id"]
        
        # Try to update with invalid status
        status_data = {"status": "invalid_status"}
        
        response = client.patch(f"/tasks/{task_id}/status", json=status_data)
        assert response.status_code == 422


class TestTaskDeletion:
    """Test task deletion functionality."""

    def test_delete_task_success(self, setup_database):
        """Test successful task deletion."""
        # Create a task first
        due_date = (datetime.now() + timedelta(days=1)).isoformat()
        task_data = {"title": "Task to Delete", "due_date": due_date}
        
        create_response = client.post("/tasks", json=task_data)
        task_id = create_response.json()["id"]
        
        # Delete the task
        response = client.delete(f"/tasks/{task_id}")
        assert response.status_code == 204
        
        # Verify task is deleted
        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 404

    def test_delete_task_not_found(self, setup_database):
        """Test deleting non-existent task."""
        response = client.delete("/tasks/999")
        assert response.status_code == 404


class TestDataValidation:
    """Test data validation and edge cases."""

    def test_task_status_enum_values(self, setup_database):
        """Test all valid task status enum values."""
        due_date = (datetime.now() + timedelta(days=1)).isoformat()
        valid_statuses = ["todo", "in_progress", "completed", "cancelled"]
        
        for status in valid_statuses:
            task_data = {
                "title": f"Task with {status} status",
                "due_date": due_date,
                "status": status
            }
            
            response = client.post("/tasks", json=task_data)
            assert response.status_code == 201
            assert response.json()["status"] == status

    def test_description_max_length(self, setup_database):
        """Test task description maximum length."""
        due_date = (datetime.now() + timedelta(days=1)).isoformat()
        
        # Test valid description (exactly 1000 chars)
        task_data = {
            "title": "Test Task",
            "description": "x" * 1000,
            "due_date": due_date
        }
        
        response = client.post("/tasks", json=task_data)
        assert response.status_code == 201
        
        # Test invalid description (1001 chars)
        task_data["description"] = "x" * 1001
        response = client.post("/tasks", json=task_data)
        assert response.status_code == 422

    def test_due_date_validation(self, setup_database):
        """Test due date validation."""
        # Test past date (should be allowed)
        past_date = (datetime.now() - timedelta(days=1)).isoformat()
        task_data = {
            "title": "Past Due Task",
            "due_date": past_date
        }
        
        response = client.post("/tasks", json=task_data)
        assert response.status_code == 201
        
        # Test future date
        future_date = (datetime.now() + timedelta(days=30)).isoformat()
        task_data["due_date"] = future_date
        
        response = client.post("/tasks", json=task_data)
        assert response.status_code == 201


class TestErrorHandling:
    """Test error handling and edge cases."""

    def test_invalid_task_id_format(self, setup_database):
        """Test handling of invalid task ID format."""
        response = client.get("/tasks/not-a-number")
        assert response.status_code == 422

    def test_negative_pagination_values(self, setup_database):
        """Test handling of negative pagination values."""
        response = client.get("/tasks?skip=-1")
        assert response.status_code == 422
        
        response = client.get("/tasks?limit=0")
        assert response.status_code == 422

    def test_large_pagination_limit(self, setup_database):
        """Test handling of oversized pagination limit."""
        response = client.get("/tasks?limit=10000")
        assert response.status_code == 422

    def test_malformed_json(self, setup_database):
        """Test handling of malformed JSON."""
        response = client.post(
            "/tasks",
            data="not json",
            headers={"content-type": "application/json"}
        )
        assert response.status_code == 422


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
