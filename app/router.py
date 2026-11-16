from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Task
from app.schemas import TaskCreate, TaskOut, TaskPage
from app.service import create_task_service, list_tasks_service

router = APIRouter(
    prefix="/tasks",
    tags=["tasks"],
)


@router.post(
    "/",
    response_model=TaskOut,
    status_code=201,
)
def create_task(
    payload: TaskCreate,
    db: Session = Depends(get_db),
) -> Task:
    return create_task_service(db, payload)


@router.get(
    "/",
    response_model=TaskPage,
    status_code=200,
)
def get_tasks(
    db: Session = Depends(get_db),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    status: Literal["todo", "in_progress", "done"] | None = Query(default=None),
    priority: Literal["low", "medium", "high"] | None = Query(default=None),
    due_date: date | None = Query(default=None),
) -> TaskPage:
    return list_tasks_service(
        db,
        skip=skip,
        limit=limit,
        status=status,
        priority=priority,
        due_date=due_date,
    )
