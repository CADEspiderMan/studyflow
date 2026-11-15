from app.schemas import TaskCreate
from app.service import create_task_service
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