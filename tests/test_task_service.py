from app.schemas import TaskCreate , TaskUpdate
from app.services.service import (
    create_task_service,
    list_tasks_service,
    get_task_service,
    update_task_service,
    get_task_stats_service,
    count_overdue_tasks
    ) 

import pytest
from app.repository import create_task
from app.exceptions import TaskNotFoundError

from unittest.mock import MagicMock, patch , Mock
import pytest

from app.services.service import delete_task_service
from app.services import service

def test_create_task_service(db_session , test_user):
    task = TaskCreate(
        title = "StudyFlow Service Test",
        priority = "high",
        user_id = test_user.id
    )

    new_task = create_task_service(
        db_session,
        task,
        user_id = test_user.id
    )

    assert new_task.id is not None
    assert new_task.title == "StudyFlow Service Test"
    assert new_task.priority == "high"
    assert new_task.status == "todo"
    assert new_task.created_at is not None
    assert new_task.description is None
    assert new_task.user_id == test_user.id

def test_list_tasks_service(db_session , test_user):
    for i in range(1, 5):
        create_task(
            db_session,
            TaskCreate(title=f"Service Task {i}"),
            user_id = test_user.id
        )

    page = list_tasks_service(
        db_session,
        skip=1,
        limit=2,
        user_id = test_user.id
    )

    assert page.total == 4
    assert page.skip == 1
    assert page.limit == 2
    assert len(page.items) == 2
    assert page.items[0].title == "Service Task 2"

def test_list_tasks_service_filter(db_session , test_user):
    create_task(
        db_session,
        TaskCreate(title = "A", priority = "high"),
        user_id = test_user.id
    )
    create_task(
        db_session,
        TaskCreate(title = "B",priority = "low"),
        user_id = test_user.id
    )
    create_task(
        db_session,
        TaskCreate(title = "C",priority = "high"),
        user_id = test_user.id
    )

    tasks = list_tasks_service(
        db_session,
        priority = "high",
        user_id = test_user.id
    )


    assert tasks.total == 2
    assert len(tasks.items) == 2
    assert [task.title for task in tasks.items] == ["A", "C"]

def test_get_task_service_found(db_session , test_user):
    created = create_task(
        db_session,
        TaskCreate(title = " Day5 Service Find"),
        user_id = test_user.id
    )

    task = get_task_service(
        db_session,
        created.id,
        user_id = test_user.id
    )

    assert task.id == created.id

def test_get_task_service_not_found(db_session , test_user):
    with pytest.raises(TaskNotFoundError):
        get_task_service(db_session , 0 , test_user.id)


def test_update_task_service_status(db_session , test_user):
    created = create_task(
        db_session,
        TaskCreate(title="Original Task"),
        user_id = test_user.id
    )

    payload = TaskUpdate(status="done")

    updated = update_task_service(
        db_session,
        created.id,
        payload,
        user_id = test_user.id
    )

    assert updated.status == "done"
    assert updated.title == "Original Task"
    assert updated.id == created.id

def test_update_task_service_not_found(db_session , test_user):
    with pytest.raises(TaskNotFoundError):
        update_task_service(db_session , 0 , TaskUpdate(status="done") , user_id = test_user.id)

def test_update_task_service_description(db_session , test_user):
    task = create_task(
        db_session,
        TaskCreate(
        title = "Original Task", 
        description = "StudyFlow Description",
        ),
        user_id = test_user.id
    )

    update_data = TaskUpdate(description = None)

    updated = update_task_service(
        db_session,
        task.id,
        update_data,
        user_id = test_user.id
    )
    assert updated.description is None
    assert updated.title == task.title

def test_update_full(db_session , test_user):
    task = create_task(
        db_session,
        TaskCreate(
        title = "Before Update"
        ),
        user_id = test_user.id
        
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
        user_id = task.user_id
    )
    assert updated.title == "After Update"
    assert updated.priority == "high"
    assert updated.status == "in_progress" 

def test_delete_task_service_rollback_on_error():
    db = MagicMock()

    with patch("app.services.service.get_task_by_id") as mock_get:
        with patch("app.services.service.delete_task") as mock_delete:

            mock_get.return_value = MagicMock()

            mock_delete.side_effect = RuntimeError("数据库删除失败")

            with pytest.raises(RuntimeError):
                delete_task_service(db, 1 , 1)

            db.rollback.assert_called_once()
            db.commit.assert_not_called()
            mock_get.assert_called_once_with(db, 1 , 1)

            mock_delete.assert_called_once_with(
                db,
                mock_get.return_value
            )


def test_create_task_service_rollback_on_error(caplog):
    db = MagicMock()

    with patch("app.services.service.create_task") as mock_create:
            mock_create.side_effect = RuntimeError("模拟数据库错误")

            with pytest.raises(RuntimeError):
                        create_task_service(
                            db,
                            TaskCreate(title="Test Task"),
                            user_id=1
                        )

            db.rollback.assert_called_once()
            db.commit.assert_not_called()
            assert "任务创建失败" in caplog.text

def test_get_task_stats_service(monkeypatch):
    db = MagicMock()
    user_id = 1

    mock_status = Mock(
         return_value = {
              "todo" : 2,
              "in_progress" : 1,
              "done" : 1
         }
    )

    mock_priority = Mock(
         return_value = {
              "high" : 2,
              "medium" : 1,
              "low" : 1
         }
    )

    mock_overdue = Mock(
         return_value = 1
    )

    monkeypatch.setattr(
         service,
         "group_tasks_by_status",
         mock_status
    )

    monkeypatch.setattr(
         service,
         "group_tasks_by_priority",
        mock_priority
    )

    monkeypatch.setattr(
         service,
         "count_overdue_tasks",
        mock_overdue
    )

    result = service.get_task_stats_service(db , user_id)

    assert result.total == 4
    assert result.todo == 2
    assert result.in_progress == 1
    assert result.done == 1
    assert result.completion_rate == 25.0
    assert result.overdue == 1
    assert result.high_priority == 2
    assert result.medium_priority == 1
    assert result.low_priority == 1

    mock_status.assert_called_once_with(db, user_id)
    mock_priority.assert_called_once_with(db, user_id)
    mock_overdue.assert_called_once_with(db, user_id)
    

def test_get_task_stats_empty(monkeypatch):
    db = MagicMock()
    user_id = 1

    monkeypatch.setattr(
        service, "group_tasks_by_status",
        Mock(return_value={})
    )

    monkeypatch.setattr(
        service, "group_tasks_by_priority",
        Mock(return_value={})
    )

    monkeypatch.setattr(
        service, "count_overdue_tasks",
        Mock(return_value=0)
    )

    result = service.get_task_stats_service(db, user_id)

    assert result.total == 0
    assert result.completion_rate == 0.0
    assert result.done == 0
    assert result.overdue == 0
