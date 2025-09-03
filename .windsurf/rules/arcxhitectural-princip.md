---
trigger: always_on
---

# Architectural Principles

This document defines the core architectural principles and patterns that must be followed during the development of this project. These principles are chosen to ensure a clean, maintainable, and testable codebase, in accordance with `NFR-QUAL-01`.

## 1. The Clean Architecture

The project will strictly adhere to the Clean Architecture pattern, as detailed in the `Architectural Blueprint` (PRD Section 4.1).

- **The Dependency Rule**: Source code dependencies must only point inwards. The `domain` layer is the center, followed by the `application` layer, and finally the `infrastructure` layer. The `domain` and `application` layers must never import from or have any knowledge of the `infrastructure` layer.

- **Layer Responsibilities**:
    - **Domain**: Contains enterprise-wide business rules and entities (e.g., the `Task` object). It is the most stable and framework-independent part of the application.
    - **Application**: Contains application-specific business rules and use cases (e.g., `TaskService`). It orchestrates the domain entities to perform tasks. It defines interfaces that the infrastructure layer must implement (e.g., `TaskRepository`).
    - **Infrastructure**: Contains all external concerns: frameworks, databases, UI, etc. It implements the interfaces defined by the application layer and is the most volatile part of the system.

## 2. Dependency Injection (DI)

To comply with the Dependency Rule, we will use Dependency Injection. Instead of application-layer components instantiating infrastructure-layer components directly, their dependencies will be "injected" at runtime.

- **Practical Application**: In our FastAPI application, repository implementations will be injected into the application service layer. This makes the services independent of any specific database implementation and highly testable.

    ```python
    # Example of injecting a repository into a service

    # application/task_service.py
    def get_all_tasks(repo: TaskRepository) -> List[Task]:
        return repo.get_all_tasks()

    # infrastructure/web.py
    @router.get("/tasks")
    def read_tasks(repo: TaskRepository = Depends(get_sqlite_repo)):
        return task_service.get_all_tasks(repo=repo)
    ```

## 3. SOLID Principles

All code should strive to follow the SOLID principles.

- **(S)ingle Responsibility Principle**: A class or module should have only one reason to change. For example, the `Persistence` component is responsible only for data storage, while the `TaskService` is responsible only for the logic of managing tasks.
- **(O)pen/Closed Principle**: Software entities should be open for extension but closed for modification. Using repository interfaces allows us to add new database implementations (e.g., for PostgreSQL) without modifying the application service layer.
- **(L)iskov Substitution Principle**: Subtypes must be substitutable for their base types. Any implementation of `TaskRepository` must behave exactly as the interface contract specifies.
- **(I)nterface Segregation Principle**: Clients should not be forced to depend on interfaces they do not use. Our repository interfaces will be kept small and focused on specific needs (e.g., `TaskRepository`, `AuthRepository`).
- **(D)ependency Inversion Principle**: High-level modules should not depend on low-level modules. Both should depend on abstractions. This is the core tenet of the Clean Architecture and is achieved through our use of repository interfaces.
