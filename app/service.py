from sqlalchemy.orm import Session

from app.models import Task
from app.schemas import TaskCreate , TaskPage , TaskOut
from app.repository import create_task , list_tasks , count_tasks

from datetime import date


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

def list_tasks_service(
        db : Session,
        skip : int = 0,
        limit : int = 10,
        status : str | None = None,
        priority : str | None = None,
        due_date : date | None = None,
) -> TaskPage:
    tasks = list_tasks(
        db,
        skip = skip,
        limit=limit,
        status=status,
        priority=priority,
        due_date=due_date

    )

    total = count_tasks(db , status , priority , due_date)

    return TaskPage(
        items=tasks,
        total=total,
        skip=skip,
        limit=limit
    )




