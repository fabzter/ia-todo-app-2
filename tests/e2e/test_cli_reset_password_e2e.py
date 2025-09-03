"""E2E tests for the CLI password reset script."""

import os
import subprocess
import tempfile
from pathlib import Path


class TestPasswordResetE2E:
    """E2E test cases for the password reset CLI script."""

    def test_cli_script_executable_and_help(self):
        """Test that the CLI script is executable and shows help."""
        script_path = (
            Path(__file__).parent.parent.parent
            / "infrastructure"
            / "cli"
            / "reset_password.py"
        )

        assert script_path.exists(), f"CLI script not found at {script_path}"
        os.chmod(script_path, 0o755)

        # Test that help message is shown
        result = subprocess.run(
            ["python", str(script_path), "-h"],
            capture_output=True,
            text=True,
            cwd=script_path.parent.parent.parent,
        )

        assert result.returncode == 0, f"Help command failed: {result.stderr}"
        assert "usage: reset_password.py" in result.stdout
        assert "Reset the administrator password." in result.stdout

    def test_cli_script_with_test_database(self):
        """Test the CLI script with a temporary test database."""
        script_path = (
            Path(__file__).parent.parent.parent
            / "infrastructure"
            / "cli"
            / "reset_password.py"
        )
        project_root = script_path.parent.parent.parent

        with tempfile.TemporaryDirectory() as temp_dir:
            test_db_path = Path(temp_dir) / "test_todo.db"

            env = os.environ.copy()
            env["DATABASE_URL"] = f"sqlite:///{test_db_path}"

            # First, initialize the database by running the migration script
            migrate_script_path = project_root / "scripts" / "migrate.py"
            init_result = subprocess.run(
                ["python", str(migrate_script_path), "init"],
                capture_output=True,
                text=True,
                cwd=project_root,
                env=env,
            )
            assert (
                init_result.returncode == 0
            ), f"DB initialization failed: {init_result.stderr}"
            assert "Database initialized" in init_result.stdout

            # Now, run the CLI script with a valid password argument
            result = subprocess.run(
                ["python", str(script_path), "validpassword123"],
                capture_output=True,
                text=True,
                cwd=project_root,
                env=env,
            )

            assert (
                result.returncode == 0
            ), f"Script failed: {result.stdout} {result.stderr}"
            assert "Password reset successfully!" in result.stdout
            assert "Traceback" not in result.stderr

    def test_password_validation_in_cli(self):
        """Test password validation through the actual CLI."""
        script_path = (
            Path(__file__).parent.parent.parent
            / "infrastructure"
            / "cli"
            / "reset_password.py"
        )
        project_root = script_path.parent.parent.parent

        with tempfile.TemporaryDirectory() as temp_dir:
            test_db_path = Path(temp_dir) / "test_todo.db"

            env = os.environ.copy()
            env["DATABASE_URL"] = f"sqlite:///{test_db_path}"

            # Test with password too short
            result = subprocess.run(
                ["python", str(script_path), "short"],
                capture_output=True,
                text=True,
                cwd=project_root,
                env=env,
            )

            assert result.returncode == 1
            assert "Password must be at least 8 characters long" in result.stdout
