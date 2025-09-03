from fastapi import APIRouter

from infrastructure.web import auth_router, task_router

router = APIRouter()

router.include_router(auth_router.router, prefix="/auth", tags=["auth"])
router.include_router(task_router.router, prefix="/tasks", tags=["tasks"])
