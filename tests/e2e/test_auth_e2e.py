"""End-to-end tests for authentication functionality."""


import pytest
import requests


class TestAuthenticationE2E:
    """End-to-end tests for authentication API."""

    BASE_URL = "http://localhost:8001"

    @pytest.fixture(autouse=True)
    def cleanup_after_test(self, clean_database):
        """Cleanup after each test."""
        yield
        # Clean database and IP lockout state handled by clean_database fixture

    def test_auth_status_no_user(self):
        """Test auth status when no user exists."""
        # This test assumes a fresh state - may need manual cleanup
        response = requests.get(f"{self.BASE_URL}/api/auth/status")
        assert response.status_code == 200

        data = response.json()
        # Note: This might be True if user already exists from previous tests
        assert "user_exists" in data

    def test_user_setup_success(self):
        """Test successful user setup."""
        response = requests.post(
            f"{self.BASE_URL}/api/auth/setup",
            json={"username": "admin", "password": "SecurePassword123!"},
        )
        # User setup returns 201 for creation, not 200
        assert response.status_code == 201

        data = response.json()
        assert data["message"] == "User setup successful."

    def test_user_setup_weak_password(self):
        """Test user setup with weak password."""
        response = requests.post(
            f"{self.BASE_URL}/api/auth/setup", json={"password": "weak"}
        )
        assert response.status_code == 422

        data = response.json()
        assert "detail" in data

    def test_user_setup_already_exists(self):
        """Test user setup when user already exists."""
        # First, ensure a user exists by trying to create one
        setup_data = {"password": "test123456"}
        requests.post(f"{self.BASE_URL}/api/auth/setup", json=setup_data)

        # Try to create another user
        response = requests.post(f"{self.BASE_URL}/api/auth/setup", json=setup_data)
        assert response.status_code == 400

        data = response.json()
        assert "already exists" in data["detail"].lower()

    def test_login_success(self):
        """Test successful login."""
        # Ensure user exists
        setup_data = {"password": "test123456"}
        requests.post(f"{self.BASE_URL}/api/auth/setup", json=setup_data)

        # Login
        login_data = {"password": "test123456"}
        response = requests.post(f"{self.BASE_URL}/api/auth/login", json=login_data)

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

        # Verify token is valid by making an authenticated request
        headers = {"Authorization": f"Bearer {data['access_token']}"}

        tasks_response = requests.get(f"{self.BASE_URL}/api/tasks", headers=headers)
        assert tasks_response.status_code == 200

    def test_login_wrong_password(self):
        """Test login with wrong password."""
        # First setup a user
        requests.post(
            f"{self.BASE_URL}/api/auth/setup", json={"password": "correctpassword123"}
        )

        # Try to login with wrong password
        response = requests.post(
            f"{self.BASE_URL}/api/auth/login", json={"password": "wrongpassword"}
        )
        assert response.status_code == 401

        data = response.json()
        assert "invalid credentials" in data["detail"].lower()

    def test_login_no_user(self):
        """Test login when no user exists."""
        # This test would need a fresh database state
        login_data = {"password": "anypassword"}
        response = requests.post(f"{self.BASE_URL}/api/auth/login", json=login_data)

        # Should return 401 regardless of whether user exists or not (security)
        assert response.status_code == 401

    def test_token_validation(self):
        """Test token validation in protected endpoints."""
        # Ensure user exists and get token
        setup_data = {"password": "test123456"}
        requests.post(f"{self.BASE_URL}/api/auth/setup", json=setup_data)

        login_response = requests.post(
            f"{self.BASE_URL}/api/auth/login", json=setup_data
        )
        assert login_response.status_code == 200
        token = login_response.json()["access_token"]

        # Test valid token
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{self.BASE_URL}/api/tasks", headers=headers)
        assert response.status_code == 200

        # Test invalid token
        invalid_headers = {"Authorization": "Bearer invalid_token"}
        response = requests.get(f"{self.BASE_URL}/api/tasks", headers=invalid_headers)
        assert response.status_code == 401

        # Test malformed token
        malformed_headers = {"Authorization": "InvalidFormat"}
        response = requests.get(f"{self.BASE_URL}/api/tasks", headers=malformed_headers)
        assert response.status_code == 401

        # Test missing token
        response = requests.get(f"{self.BASE_URL}/api/tasks")
        assert response.status_code == 401

    def test_auth_workflow_complete(self):
        """Test complete authentication workflow."""
        # 1. Check initial status
        status_response = requests.get(f"{self.BASE_URL}/api/auth/status")
        assert status_response.status_code == 200

        # 2. Setup user (if not exists)
        setup_data = {"password": "workflow123"}
        setup_response = requests.post(
            f"{self.BASE_URL}/api/auth/setup", json=setup_data
        )
        # Should be 201 (created) or 400 (already exists)
        assert setup_response.status_code in [201, 400]

        # 3. Login
        login_response = requests.post(
            f"{self.BASE_URL}/api/auth/login", json=setup_data
        )
        assert login_response.status_code == 200
        token = login_response.json()["access_token"]

        # 4. Use token for authenticated operations
        headers = {"Authorization": f"Bearer {token}"}

        # Create a task
        task_data = {"title": "Auth Test Task", "priority": "medium"}
        create_response = requests.post(
            f"{self.BASE_URL}/api/tasks", json=task_data, headers=headers
        )
        assert create_response.status_code == 201

        # Get tasks
        get_response = requests.get(f"{self.BASE_URL}/api/tasks", headers=headers)
        assert get_response.status_code == 200
        tasks = get_response.json()
        assert len(tasks) >= 1
        assert any(task["title"] == "Auth Test Task" for task in tasks)

    def test_password_validation_edge_cases(self):
        """Test password validation edge cases."""
        test_cases = [
            ("", 422),  # Empty password
            ("a", 422),  # Too short
            ("ab", 422),  # Still too short
            ("abc", 422),  # Minimum length not met
            ("validpassword123", 201),  # Valid password
        ]

        for password, expected_status in test_cases:
            # Try to setup with different passwords
            setup_data = {"password": password}
            response = requests.post(f"{self.BASE_URL}/api/auth/setup", json=setup_data)

            # Note: If user already exists, we'll get 400 instead of the validation error
            if response.status_code == 400 and "already exists" in response.json().get(
                "detail", ""
            ):
                continue  # Skip this test case as user already exists

            assert (
                response.status_code == expected_status
            ), f"Password '{password}' should return {expected_status}"

    def test_concurrent_login_attempts(self):
        """Test multiple concurrent login attempts."""
        # Ensure user exists
        setup_data = {"password": "concurrent123"}
        requests.post(f"{self.BASE_URL}/api/auth/setup", json=setup_data)

        # Make multiple login requests
        responses = []
        for _ in range(5):
            response = requests.post(f"{self.BASE_URL}/api/auth/login", json=setup_data)
            responses.append(response)

        # All should succeed (no rate limiting implemented yet)
        for response in responses:
            assert response.status_code == 200
            assert "access_token" in response.json()

    def test_token_persistence_across_requests(self):
        """Test that tokens work consistently across multiple requests."""
        # Setup and login
        setup_data = {"password": "persistence123"}
        requests.post(f"{self.BASE_URL}/api/auth/setup", json=setup_data)

        login_response = requests.post(
            f"{self.BASE_URL}/api/auth/login", json=setup_data
        )
        assert login_response.status_code == 200
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Make multiple requests with the same token
        for i in range(10):
            response = requests.get(f"{self.BASE_URL}/api/tasks", headers=headers)
            assert response.status_code == 200, f"Request {i+1} failed"

            # Create and delete a task to test write operations
            task_response = requests.post(
                f"{self.BASE_URL}/api/tasks",
                json={"title": f"Test Task {i}", "priority": "low"},
                headers=headers,
            )
            assert task_response.status_code == 201

            task_id = task_response.json()["id"]
            delete_response = requests.delete(
                f"{self.BASE_URL}/api/tasks/{task_id}", headers=headers
            )
            assert delete_response.status_code == 204
