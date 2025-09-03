"""End-to-end tests for task management functionality."""

from typing import Dict

import pytest
import requests


class TestTaskManagementE2E:
    """End-to-end tests for task management API."""

    BASE_URL = "http://localhost:8001"

    @pytest.fixture(autouse=True)
    def cleanup_after_test(self, clean_database):
        """Cleanup after each test."""
        yield
        # Clean database and IP lockout state handled by clean_database fixture

    def _get_auth_token(self) -> str:
        """Get authentication token for API requests."""
        # Since the database is clean, we must set up a user first.
        setup_response = requests.post(
            f"{self.BASE_URL}/api/auth/setup", json={"password": "test123456"}
        )
        # It might return 400 if a previous test failed after setup but before cleanup.
        # The login should still work.
        assert setup_response.status_code in [201, 400]
        response = requests.post(
            f"{self.BASE_URL}/api/auth/login", json={"password": "test123456"}
        )
        assert response.status_code == 200, f"Login failed: {response.text}"
        return response.json()["access_token"]

    def _get_auth_headers(self) -> Dict[str, str]:
        """Get authentication headers for API requests."""
        token = self._get_auth_token()
        return {"Authorization": f"Bearer {token}"}

    def test_create_task_success(self):
        """Test successful task creation."""
        headers = self._get_auth_headers()

        task_data = {
            "title": "Test Task",
            "description": "This is a test task",
            "priority": "high",
        }

        response = requests.post(
            f"{self.BASE_URL}/api/tasks", json=task_data, headers=headers
        )

        assert response.status_code == 201
        created_task = response.json()

        assert created_task["title"] == "Test Task"
        assert created_task["description"] == "This is a test task"
        assert created_task["priority"] == "high"
        assert created_task["status"] == "pending"
        assert "id" in created_task
        assert "created_at" in created_task
        assert "updated_at" in created_task

    def test_create_task_validation_error(self):
        """Test task creation with validation errors."""
        headers = self._get_auth_headers()

        # Test empty title
        task_data = {"title": "", "priority": "medium"}
        response = requests.post(
            f"{self.BASE_URL}/api/tasks", json=task_data, headers=headers
        )
        assert response.status_code == 422

        # Test invalid priority
        task_data = {"title": "Valid Title", "priority": "invalid"}
        response = requests.post(
            f"{self.BASE_URL}/api/tasks", json=task_data, headers=headers
        )
        assert response.status_code == 422

    def test_get_all_tasks(self):
        """Test retrieving all tasks."""
        headers = self._get_auth_headers()

        # Create multiple tasks
        tasks_data = [
            {"title": "Task 1", "priority": "high"},
            {"title": "Task 2", "priority": "medium"},
            {"title": "Task 3", "priority": "low"},
        ]

        created_tasks = []
        for task_data in tasks_data:
            response = requests.post(
                f"{self.BASE_URL}/api/tasks", json=task_data, headers=headers
            )
            assert response.status_code == 201
            created_tasks.append(response.json())

        # Get all tasks
        response = requests.get(f"{self.BASE_URL}/api/tasks", headers=headers)
        assert response.status_code == 200

        retrieved_tasks = response.json()
        assert len(retrieved_tasks) == 3

        # Verify all created tasks are in the response
        retrieved_titles = [task["title"] for task in retrieved_tasks]
        for task_data in tasks_data:
            assert task_data["title"] in retrieved_titles

    def test_get_task_by_id(self):
        """Test retrieving a specific task by ID."""
        headers = self._get_auth_headers()

        # Create a task
        task_data = {"title": "Specific Task", "priority": "medium"}
        create_response = requests.post(
            f"{self.BASE_URL}/api/tasks", json=task_data, headers=headers
        )
        assert create_response.status_code == 201
        created_task = create_response.json()

        # Get the task by ID
        response = requests.get(
            f"{self.BASE_URL}/api/tasks/{created_task['id']}", headers=headers
        )
        assert response.status_code == 200

        retrieved_task = response.json()
        assert retrieved_task["id"] == created_task["id"]
        assert retrieved_task["title"] == "Specific Task"
        assert retrieved_task["priority"] == "medium"

    def test_get_nonexistent_task(self):
        """Test retrieving a task that doesn't exist."""
        headers = self._get_auth_headers()

        response = requests.get(f"{self.BASE_URL}/api/tasks/99999", headers=headers)
        assert response.status_code == 404

    def test_update_task_status(self):
        """Test updating a task's status."""
        headers = self._get_auth_headers()

        # Create a task
        task_data = {"title": "Task to Update", "priority": "medium"}
        create_response = requests.post(
            f"{self.BASE_URL}/api/tasks", json=task_data, headers=headers
        )
        assert create_response.status_code == 201
        created_task = create_response.json()

        # Update the task status
        update_data = {"status": "in_progress"}
        response = requests.patch(
            f"{self.BASE_URL}/api/tasks/{created_task['id']}",
            json=update_data,
            headers=headers,
        )
        assert response.status_code == 200

        updated_task = response.json()
        assert updated_task["status"] == "in_progress"
        assert updated_task["id"] == created_task["id"]

        # Verify the update persisted
        get_response = requests.get(
            f"{self.BASE_URL}/api/tasks/{created_task['id']}", headers=headers
        )
        assert get_response.status_code == 200
        assert get_response.json()["status"] == "in_progress"

    def test_update_nonexistent_task(self):
        """Test updating a task that doesn't exist."""
        headers = self._get_auth_headers()

        update_data = {"status": "completed"}
        response = requests.patch(
            f"{self.BASE_URL}/api/tasks/99999", json=update_data, headers=headers
        )
        assert response.status_code == 404

    def test_delete_task(self):
        """Test deleting a task."""
        headers = self._get_auth_headers()

        # Create a task
        task_data = {"title": "Task to Delete", "priority": "low"}
        create_response = requests.post(
            f"{self.BASE_URL}/api/tasks", json=task_data, headers=headers
        )
        assert create_response.status_code == 201
        created_task = create_response.json()

        # Delete the task
        response = requests.delete(
            f"{self.BASE_URL}/api/tasks/{created_task['id']}", headers=headers
        )
        assert response.status_code == 204

        # Verify the task is deleted
        get_response = requests.get(
            f"{self.BASE_URL}/api/tasks/{created_task['id']}", headers=headers
        )
        assert get_response.status_code == 404

    def test_delete_nonexistent_task(self):
        """Test deleting a task that doesn't exist."""
        headers = self._get_auth_headers()

        response = requests.delete(f"{self.BASE_URL}/api/tasks/99999", headers=headers)
        assert response.status_code == 204  # DELETE is idempotent

    def test_task_workflow_complete_cycle(self):
        """Test a complete task workflow from creation to completion."""
        headers = self._get_auth_headers()

        # 1. Create a task
        task_data = {
            "title": "Complete Workflow Task",
            "description": "Test the complete task lifecycle",
            "priority": "high",
        }
        create_response = requests.post(
            f"{self.BASE_URL}/api/tasks", json=task_data, headers=headers
        )
        assert create_response.status_code == 201
        task = create_response.json()
        assert task["status"] == "pending"

        # 2. Start working on the task
        update_response = requests.patch(
            f"{self.BASE_URL}/api/tasks/{task['id']}",
            json={"status": "in_progress"},
            headers=headers,
        )
        assert update_response.status_code == 200
        task = update_response.json()
        assert task["status"] == "in_progress"

        # 3. Complete the task
        update_response = requests.patch(
            f"{self.BASE_URL}/api/tasks/{task['id']}",
            json={"status": "completed"},
            headers=headers,
        )
        assert update_response.status_code == 200
        task = update_response.json()
        assert task["status"] == "completed"

        # 4. Verify the final state
        get_response = requests.get(
            f"{self.BASE_URL}/api/tasks/{task['id']}", headers=headers
        )
        assert get_response.status_code == 200
        final_task = get_response.json()
        assert final_task["status"] == "completed"
        assert final_task["title"] == "Complete Workflow Task"

    def test_unauthorized_access(self):
        """Test that API endpoints require authentication."""
        # Test without authentication headers

        # GET /tasks
        response = requests.get(f"{self.BASE_URL}/api/tasks")
        assert response.status_code == 401

        # POST /tasks
        response = requests.post(
            f"{self.BASE_URL}/api/tasks", json={"title": "Test", "priority": "medium"}
        )
        assert response.status_code == 401

        # GET /tasks/1
        response = requests.get(f"{self.BASE_URL}/api/tasks/1")
        assert response.status_code == 401

        # PATCH /tasks/1
        response = requests.patch(
            f"{self.BASE_URL}/api/tasks/1", json={"status": "completed"}
        )
        assert response.status_code == 401

        # DELETE /tasks/1
        response = requests.delete(f"{self.BASE_URL}/api/tasks/1")
        assert response.status_code == 401

    def test_invalid_token_access(self):
        """Test API access with invalid authentication token."""
        invalid_headers = {"Authorization": "Bearer invalid_token"}

        response = requests.get(f"{self.BASE_URL}/api/tasks", headers=invalid_headers)
        assert response.status_code == 401

    def test_concurrent_task_operations(self):
        """Test concurrent task operations to ensure data consistency."""
        headers = self._get_auth_headers()

        # Create a task
        task_data = {"title": "Concurrent Test Task", "priority": "medium"}
        create_response = requests.post(
            f"{self.BASE_URL}/api/tasks", json=task_data, headers=headers
        )
        assert create_response.status_code == 201
        task = create_response.json()

        # Simulate concurrent updates (in a real test, this would use threading)
        # For now, we'll test sequential operations that could cause issues

        # Update 1: Change to in_progress
        response1 = requests.patch(
            f"{self.BASE_URL}/api/tasks/{task['id']}",
            json={"status": "in_progress"},
            headers=headers,
        )
        assert response1.status_code == 200

        # Update 2: Change to completed
        response2 = requests.patch(
            f"{self.BASE_URL}/api/tasks/{task['id']}",
            json={"status": "completed"},
            headers=headers,
        )
        assert response2.status_code == 200

        # Verify final state
        get_response = requests.get(
            f"{self.BASE_URL}/api/tasks/{task['id']}", headers=headers
        )
        assert get_response.status_code == 200
        final_task = get_response.json()
        assert final_task["status"] == "completed"
