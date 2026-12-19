from sqlalchemy.orm import Session
from app.exceptions import AIValidationError
from app.models import Task , User
from app.schemas import (
    TaskCreate,
    TaskPage,
    TaskOut,
    TaskUpdate,
    UserCreate,
    LoginRequest,
    TokenResponse,
    TaskStats,
    ImportStudyPlanRequest,
    ImportStudyPlanResponse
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
    create_user,
    group_tasks_by_priority,
    group_tasks_by_status,
    count_overdue_tasks
)
from datetime import date , timedelta
from app.exceptions import (
    TaskNotFoundError,
    UserAlreadyExistsError,
    InvalidCredentialsError,
)
from sqlalchemy.exc import IntegrityError


import logging

logger = logging.getLogger(__name__)

def create_task_service(
        db : Session,
        task_data : TaskCreate,
        user_id : int
) -> Task:
    try:
        task = create_task(
                db,
                task_data,
                user_id = user_id
            )
        db.commit()
        db.refresh(task)
        logger.info(
            "任务创建完成, task_id = %s , user_id = %s",
            task.id,
            user_id,
        )
        return task
    except Exception:
        db.rollback()
        logger.exception(
                    "任务创建失败, user_id = %s",
                    user_id,
                )
        raise

def list_tasks_service(
        db : Session,
        user_id : int,
        skip : int = 0,
        limit : int = 10,
        status : str | None = None,
        priority : str | None = None,
        due_date : date | None = None,
) -> TaskPage:
    try:
        tasks = list_tasks(
            db,
            user_id = user_id,
            skip = skip,
            limit=limit,
            status=status,
            priority=priority,
            due_date=due_date
        )

        total = count_tasks(
            db,
            user_id=user_id,
            status=status,
            priority=priority,
            due_date=due_date,
        )

        return TaskPage(
            items=tasks,
            total=total,
            skip=skip,
            limit=limit
        )
    except Exception:
        db.rollback()

        logger.exception(
            "学习计划导入失败, user_id=%s",
            user_id
        )

        raise
def get_task_service(
        db : Session,
        task_id : int,
        user_id : int
) -> Task:
    task = get_task_by_id(db , task_id, user_id)

    if task is None:
        raise TaskNotFoundError("id不存在")

    return task

def update_task_service(
        db : Session,
        task_id : int,
        payload : TaskUpdate,
        user_id : int,
) -> Task:
    task = get_task_by_id(db , task_id, user_id)

    if task is None:
        raise TaskNotFoundError("id不存在")

    try:
        update_data = payload.model_dump(exclude_unset=True)

        updated = update_task(db , task , update_data)

        db.commit()
        db.refresh(updated)

        return updated

    except Exception:
        logger.exception(
        "任务更新失败, user_id=%s",
        user_id,
    )
        db.rollback()
        raise

def delete_task_service(
        db : Session,
        task_id : int,
        user_id : int,
) -> None:
    try:
        task = get_task_by_id(db , task_id, user_id)
        if task is None:
            raise TaskNotFoundError("id不存在")

        delete_task(db , task)

        db.commit()

    except TaskNotFoundError:
        raise
    except Exception:
        db.rollback()
        logger.exception(
            "删除任务失败, task_id = %s",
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


def get_task_stats_service(
        db : Session,
        user_id : int
) -> TaskStats:
    status_stats = group_tasks_by_status(db , user_id)

    priority_stats = group_tasks_by_priority(db , user_id)

    overdue = count_overdue_tasks(db , user_id)

    todo = status_stats.get("todo" , 0)
    in_progress = status_stats.get("in_progress" , 0)
    done = status_stats.get("done" , 0)

    total = sum(status_stats.values())

    high = priority_stats.get("high" , 0)
    medium = priority_stats.get("medium" , 0)
    low = priority_stats.get("low" , 0)

    completion_rate = (
        round(done / total * 100 , 2)
        if total > 0 else 0.0
    )

    return TaskStats(
        total = total,
        todo = todo,
        in_progress = in_progress,
        done = done,
        low_priority = low,
        medium_priority = medium,
        high_priority = high,
        overdue = overdue,
        completion_rate = completion_rate 
    )

def import_study_plan_service(
        db :Session,
        data : ImportStudyPlanRequest,
        user_id : int
) -> ImportStudyPlanResponse:

    task_ids =[]

    plan = data.plan

    if not plan.goal.strip():
        raise AIValidationError("学习目标不能为空")

    if len(plan.tasks) > 150:
        raise AIValidationError("单次导入任务数量不能超过150项")

    expected_days = set(range(1 , plan.days + 1))

    actual_days = {
        item.day
        for item in plan.tasks
    }

    if actual_days != expected_days:
        raise AIValidationError("学习计划日期不完整或超出范围")

    for item in plan.tasks:
        if not item.title.strip():
            raise AIValidationError("学习任务标题不能为空")

    try:
        for item in data.plan.tasks:
            due_date = data.start_date + timedelta(days = item.day - 1 )

            description = (
                f"{item.description}\n"
                f"预计学习时间:{item.estimated_minutes}分钟"
            )

            task_data = TaskCreate(
                title = item.title,
                description = description,
                priority = item.priority,
                status = "todo",
                due_date = due_date
            )

            task =create_task(
                db =db,
                task_data = task_data,
                user_id = user_id 
            )

            task_ids.append(task.id)

        db.commit()

    except Exception:
        db.rollback()

        logger.exception(
        "学习计划导入失败, user_id=%s",
        user_id
        )

        raise

    logger.info(
    "学习计划导入成功, user_id=%s, created_count=%s",
    user_id,
    len(task_ids)
        )

    
    return ImportStudyPlanResponse(
        created_count = len(task_ids),
        task_ids = task_ids,
        message = "学习计划导入成功"
    )