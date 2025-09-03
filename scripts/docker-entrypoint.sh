#!/bin/bash
set -e

echo "Starting Todo App with automatic database migrations..."

# Run database migrations
echo "Running database migrations..."
python scripts/migrate.py init

# Check migration status
echo "Checking migration status..."
python scripts/migrate.py current

# Start the application
echo "Starting FastAPI application..."
exec uvicorn main:app --host 0.0.0.0 --port 8000
