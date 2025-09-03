from fastapi import APIRouter, FastAPI
from fastapi.staticfiles import StaticFiles

# Removed dependency injector container - using simplified DI approach
from infrastructure.logging_config import get_logger, setup_logging
from infrastructure.web import api as task_api
from infrastructure.web import auth_router

# Initialize structured logging
setup_logging()
logger = get_logger(__name__)

# Database initialization is now handled by Docker entrypoint script
# This ensures migrations run before the application starts
logger.info("Database initialization handled by deployment process")

# Dependency injection is handled via FastAPI dependencies
logger.info("Application dependencies configured")

app = FastAPI(
    title="Clean Architecture To-Do App",
    description="A To-Do app demonstrating Clean Architecture principles with FastAPI.",
    version="0.1.0",
)

api_router = APIRouter(prefix="/api")
api_router.include_router(auth_router.router, prefix="/auth", tags=["auth"])
api_router.include_router(task_api.router, tags=["tasks"])

app.include_router(api_router)

app.mount("/", StaticFiles(directory="static", html=True), name="static")
