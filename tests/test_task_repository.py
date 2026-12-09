from app.repository import create_task
from app.schemas import TaskCreate

from app.repository import (
    create_task,
    count_tasks,
    list_tasks,
    get_task_by_id,
    update_task,
    create_user,
    group_tasks_by_status,
    group_tasks_by_priority,
    count_overdue_tasks
)
from app.models import Task

from app.schemas import TaskCreate

from datetime import date , timedelta
today = date.today()
yesterday = today - timedelta(days = 1)
tomorrow = today + timedelta(days = 1)

def test_create_task(db_session):
    user = create_user(
        db_session,
        email = "repository@example.com",
        hashed_password = " fake_password"
    )

    payload = TaskCreate(
        title = "Learn FastAPI",
    )
    task = create_task(
        db_session,
        payload,
        user_id = user.id
    )

    assert task.id is not None
    assert task.title == "Learn FastAPI"
    assert task.user_id == user.id

def test_task_database_defaults(db_session , test_user):

    payload = TaskCreate(
        title = "Test Task Defaults",
    )
    new_task = create_task(
        db_session,
        payload,
        user_id = test_user.id
    )

    assert new_task.status == "todo"
    assert new_task.priority == "medium"
    assert new_task.created_at is not None

def test_list_without_filters(db_session , test_user):
    for i in range(1 , 4):
        create_task(
            db_session,
            TaskCreate(
                title = f"Task {i}",
            ),
            user_id = test_user.id
        )

    tasks = list_tasks(
        db_session,
        user_id = test_user.id,
        skip = 0,
        limit =10.
        )

    total = count_tasks(
        db_session,
        user_id = test_user.id
    )
    assert len(tasks) == 3
    assert total == 3

def test_list_tasks_filter_priority(db_session , test_user):
    create_task(
        db_session,
        TaskCreate(
            title = "Task A",
            priority = "high",
        ),
        user_id = test_user.id
    )
    create_task(
        db_session,
        TaskCreate(
            title = "Task B",
            priority = "medium",
        ),
        user_id = test_user.id
    )
    create_task(
        db_session,
        TaskCreate(
            title = "Task C",
            priority = "high",
        ),
        user_id = test_user.id
    )

    tasks = list_tasks(
        db_session,
        priority = "high",
        user_id = test_user.id
    )

    total = count_tasks(
        db_session,
        priority = "high",
        user_id = test_user.id
    )

    assert len(tasks) == 2
    assert total == 2

def test_list_tasks_filter_priority_due_date(db_session , test_user):
    create_task(
        db_session,
        TaskCreate(
            title = "Task A",
            priority = "high",
            due_date = "2026-11-20"
        ),
        user_id = test_user.id
    )
    create_task(
        db_session,
        TaskCreate(
            title = "Task B",
            priority = "low",
            due_date = "2026-11-20"
        ),
        user_id = test_user.id
    )
    create_task(
        db_session,
        TaskCreate(
            title = "Task C",
            priority = "high",
            due_date = "2026-11-21"
        ),
        user_id = test_user.id
    )

    tasks = list_tasks(
    db_session,
    priority="high",
    due_date=date(2026, 11, 20),
    user_id = test_user.id
    )

    total = count_tasks(
    db_session,
    priority="high",
    due_date=date(2026, 11, 20),
    user_id = test_user.id
    )

    assert len(tasks) == 1
    assert total == 1
    assert tasks[0].title == "Task A"

def test_get_task_by_id(db_session):
    user = create_user(
        db_session,
        email = "test@example.com",
        hashed_password = "fake_password"
    )

    payload = TaskCreate(
        title = "Test Task"
    )
    created = create_task(
        db_session,
        payload,
        user_id = user.id
    )

    tasks = get_task_by_id(db_session , created.id , user.id)

    assert tasks is not None
    assert created.id == tasks.id

def test_get_task_by_id_not_found(db_session):
    task = get_task_by_id(db_session , 0 , 0)

    assert task is None

def test_update_task_multiple_field(db_session , test_user):
    created = create_task(
        db_session,
        TaskCreate(
            title = "Before Update",
        ),
        user_id = test_user.id
    
    )
    update_data = {
        "title" : "After Update",
        "priority" : "high",
        "status" : "done"
    }

    updated = update_task(
        db_session,
        created,
        update_data,

    )
    assert updated.id == created.id
    assert updated.title == "After Update"
    assert updated.priority == "high"
    assert updated.status == "done"

def test_update_task_only_status(db_session , test_user):
    created = create_task(
        db_session,
        TaskCreate(
            title = "Original Task",       
        ),
        user_id = test_user.id
    )

    updated = update_task(
        db_session,
        created,
        {"status" : "in_progress"},
    )

    assert updated.status == "in_progress"
    assert updated.title == "Original Task"

def test_group_tasks_by_status(db_session , test_user):
    create_task(
        db_session,
        TaskCreate(
            title = "Task 1",
            status = "todo",
            priority = "high"
        ),
        user_id = test_user.id
    )
    create_task(
            db_session,
            TaskCreate(
                title = "Task 2",
                status = "todo",
                priority = "medium"
            ),
            user_id = test_user.id
        )
    create_task(
            db_session,
            TaskCreate(
                title = "Task 3",
                status = "in_progress",
                priority = "low"
            ),
            user_id = test_user.id
        )
    create_task(
        db_session,
        TaskCreate(
            title = "Task 4",
            status = "done",
            priority = "high"
        ),
        user_id = test_user.id
    )

    result = group_tasks_by_status(db_session , user_id = test_user.id)

    assert result == {
        "todo" : 2,
        "in_progress" : 1,
        "done" : 1
    }

def test_group_tasks_by_priority(db_session , test_user):
    create_task(
        db_session,
        TaskCreate(
            title = "Task 1",
            status = "todo",
            priority = "high"

        ),
        user_id = test_user.id
    )
    create_task(
                db_session,
                TaskCreate(
                    title = "Task 2",
                    status = "todo",
                    priority = "medium"
                ),
                user_id = test_user.id
            )
    
    create_task(
                db_session,
                TaskCreate(
                    title = "Task 3",
                    status = "in_progress",
                    priority = "low"
                ),
                user_id = test_user.id
            )
    
    create_task(
            db_session,
            TaskCreate(
                title = "Task 4",
                status = "done",
                priority = "high"
            ),
            user_id = test_user.id
        )

    result = group_tasks_by_priority(db_session , user_id = test_user.id)
    assert result == {
        "high": 2,
        "medium": 1,
        "low" : 1
    }

def test_count_overdue_tasks(db_session , test_user):
    create_task(
        db_session,
        TaskCreate(
            title = "Task 1",
            due_date = yesterday,
            status = "todo"
    ),
    user_id = test_user.id
    )
    create_task(
            db_session,
            TaskCreate(
                title = "Task 2",
                due_date = yesterday,
                status = "done"
        ),
        user_id = test_user.id
        )
    create_task(
            db_session,
            TaskCreate(
                title = "Task 3",
                due_date = today,
                status = "todo"
        ),
        user_id = test_user.id
        )
    create_task(
            db_session,
            TaskCreate(
                title = "Task 4",
                due_date = tomorrow,
                status = "in_progress"
        ),
        user_id = test_user.id
        )
    create_task(
            db_session,
            TaskCreate(
                title = "Task 5",
                due_date = None,
                status = "todo"
        ),
        user_id = test_user.id
        )

    result = count_overdue_tasks(db_session , user_id = test_user.id)

    assert result == 1