import pytest
from sqlalchemy.exc import IntegrityError

from app.models import Task

def test_task_default_values(db_session):
    task = Task(title = "测试任务")
    db_session.add(task)
    db_session.flush()

    assert task.priority == "medium"
    assert task.status == "todo"
    assert task.created_at is not None

def test_invalid_priority(db_session):
    task = Task(title = "测试任务" , priority = "invalid")

    db_session.add(task)

    with pytest.raises(IntegrityError):
        db_session.flush()

    db_session.rollback()

    assert task.priority == "invalid"
