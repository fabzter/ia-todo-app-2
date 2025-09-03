#!/bin/bash

# Script to run E2E tests with Docker Compose
# This provides a clean, isolated environment for testing

set -e

echo "🧪 Starting E2E Test Suite with Docker Compose"

# Change to project directory
cd "$(dirname "$0")/.."

# Clean up any existing test containers
echo "🧹 Cleaning up existing test containers..."
docker-compose -f docker-compose.test.yml down -v --remove-orphans 2>/dev/null || true

# Build and start test environment
echo "🏗️  Building and starting test environment..."
docker-compose -f docker-compose.test.yml up --build -d

# Wait for service to be healthy
echo "⏳ Waiting for service to be ready..."
timeout 120 bash -c 'until curl -f http://localhost:8001/api/auth/status >/dev/null 2>&1; do sleep 2; done'

if [ $? -eq 0 ]; then
    echo "✅ Service is ready!"
    
    # Run the E2E tests
    echo "Running E2E tests..."
    pipenv run python -m pytest tests/e2e/ -v --tb=short
    
    TEST_EXIT_CODE=$?
else
    echo "❌ Service failed to start within timeout"
    echo "📋 Container logs:"
    docker-compose -f docker-compose.test.yml logs
    TEST_EXIT_CODE=1
fi

# Cleanup
echo "🧹 Cleaning up test environment..."
docker-compose -f docker-compose.test.yml down -v --remove-orphans

if [ $TEST_EXIT_CODE -eq 0 ]; then
    echo "🎉 All E2E tests passed!"
else
    echo "💥 Some E2E tests failed"
fi

exit $TEST_EXIT_CODE
