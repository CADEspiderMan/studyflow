from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.models import Task

from app.database import get_db
from app.schemas import TaskCreate, TaskOut
from app.service import create_task_service

router = APIRouter(
    prefix = "/tasks",
    tags = ["tasks"]
)

@router.post(
    "/",
    response_model = TaskOut,
    status_code = status.HTTP_201_CREATED 
)

def create_task(
    payload : TaskCreate,
    db : Session = Depends(get_db)
) -> Task:
    task = create_task_service(db , payload)
    return task