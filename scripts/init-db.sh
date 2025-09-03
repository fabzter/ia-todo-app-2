#!/bin/bash
# Database initialization script for development and testing

set -e

echo "Initializing database for development/testing..."

# Check if we're in a pipenv environment
if ! command -v pipenv &> /dev/null; then
    echo "Error: pipenv not found. Please install pipenv first."
    exit 1
fi

# Install dependencies if needed
if [ ! -d ".venv" ]; then
    echo "Installing dependencies..."
    pipenv install --dev
fi

# Run database migrations
echo "Running database migrations..."
pipenv run python scripts/migrate.py init

echo "Database initialization complete!"
echo "Current migration status:"
pipenv run python scripts/migrate.py current
