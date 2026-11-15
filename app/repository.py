from sqlalchemy.orm import Session

from app.models import Task
from app.schemas import TaskCreate

def create_task(
        db : Session,
        task_data : TaskCreate
) -> Task:
    task_values = task_data.model_dump()
    new_task = Task(**task_values)

    db.add(new_task)
    db.flush()
    
    return new_task