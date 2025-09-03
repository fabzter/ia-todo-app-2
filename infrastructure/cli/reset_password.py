#!/usr/bin/env python3
"""
Command-line script to reset the administrator password.
Usage: python infrastructure/cli/reset_password.py
"""

import argparse
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from infrastructure.persistence.database import SessionLocal
from infrastructure.persistence.sqlite_auth_repository import SqliteAuthRepository
from infrastructure.security.password_manager import PasswordManager


def reset_password(new_password: str):
    """Reset the application password."""
    print("=== TODO App Password Reset ===")

    if len(new_password) < 8:
        print("Error: Password must be at least 8 characters long.")
        return 1

    try:
        # Initialize database session
        session = SessionLocal()

        # Initialize repositories and services
        auth_repo = SqliteAuthRepository(session)
        password_manager = PasswordManager()
        hashed_password = password_manager.get_password_hash(new_password)

        # Check if user exists
        existing_user = auth_repo.get_user()
        if existing_user:
            # Update existing user's password
            existing_user.password_hash = hashed_password
            print("✓ Password updated successfully!")
        else:
            # Create new user
            auth_repo.save_user(hashed_password)
            print("✓ New user created successfully!")

        # Commit changes
        session.commit()

        print("✓ Password reset successfully!")
        print("You can now log in with your new password.")
        return 0

    except Exception as e:
        print(f"Error: Failed to reset password: {e}")
        if "session" in locals():
            session.rollback()
        return 1

    finally:
        if "session" in locals():
            session.close()


def main():
    """Main entry point for CLI usage."""
    parser = argparse.ArgumentParser(description="Reset the administrator password.")
    parser.add_argument(
        "password", type=str, help="The new password (minimum 8 characters)."
    )
    args = parser.parse_args()

    sys.exit(reset_password(args.password))


if __name__ == "__main__":
    main()
