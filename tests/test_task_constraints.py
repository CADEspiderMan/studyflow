import pytest
from app.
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
    db_session.flush()

    with pytest.raises(Exception):
        db_session.commit()

    assert task.priority == "medium"
