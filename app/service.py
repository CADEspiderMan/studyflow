from sqlalchemy.orm import Session

from app.models import Task , User
from app.schemas import (
    TaskCreate,
    TaskPage,
    TaskOut,
    TaskUpdate,
    UserCreate,
    LoginRequest,
    TokenResponse,
)
from app.security import verify_password, create_access_token , hash_password
from app.repository import(
    create_task,
    list_tasks,
    count_tasks,
    get_task_by_id,
    update_task,
    delete_task,
    get_user_by_email,
    create_user
)

from datetime import date
from app.exceptions import (
    TaskNotFoundError,
    UserAlreadyExistsError,
    InvalidCredentialsError,
    InactiveUserError,
)
from sqlalchemy.exc import IntegrityError


import logging

logger = logging.getLogger(__name__)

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

def get_task_service(
        db : Session,
        task_id : int,
) -> Task:
    task = get_task_by_id(db , task_id)

    if task is None:
        raise TaskNotFoundError("id不存在")

    return task

def update_task_service(
        db : Session,
        task_id : int,
        payload : TaskUpdate,
) -> Task:
    task = get_task_by_id(db , task_id)

    if task is None:
        raise TaskNotFoundError("id不存在")

    try:
        update_data = payload.model_dump(exclude_unset=True)

        updated = update_task(db , task , update_data)

        db.commit()
        db.refresh(updated)

        return updated

    except Exception:
        db.rollback()
        raise

def delete_task_service(
        db : Session,
        task_id : int,
) -> None:
    try:
        task = get_task_by_id(db , task_id)
        if task is None:
            raise TaskNotFoundError("id不存在")

        delete_task(db , task)

        db.commit()

    except TaskNotFoundError:
        raise
    except Exception:
        db.rollback()
        logger.exception(
            "删除任务失败，task_id = %s",
            task_id,
        )
        raise

def register_user_service(
        db : Session,
        payload : UserCreate,
)-> User:
    try:
        if get_user_by_email(db , payload.email):
            raise UserAlreadyExistsError("邮箱已存在")

        password = hash_password(payload.password)

        user = create_user(
            db,
            email = payload.email,
            hashed_password = password
        )

        db.commit()
        db.refresh(user)

        return user

    except IntegrityError:
        db.rollback()
        raise UserAlreadyExistsError("邮箱已被注册")
    
    except Exception:
        db.rollback()
        logger.exception(
            "注册用户发生数据库或系统异常",
        )
        raise
    
def login_user_service(
        db : Session,
        payload : LoginRequest,
) -> TokenResponse:
    user = get_user_by_email(db , payload.email)
    if user is None:
        raise InvalidCredentialsError("邮箱或密码错误")

    is_password_valid = verify_password(payload.password , user.hashed_password)
    if not is_password_valid:
        raise InvalidCredentialsError("邮箱或密码错误")

    if not user.is_active:
        raise InvalidCredentialsError("邮箱或密码错误")


    access_token = create_access_token(user.id)

    return TokenResponse(
        access_token = access_token,
        token_type = "bearer"
    )



