from sqlalchemy.orm import Session
from sqlalchemy import select , func
from app.models import Task , User
from app.schemas import TaskCreate

from datetime import date

def create_task(
        db : Session,
        task_data : TaskCreate,
        user_id : int,
) -> Task:
    task_values = task_data.model_dump()
    new_task = Task(**task_values , user_id = user_id)  #** 是将字典中的字段展开为关键字参数

    db.add(new_task)
    db.flush()
    
    return new_task

def list_tasks(
        db : Session,
        user_id : int,
        skip : int = 0,
        limit : int = 10,
        status : str | None = None,
        priority : str | None = None,
        due_date : date | None = None,
) -> list[Task]:
    stmt = select(Task).where(Task.user_id == user_id)
    if status is not None:
        stmt = stmt.where(Task.status == status)

    if priority is not None:
        stmt = stmt.where(Task.priority == priority)
    if due_date is not None:
        stmt = stmt.where(Task.due_date == due_date)

    stmt = stmt.order_by(Task.id).offset(skip).limit(limit)
    return list(db.scalars(stmt).all())

def count_tasks(
        db : Session,
        user_id : int,
        status : str | None = None,
        priority : str | None = None,
        due_date : date | None = None,
) -> int:
    stmt = select(func.count()).select_from(Task).where(Task.user_id == user_id)
    
    if status is not None:
        stmt = stmt.where(Task.status == status)
        
    if priority is not None:
        stmt = stmt.where(Task.priority == priority)
    if due_date is not None:
        stmt = stmt.where(Task.due_date == due_date)

    return db.scalar(stmt) or 0

def get_task_by_id(
        db : Session,
        task_id : int,
        user_id : int,
) -> Task | None:
    stmt = select(Task).where(Task.id == task_id , Task.user_id == user_id)

    return db.scalar(stmt)

def update_task(
        db: Session,
        task: int,
        update_data : dict,
) -> Task:
    for field_name, value in update_data.items():
        setattr(task, field_name, value)

    db.flush()
    
    return task

def delete_task(
        db : Session,
        task : Task
) ->None:
    db.delete(task)
    db.flush()

def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)


def get_user_by_email(
        db : Session,
        email : str
) -> User | None:
    stmt = select(User).where(User.email == email)
    return db.scalar(stmt)

def create_user(
        db : Session,
        email : str,
        hashed_password : str
) -> User:
    user = User(
        email = email,
        hashed_password = hashed_password
    )

    db.add(user)
    db.flush()

    return user

def get_user_by_id(
        db : Session,
        user_id : int,
) -> User | None:
    stmt =select(User).where(User.id == user_id)

    return db.get(User , user_id)

    
def count_users_tasks(
        db : Session,
        user_id : int,
) -> int:
    stmt = select(func.count(Task.id)).where(Task.user_id == user_id)

    result = db.scalar(stmt)
    return result

def count_tasks_by_status(
        db : Session,
        user_id : int,
        status : str
)-> int:
    stmt = select(func.count(Task.id)).where(
        Task.user_id == user_id,
        Task.status == status
    )

    result = db.scalar(stmt)
    return result

def group_tasks_by_status(
        db : Session,
        user_id : int,
) -> dict[str , int]:
    stmt = select(
        Task.status,
        func.count(Task.id)
        ).where(
            Task.user_id == user_id
            ).group_by(
                Task.status
            )

    result = db.execute(stmt).all()
    return dict(result)

def group_tasks_by_priority(
        db : Session,
        user_id : int
) -> dict[str , int]:
    stmt = select(
        Task.priority,
        func.count(Task.id)
    ).where(
        Task.user_id == user_id
    ).group_by(
        Task.priority
    )

    result = db.execute(stmt).all()
    return dict(result)

def count_overdue_tasks(
        db : Session,
        user_id : int
) -> int:
    today = date.today()

    stmt = select(
        func.count(Task.id)
    ).where(
        Task.user_id == user_id,
        Task.due_date.is_not(None),
        Task.due_date < today,
        Task.status != "done"

    )

    result = db.scalar(stmt)
    return result