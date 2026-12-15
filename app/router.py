from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, Query, status , HTTPException , Response

from sqlalchemy.orm import Session
from app.dependencies import get_current_user

from app.database import get_db
from app.models import Task, User
from app.schemas import TaskCreate, TaskOut, TaskPage, TaskUpdate , TaskStats
from app.services.service import (
    create_task_service, 
    list_tasks_service, 
    get_task_service, 
    update_task_service,
    delete_task_service,
    get_task_by_id,
    get_task_stats_service
    )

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
    current_user: User = Depends(get_current_user),
) -> Task:
    return create_task_service(db, payload, user_id=current_user.id)


@router.get("/", response_model=TaskPage)
def get_tasks(
    db: Session = Depends(get_db),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    status: Literal["todo", "in_progress", "done"] | None = Query(default=None),
    priority: Literal["low", "medium", "high"] | None = Query(default=None),
    due_date: date | None = Query(default=None),
    current_user: User = Depends(get_current_user),
) -> TaskPage:
    return list_tasks_service(
        db,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        status=status,
        priority=priority,
        due_date=due_date,
    )

@router.get(
        "/stats",
        response_model = TaskStats
        )
def get_task_stats(
    db : Session = Depends(get_db),
    current_user: User = Depends(get_current_user),

):
    return get_task_stats_service(db, current_user.id)

@router.get(
    "/{task_id}",
    response_model = TaskOut
)
def get_task(
    task_id : int,
    db : Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_task_service(db , task_id, user_id=current_user.id)


@router.patch(
    "/{task_id}",
    response_model = TaskOut
)
def patch_task(
    task_id : int,
    payload : TaskUpdate,
    db : Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    
    task = update_task_service(db, task_id, user_id=current_user.id, payload=payload)
    return task
    

@router.delete(
    "/{task_id}"
)
def remove_task(
    task_id : int,
    db : Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    delete_task_service(db , task_id , user_id=current_user.id)

    return Response(status_code=204)

