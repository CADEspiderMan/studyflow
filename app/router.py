from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, Query, status , HTTPException , Response

from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Task
from app.schemas import TaskCreate, TaskOut, TaskPage , TaskUpdate
from app.service import (
    create_task_service, 
    list_tasks_service, 
    get_task_service, 
    update_task_service,
    delete_task_service,

    )
from app.exceptions import TaskNotFoundError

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


@router.get("/", response_model=TaskPage)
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


@router.get(
    "/{task_id}",
    response_model = TaskOut
)
def get_task(
    task_id : int,
    db : Session = Depends(get_db),
):
    return get_task_service(db , task_id)


@router.patch(
    "/{task_id}",
    response_model = TaskOut
)
def patch_task(
    task_id : int,
    payload : TaskUpdate,
    db : Session = Depends(get_db)
):
    
    task = update_task_service(db , task_id , payload)
    return task
    

@router.delete(
    "/{task_id}"
)
def remove_task(
    task_id : int,
    db : Session = Depends(get_db)
):

    delete_task_service(db , task_id)

    return Response(status_code=204)

    
