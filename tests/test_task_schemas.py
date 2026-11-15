from app.schemas import TaskCreate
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
