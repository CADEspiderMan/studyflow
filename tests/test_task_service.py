from app.schemas import TaskCreate
from app.service import create_task_service , list_tasks_service 

from app.repository import create_task , count_tasks
def test_create_task_service(db_session):
    task = TaskCreate(
        title = "StudyFlow Service Test",
        priority = "high"
    )

    new_task = create_task_service(
        db_session,
        task
    )

    assert new_task.id is not None
    assert new_task.title == "StudyFlow Service Test"
    assert new_task.priority == "high"
    assert new_task.status == "todo"
    assert new_task.created_at is not None
    assert new_task.description is None

def test_list_tasks_service(db_session):
    for i in range(1, 5):
        create_task(
            db_session,
            TaskCreate(title=f"Service Task {i}"),
        )

    page = list_tasks_service(
        db_session,
        skip=1,
        limit=2,
    )

    assert page.total == 4
    assert page.skip == 1
    assert page.limit == 2
    assert len(page.items) == 2
    assert page.items[0].title == "Service Task 2"

def test_list_tasks_service_filter(db_session):
    create_task(
        db_session,
        TaskCreate(title = "A", priority = "high")
    )
    create_task(
        db_session,
        TaskCreate(title = "B",priority = "low")
    )
    create_task(
        db_session,
        TaskCreate(title = "C",priority = "high")
    )

    tasks = list_tasks_service(
        db_session,
        priority = "high"
    )


    assert tasks.total == 2
    assert len(tasks.items) == 2
    assert [task.title for task in tasks.items] == ["A", "C"]

