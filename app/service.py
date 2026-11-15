from sqlalchemy.orm import Session

from app.models import Task
from app.schemas import TaskCreate
from app.repository import create_task

def create_task_service(
        db : Session,
        task_data : TaskCreate
) -> Task:
    task = create_task(
        db,
        task_data
    )

    db.commit()
    db.refresh(task)

    try:
        return task
    except Exception:
        db.rollback()
        raise