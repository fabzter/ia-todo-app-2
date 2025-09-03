---
trigger: always_on
---

# Coding Standards

This document provides a tactical guide for code quality, style, and organization. Adherence to these standards is mandatory to ensure a clean and consistent codebase, as required by `NFR-QUAL-01`.

## 1. Code Formatting and Linting

Code quality will be enforced automatically using `ruff`.

- **Formatting**: All Python code **must** be formatted using `ruff format .`. This is not optional and should be run before any code is committed.
- **Linting**: All Python code **must** pass `ruff check .` with zero errors, using the default rule set. Ruff combines the functionality of many tools like Flake8, isort, and pyupgrade.

These checks will be integrated into a pre-commit hook to prevent non-compliant code from entering the main branch.

## 2. Naming Conventions

- **Python Modules**: `snake_case` (e.g., `task_service.py`).
- **Python Classes**: `PascalCase` (e.g., `SqliteTaskRepository`).
- **Functions and Variables**: `snake_case` (e.g., `get_all_tasks`).
- **Constants**: `UPPER_SNAKE_CASE` (e.g., `MAX_LOGIN_ATTEMPTS = 10`).
- **JavaScript Files**: `camelCase` (e.g., `apiClient.js`, `taskCard.js`).
- **JavaScript Functions**: `camelCase` (e.g., `getTasks`).

## 3. Code Organization (Backend)

The backend directory structure must follow the Clean Architecture layers:

```
/
├── domain/
│   └── task.py         # Core entities and domain-specific business rules
├── application/
│   ├── services/       # Use case implementations (e.g., task_service.py)
│   └── repositories/   # Abstract repository interfaces (e.g., task_repository.py)
├── infrastructure/
│   ├── web/            # FastAPI routers, request/response models (Pydantic)
│   ├── persistence/    # Concrete repository implementations (e.g., sqlite_task_repository.py)
│   └── security/       # Password hashing, JWT generation
└── main.py             # Application entrypoint, DI setup
```

## 4. Code Organization (Frontend)

The frontend assets will be organized to maintain a separation of concerns:

```
/static/
├── js/
│   ├── components/     # Reusable Alpine.js components (e.g., taskCard.js)
│   └── apiClient.js    # Centralized API communication client
└── styles/
    └── main.css        # Any custom styles supplementing Pico.css
```

## 5. Configuration Management

- **No Hardcoded Secrets**: No secrets (like a JWT secret key) should be hardcoded in the source code. Configuration should be loaded from environment variables. FastAPI's `pydantic-settings` can be used for this.
- **Example**: A `Settings` object should be created to manage configuration loaded from the environment.

## 6. Error Handling & Logging

- **Use Custom Exceptions**: For business logic errors, define custom exceptions in the `domain` or `application` layer (e.g., `TaskNotFoundError`). The `infrastructure` layer (FastAPI) will be responsible for catching these and mapping them to appropriate HTTP status codes.
- **Structured Logging**: Use standard Python `logging` configured to output structured logs (e.g., JSON) to `stdout`. This is crucial for a containerized application.
