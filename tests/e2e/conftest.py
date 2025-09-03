"""Configuration and fixtures for E2E tests."""

import subprocess

import pytest


@pytest.fixture(scope="function")
def clean_database():
    """Clean the database by running the reset script inside the container."""
    # The run-e2e-tests.sh script ensures this is run from the project root.
    compose_file = "docker-compose.test.yml"

    command = [
        "docker-compose",
        "-f",
        compose_file,
        "exec",
        "-T",
        "todo-app-test",
        "python",
        "scripts/migrate.py",
        "reset",
        "--force",
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=False,  # Don't raise exception, just check the result
    )

    if result.returncode != 0:
        raise RuntimeError(f"Failed to clean database: {result.stdout} {result.stderr}")

    # The IP lockout state is disabled via an environment variable in the test compose file,
    # so no need to clear it here.
    yield
