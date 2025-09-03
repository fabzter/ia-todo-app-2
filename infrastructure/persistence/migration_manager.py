"""Database migration management utilities."""

import subprocess
from pathlib import Path
from typing import Optional

from infrastructure.config import settings
from infrastructure.logging_config import get_logger

logger = get_logger(__name__)


class MigrationManager:
    """Manages database migrations using Alembic."""

    def __init__(self):
        self.project_root = Path(__file__).parent.parent.parent
        self.alembic_ini = self.project_root / "alembic.ini"

    def _run_alembic_command(self, command: list[str]) -> subprocess.CompletedProcess:
        """Run an alembic command and return the result."""
        # When running inside the container, the venv is already activated.
        # The `pipenv run` prefix is unnecessary and causes path errors.
        # Programmatically set the sqlalchemy.url to ensure migrations run against the correct DB.
        cmd = [
            "alembic",
            "-x",
            f"sqlalchemy.url={settings.DATABASE_URL}",
        ] + command
        logger.info(f"Running migration command: {' '.join(cmd)}")

        result = subprocess.run(
            cmd, cwd=self.project_root, capture_output=True, text=True
        )

        if result.returncode != 0:
            logger.error(f"Migration command failed: {result.stderr}")
            raise RuntimeError(f"Migration failed: {result.stderr}")

        logger.info(f"Migration command output: {result.stdout}")
        return result

    def create_migration(self, message: str, autogenerate: bool = True) -> str:
        """Create a new migration."""
        cmd = ["revision"]
        if autogenerate:
            cmd.append("--autogenerate")
        cmd.extend(["-m", message])

        result = self._run_alembic_command(cmd)

        # Extract revision ID from output
        for line in result.stdout.split("\n"):
            if "Generating" in line and "revision ID" in line:
                revision_id = line.split()[-1]
                logger.info(f"Created migration {revision_id}: {message}")
                return revision_id

        raise RuntimeError("Could not determine revision ID from alembic output")

    def upgrade_database(self, revision: str = "head") -> None:
        """Upgrade database to specified revision."""
        self._run_alembic_command(["upgrade", revision])
        logger.info(f"Database upgraded to {revision}")

    def downgrade_database(self, revision: str) -> None:
        """Downgrade database to specified revision."""
        self._run_alembic_command(["downgrade", revision])
        logger.info(f"Database downgraded to {revision}")

    def get_current_revision(self) -> Optional[str]:
        """Get current database revision."""
        try:
            result = self._run_alembic_command(["current"])
            for line in result.stdout.split("\n"):
                if line.strip() and not line.startswith("INFO"):
                    return line.strip()
            return None
        except RuntimeError:
            return None

    def get_migration_history(self) -> list[str]:
        """Get migration history."""
        result = self._run_alembic_command(["history"])
        return result.stdout.split("\n")

    def initialize_database(self) -> None:
        """Initialize database with all migrations."""
        logger.info("Initializing database with migrations")

        # Check if database exists and has tables
        current_rev = self.get_current_revision()

        if current_rev is None:
            logger.info("No migration history found, running all migrations")
            self.upgrade_database()
        else:
            logger.info(
                f"Database at revision {current_rev}, checking for pending migrations"
            )
            self.upgrade_database()

    def reset_database(self) -> None:
        """Reset database by downgrading to base and upgrading to head."""
        logger.warning("Resetting database - all data will be lost!")

        # Downgrade to base, which is an empty database.
        try:
            self.downgrade_database("base")
            logger.info("Database downgraded to base.")
        except RuntimeError as e:
            # This can fail if the database is already empty or doesn't exist, which is fine.
            logger.warning(f"Could not downgrade to base (might be a fresh DB): {e}")

        # Run all migrations to bring the database to the latest version.
        self.upgrade_database()
        logger.info("Database reset complete.")


# Global instance
migration_manager = MigrationManager()
