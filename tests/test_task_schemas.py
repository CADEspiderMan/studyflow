from app.schemas import TaskCreate , TaskUpdate
from pydantic import ValidationError
import pytest

def test_task_create_defaults():
    task = TaskCreate(
        title = "Learn Python"
    )

    assert task.title == "Learn Python"
    assert task.priority == "medium"
    assert task.description is None
    assert task.due_date is None

def test_task_title_strip():
    task = TaskCreate(
        title = " Learn Python "
    )

    assert task.title == "Learn Python"

def test_invalid_pririty():
    with pytest.raises(ValidationError):
        task = TaskCreate(
            title = "测试任务",
            priority = "urgent"
        )

def test_blank_title_rejected():
    with pytest.raises(ValidationError):
        TaskCreate(title="   ")

def test_task_update_partial():
    payload = TaskUpdate(status = "done")

    data = payload.model_dump(exclude_unset = True)

    assert data == {"status": "done"}

def test_task_update_description():
    payload = TaskUpdate(description = None)

    data = payload.model_dump(exclude_unset = True)

    assert data == {"description": None}

def test_task_update_title_none_rejected():
    with pytest.raises(ValidationError):
        TaskUpdate(title = None)

def test_task_update_blank_title_rejected():
    with pytest.raises(ValidationError):
        TaskUpdate(title="   ")

def test_task_update_title_strip():
    payload = TaskUpdate(title="  Learn FastAPI  ")

    data = payload.model_dump(exclude_unset=True)

    assert data == {"title": "Learn FastAPI"}

def test_task_update_priority_none_rejected():
    with pytest.raises(ValidationError):
        TaskUpdate(priority=None)


def test_task_update_status_none_rejected():
    with pytest.raises(ValidationError):
        TaskUpdate(status=None)

def test_task_update_title_too_long():
    with pytest.raises(ValidationError):
        TaskUpdate(title="A" * 101)