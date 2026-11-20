from app.repository import create_task
from app.schemas import TaskCreate

from app.repository import create_task , count_tasks , list_tasks , get_task_by_id , update_task
from app.models import Task

from app.schemas import TaskCreate

from datetime import date
def test_create_task(db_session):
    task_data = TaskCreate(
        title="Learn FastAPI",
        priority="high",
    )

    task = create_task(
        db_session,
        task_data,
    )

    assert task.id is not None
    assert task.title == "Learn FastAPI"
    assert task.priority == "high"

def test_task_database_defaults(db_session):
    task = TaskCreate(
        title = "Learn FastAPI"
    )

    new_task = create_task(
        db_session,
        task
    )

    assert new_task.status == "todo"
    assert new_task.priority == "medium"
    assert new_task.created_at is not None

def test_list_without_filters(db_session):
    for i in range(1 , 4):
        create_task(
            db_session,
            TaskCreate(
                title = f"Task {i}",
            )
        )

    tasks = list_tasks(
        db_session,
        skip = 0,
        limit =10.
        )

    total = count_tasks(
        db_session,
    )
    assert len(tasks) == 3
    assert total == 3

def test_list_tasks_filter_priority(db_session):
    create_task(
        db_session,
        TaskCreate(
            title = "Task A",
            priority = "high",
        )
    )
    create_task(
        db_session,
        TaskCreate(
            title = "Task B",
            priority = "medium",
        )
    )
    create_task(
        db_session,
        TaskCreate(
            title = "Task C",
            priority = "high",
        )
    )

    tasks = list_tasks(
        db_session,
        priority = "high"
    )

    total = count_tasks(
        db_session,
        priority = "high"

    )

    assert len(tasks) == 2
    assert total == 2

def test_list_tasks_filter_priority_due_date(db_session):
    create_task(
        db_session,
        TaskCreate(
            title = "Task A",
            priority = "high",
            due_date = "2026-11-20"
        )
    )
    create_task(
        db_session,
        TaskCreate(
            title = "Task B",
            priority = "low",
            due_date = "2026-11-20"
        )
    )
    create_task(
        db_session,
        TaskCreate(
            title = "Task C",
            priority = "high",
            due_date = "2026-11-21"
        )
    )

    tasks = list_tasks(
    db_session,
    priority="high",
    due_date=date(2026, 11, 20),
    )

    total = count_tasks(
    db_session,
    priority="high",
    due_date=date(2026, 11, 20),
    )

    assert len(tasks) == 1
    assert total == 1
    assert tasks[0].title == "Task A"

def test_get_task_by_id(db_session):
    task_data = TaskCreate(
        title = "Day5 Find Task",
        priority = "high",
    )

    created = create_task(
        db_session,
        task_data,
    )

    tasks = get_task_by_id(db_session , created.id)

    assert tasks is not None
    assert created.id == tasks.id

def test_get_task_by_id_not_found(db_session):
    task = get_task_by_id(db_session , 0)

    assert task is None

def test_update_task_multiple_field(db_session):
    created = create_task(
        db_session,
        TaskCreate(
            title = "Before Update",
        )
    )
    update_data = {
        "title" : "After Update",
        "priority" : "high",
        "status" : "done"
    }

    updated = update_task(
        db_session,
        created,
        update_data
    )
    assert updated.id == created.id
    assert updated.title == "After Update"
    assert updated.priority == "high"
    assert updated.status == "done"

def test_update_task_only_status(db_session):
    created = create_task(
        db_session,
        TaskCreate(
            title = "Original Task",       
        )
    )

    updated = update_task(
        db_session,
        created,
        {"status" : "in_progress"},
    )

    assert updated.status == "in_progress"
    assert updated.title == "Original Task"

    
