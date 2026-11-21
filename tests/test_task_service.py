from app.schemas import TaskCreate , TaskUpdate
from app.service import (
    create_task_service,
    list_tasks_service,
    get_task_service,
    update_task_service,
    ) 

import pytest
from app.repository import create_task
from app.exceptions import TaskNotFoundError

from unittest.mock import MagicMock, patch
import pytest

from app.service import delete_task_service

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

def test_get_task_service_found(db_session):
    created = create_task(
        db_session,
        TaskCreate(title = " Day5 Service Find")
    )

    task = get_task_service(
        db_session,
        created.id
    )

    assert task.id == created.id

def test_get_atask_service_not_found(db_session):
    with pytest.raises(TaskNotFoundError):
        get_task_service(db_session , 0)


def test_update_task_service_status(db_session):
    created = create_task(
        db_session,
        TaskCreate(title="Original Task"),
    )

    payload = TaskUpdate(status="done")

    updated = update_task_service(
        db_session,
        created.id,
        payload,
    )

    assert updated.status == "done"
    assert updated.title == "Original Task"
    assert updated.id == created.id

def test_update_task_service_not_found(db_session):
    with pytest.raises(TaskNotFoundError):
        update_task_service(db_session , 0 , TaskUpdate(status="done"))

def test_update_task_service_description(db_session):
    task = create_task(
        db_session,
        TaskCreate(
        title = "Original Task", 
        description = "StudyFlow Description",
        )
    )

    update_data = TaskUpdate(description = None)

    updated = update_task_service(
        db_session,
        task.id,
        update_data,
    )
    assert updated.description is None
    assert updated.title == task.title

def test_update_full(db_session):
    task = create_task(
        db_session,
        TaskCreate(
        title = "Before Update"
        )
    )

    update_data = TaskUpdate(
        title = "After Update",
        priority = "high",
        status = "in_progress"
    )

    updated = update_task_service(
        db_session,
        task.id,
        update_data,
    )
    assert updated.title == "After Update"
    assert updated.priority == "high"
    assert updated.status == "in_progress" 

def test_delete_task_service_rollback_on_error():
    db = MagicMock()

    with patch("app.service.get_task_by_id") as mock_get:
        with patch("app.service.delete_task") as mock_delete:

            mock_get.return_value = MagicMock()

            mock_delete.side_effect = RuntimeError("数据库删除失败")

            with pytest.raises(RuntimeError):
                delete_task_service(db, 1)

            db.rollback.assert_called_once()
            db.commit.assert_not_called()
            mock_get.assert_called_once_with(db, 1)

            mock_delete.assert_called_once_with(
                db,
                mock_get.return_value
            )