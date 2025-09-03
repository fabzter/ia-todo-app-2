from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from infrastructure.di_container import get_task_service
from infrastructure.persistence.database import get_db
from infrastructure.web.auth_router import get_current_user
from infrastructure.web.mappers import TaskWebMapper
from infrastructure.web.models import TaskCreate, TaskInDB, TaskUpdate

router = APIRouter()


@router.post(
    "",
    response_model=TaskInDB,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(get_current_user)],
)
def create_task(task: TaskCreate, session: Session = Depends(get_db)) -> TaskInDB:
    service = get_task_service(session)
    created_task = service.create_task(
        title=task.title, description=task.description, priority=task.priority
    )
    return TaskWebMapper.to_web_model(created_task)


@router.get("", response_model=List[TaskInDB], dependencies=[Depends(get_current_user)])
def read_tasks(session: Session = Depends(get_db)) -> List[TaskInDB]:
    service = get_task_service(session)
    tasks = service.get_all_tasks()
    return TaskWebMapper.to_web_models(tasks)


@router.get(
    "/{task_id}",
    response_model=TaskInDB,
    dependencies=[Depends(get_current_user)],
)
def read_task(task_id: int, session: Session = Depends(get_db)) -> TaskInDB:
    service = get_task_service(session)
    task = service.get_task_by_id(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskWebMapper.to_web_model(task)


@router.patch(
    "/{task_id}",
    response_model=TaskInDB,
    dependencies=[Depends(get_current_user)],
)
def update_task(
    task_id: int,
    task_update: TaskUpdate,
    session: Session = Depends(get_db),
) -> TaskInDB:
    service = get_task_service(session)
    updated_task = service.update_task(
        task_id=task_id,
        title=task_update.title,
        description=task_update.description,
        status=task_update.status,
    )
    if updated_task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskWebMapper.to_web_model(updated_task)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(get_current_user)],
)
def delete_task(task_id: int, session: Session = Depends(get_db)) -> None:
    service = get_task_service(session)
    service.delete_task(task_id)
    return None
