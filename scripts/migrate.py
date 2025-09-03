#!/usr/bin/env python3
"""Database migration CLI script."""

import argparse
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from infrastructure.logging_config import get_logger, setup_logging
from infrastructure.persistence.migration_manager import migration_manager

setup_logging()
logger = get_logger(__name__)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description="Database migration management")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Create migration
    create_parser = subparsers.add_parser("create", help="Create a new migration")
    create_parser.add_argument("message", help="Migration message")
    create_parser.add_argument(
        "--no-autogenerate",
        action="store_true",
        help="Don't auto-generate migration from model changes",
    )

    # Upgrade database
    upgrade_parser = subparsers.add_parser("upgrade", help="Upgrade database")
    upgrade_parser.add_argument(
        "revision", nargs="?", default="head", help="Target revision (default: head)"
    )

    # Downgrade database
    downgrade_parser = subparsers.add_parser("downgrade", help="Downgrade database")
    downgrade_parser.add_argument("revision", help="Target revision")

    # Current revision
    subparsers.add_parser("current", help="Show current revision")

    # Migration history
    subparsers.add_parser("history", help="Show migration history")

    # Initialize database
    subparsers.add_parser("init", help="Initialize database with all migrations")

    # Reset database
    reset_parser = subparsers.add_parser(
        "reset", help="Reset database (WARNING: destroys all data)"
    )
    reset_parser.add_argument(
        "--force", action="store_true", help="Force reset without confirmation"
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    try:
        if args.command == "create":
            autogenerate = not args.no_autogenerate
            revision_id = migration_manager.create_migration(args.message, autogenerate)
            print(f"Created migration: {revision_id}")

        elif args.command == "upgrade":
            migration_manager.upgrade_database(args.revision)
            print(f"Database upgraded to {args.revision}")

        elif args.command == "downgrade":
            migration_manager.downgrade_database(args.revision)
            print(f"Database downgraded to {args.revision}")

        elif args.command == "current":
            current = migration_manager.get_current_revision()
            if current:
                print(f"Current revision: {current}")
            else:
                print("No migration history found")

        elif args.command == "history":
            history = migration_manager.get_migration_history()
            for line in history:
                if line.strip():
                    print(line)

        elif args.command == "init":
            migration_manager.initialize_database()
            print("Database initialized")

        elif args.command == "reset":
            confirm = (
                "yes"
                if args.force
                else input("This will destroy all data. Type 'yes' to confirm: ")
            )
            if confirm.lower() == "yes":
                migration_manager.reset_database()
                print("Database reset complete")
            else:
                print("Reset cancelled")

    except Exception as e:
        logger.error(f"Migration command failed: {e}")
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
