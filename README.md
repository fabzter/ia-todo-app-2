# IA To-Do App

A containerized to-do list application built with FastAPI, following Clean Architecture principles. Features JWT authentication, IP lockout security, structured logging, and a modern Alpine.js frontend.

## Features

- **JWT Authentication**: Secure user authentication with token-based access
- **IP Lockout**: Rate limiting for failed login attempts
- **Task Management**: Create, update, delete, and organize tasks with status tracking
- **Multiple Views**: Pending, Done, and Archived task views
- **Containerized**: Docker and Docker Compose for easy deployment
- **Comprehensive Testing**: Unit and E2E tests with containerized test environment

## Quick Start

### Using Docker (Recommended)

1. **Clone and start the application:**
   ```bash
   git clone <repository-url>
   cd ia-todo-app-2
   docker-compose up -d
   ```

2. **Access the application:**
   - Open your browser to http://localhost:8000
   - Complete the initial user setup
   - Start managing your tasks!

**Note:** Database migrations run automatically when the container starts, ensuring your database schema is always up-to-date.

### Development Setup

1. **Install dependencies**
   ```bash
   pipenv install --dev
   ```

2. **Initialize database**
   ```bash
   ./scripts/init-db.sh
   ```

3. **Start development server**
   ```bash
   pipenv run uvicorn main:app --reload
   ```

3. **Run the application with Docker (recommended)**
   ```bash
   docker-compose up --build
   ```

## Usage

### Initial Setup

1. **First-time setup**: Navigate to the application URL and create your admin account
2. **Password requirements**: Use a strong password (minimum 8 characters)

### Task Management

- **Create tasks**: Use the "Add Task" form
- **Update status**: Click on task status badges to change between Pending/Done/Archived
- **Edit tasks**: Click the edit button on any task
- **Delete tasks**: Click the delete button (with confirmation)
- **View filters**: Use navigation buttons to switch between Pending, Done, and Archived views

### API Endpoints

The application provides a REST API:

- `GET /api/auth/status` - Check if user exists
- `POST /api/auth/setup` - Initial user setup
- `POST /api/auth/login` - User authentication
- `GET /api/tasks` - Get all tasks
- `POST /api/tasks` - Create new task
- `GET /api/tasks/{id}` - Get specific task
- `PUT /api/tasks/{id}` - Update task
- `DELETE /api/tasks/{id}` - Delete task

API documentation available at `http://localhost:8000/docs`

## Administration

### Password Reset

Reset the admin password using the CLI tool:

```bash
# If running with Docker
docker-compose exec todo-app python infrastructure/cli/reset_password.py

# If running locally
pipenv run python infrastructure/cli/reset_password.py
```

### Environment Variables

Configure the application using environment variables:

- `JWT_SECRET_KEY`: Secret key for JWT token signing (required)
- `DATABASE_URL`: Database connection string (default: SQLite)
- `DISABLE_IP_LOCKOUT`: Set to "true" to disable IP lockout (for testing)

Example:
```bash
export JWT_SECRET_KEY="your-secret-key-here"
export DATABASE_URL="sqlite:///./todo.db"
```

## Testing

### Unit Tests

Run all unit tests:
```bash
pipenv run python -m pytest tests/ -v
```

Run specific test modules:
```bash
pipenv run python -m pytest tests/domain/ -v
pipenv run python -m pytest tests/application/ -v
pipenv run python -m pytest tests/infrastructure/ -v
```

### End-to-End Tests

Run E2E tests using the containerized environment:
```bash
./scripts/run-e2e-tests.sh
```

Or run individual E2E tests:
```bash
pipenv run python -m pytest tests/e2e/test_auth_e2e.py::TestAuthenticationE2E::test_user_setup_success -v
```

### Code Quality

Check code formatting and linting:
```bash
pipenv run ruff format .
pipenv run ruff check .
```

## Architecture

The application follows Clean Architecture principles:

```
├── domain/           # Core business entities and rules
├── application/      # Use cases and business logic
│   ├── services/     # Application services
│   └── repositories/ # Repository interfaces
├── infrastructure/   # External concerns
│   ├── web/          # FastAPI routers and models
│   ├── persistence/  # Database implementations
│   ├── security/     # Security implementations
│   └── cli/          # Command-line tools
├── static/           # Frontend assets
│   ├── js/           # Alpine.js components
│   └── styles/       # CSS styles
└── tests/            # Test suites
```

## Security

- **Password Hashing**: Secure password storage using bcrypt
- **JWT Tokens**: Stateless authentication with configurable expiration
- **IP Lockout**: Automatic lockout after failed login attempts (5 attempts, 15-minute lockout)
- **Input Validation**: Comprehensive request validation using Pydantic
- **CORS**: Configurable cross-origin resource sharing

## Logging

The application uses structured JSON logging for better observability:

```json
{
  "timestamp": "2025-09-02T21:03:25.814864Z",
  "level": "INFO",
  "logger": "main",
  "message": "Database tables initialized",
  "module": "main",
  "function": "<module>",
  "line": 17
}
```

## Troubleshooting

### Common Issues

1. **Port conflicts**: Change the port in `docker-compose.yml` if 8000 is in use
2. **Database issues**: Use `python scripts/migrate.py reset` to reset the database
3. **Permission errors**: Ensure Docker has proper permissions
4. **IP lockout**: Wait 15 minutes or restart the application to clear lockouts

### Development Issues

1. **Import errors**: Ensure you're in the pipenv environment
2. **Test failures**: Run tests individually to isolate issues
3. **Dependency issues**: Run `pipenv install --dev` to update dependencies
4. **Migration issues**: Use `python scripts/migrate.py current` to check migration status

### Database Management

The application uses a standardized migration system:

```bash
# Initialize database (development)
./scripts/init-db.sh

# Manual migration commands
python scripts/migrate.py init      # Initialize with all migrations
python scripts/migrate.py create "message"  # Create new migration
python scripts/migrate.py upgrade   # Apply pending migrations
python scripts/migrate.py current   # Show current revision
python scripts/migrate.py history   # Show migration history
python scripts/migrate.py reset     # Reset database (destroys data)
```

## Contributing

1. Follow the coding standards defined in `.windsurf/rules/`
2. Ensure all tests pass before submitting changes
3. Use conventional commit messages
4. Update documentation for new features

## License

This project is licensed under the MIT License.
