"""Integration tests for the CLI password reset script."""

from pathlib import Path
from unittest.mock import Mock, patch

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent.parent
import sys

sys.path.insert(0, str(project_root))

from infrastructure.cli.reset_password import reset_password


class TestPasswordResetCLI:
    """Integration test cases for the password reset CLI script."""

    @patch("builtins.print")
    def test_password_validation_too_short(self, mock_print):
        """Test that passwords shorter than 8 characters are rejected."""
        result = reset_password("short")
        assert result == 1
        error_calls = [
            str(call)
            for call in mock_print.call_args_list
            if "Password must be at least 8 characters long" in str(call)
        ]
        assert len(error_calls) >= 1

    @patch("builtins.print")
    def test_create_new_user_success(self, mock_print):
        """Test successful creation of new user."""
        with patch(
            "infrastructure.cli.reset_password.SessionLocal"
        ) as mock_session_local, patch(
            "infrastructure.cli.reset_password.SqliteAuthRepository"
        ) as mock_repo_class, patch(
            "infrastructure.cli.reset_password.PasswordManager"
        ) as mock_pm_class:
            mock_session = mock_session_local.return_value
            mock_session.__enter__.return_value = mock_session
            mock_repo = mock_repo_class.return_value
            mock_pm = mock_pm_class.return_value

            mock_repo.get_user.return_value = None  # No existing user
            mock_pm.get_password_hash.return_value = "hashed_newpassword123"

            # Execute
            result = reset_password("newpassword123")

            # Verify
            mock_pm.get_password_hash.assert_called_once_with("newpassword123")
            mock_repo.save_user.assert_called_once_with("hashed_newpassword123")
            mock_session.commit.assert_called_once()
            assert result == 0

    @patch("builtins.print")
    def test_update_existing_user_success(self, mock_print):
        """Test successful update of existing user password."""
        with patch(
            "infrastructure.cli.reset_password.SessionLocal"
        ) as mock_session_local, patch(
            "infrastructure.cli.reset_password.SqliteAuthRepository"
        ) as mock_repo_class, patch(
            "infrastructure.cli.reset_password.PasswordManager"
        ) as mock_pm_class:
            mock_session = mock_session_local.return_value
            mock_session.__enter__.return_value = mock_session
            mock_repo = mock_repo_class.return_value
            mock_pm = mock_pm_class.return_value

            mock_user = Mock()
            mock_repo.get_user.return_value = mock_user
            mock_pm.get_password_hash.return_value = "hashed_updatedpassword456"

            # Execute
            result = reset_password("updatedpassword456")

            # Verify
            mock_pm.get_password_hash.assert_called_once_with("updatedpassword456")
            assert mock_user.password_hash == "hashed_updatedpassword456"
            mock_session.commit.assert_called_once()
            assert result == 0

    @patch("builtins.print")
    def test_database_error_handling(self, mock_print):
        """Test that database errors are handled gracefully."""
        with patch(
            "infrastructure.cli.reset_password.SessionLocal"
        ) as mock_session_local, patch(
            "infrastructure.cli.reset_password.SqliteAuthRepository"
        ) as mock_repo_class, patch(
            "infrastructure.cli.reset_password.PasswordManager"
        ) as mock_pm_class:
            mock_session = mock_session_local.return_value
            mock_session.__enter__.return_value = mock_session
            mock_repo = mock_repo_class.return_value
            mock_pm = mock_pm_class.return_value

            mock_session.commit.side_effect = Exception("Database connection failed")
            mock_repo.get_user.return_value = None
            mock_pm.get_password_hash.return_value = "hashed_testpassword"

            # Execute
            result = reset_password("testpassword")

            # Verify error handling
            mock_session.rollback.assert_called_once()
            assert result == 1  # Should return error code

            # Check error message was printed
            error_calls = [
                str(call)
                for call in mock_print.call_args_list
                if "Failed to reset password" in str(call)
            ]
            assert len(error_calls) >= 1
