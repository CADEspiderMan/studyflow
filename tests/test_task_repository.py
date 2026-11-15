from app.repository import create_task
from app.schemas import TaskCreate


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