import pytest
from datetime import date

from app.services import service
from app.repository import count_tasks
from app.schemas import ImportStudyPlanRequest


def test_import_study_plan_rollback(
    db_session,
    test_user,
    monkeypatch
):
    user_id = test_user.id

    # 先保存测试用户，避免用户记录也被本次业务回滚撤销
    db_session.commit()

    before_count = count_tasks(
        db_session,
        user_id=user_id
    )

    data = ImportStudyPlanRequest(
        start_date=date(2026, 12, 21),
        plan={
            "goal": "学习Python",
            "days": 2,
            "tasks": [
                {
                    "day": 1,
                    "title": "学习FastAPI",
                    "description": "接口开发",
                    "estimated_minutes": 60,
                    "priority": "high"
                },
                {
                    "day": 2,
                    "title": "学习SQL",
                    "description": "数据库查询",
                    "estimated_minutes": 60,
                    "priority": "medium"
                }
            ]
        }
    )

    original_create_task = service.create_task
    call_count = 0

    def fake_create_task(*args, **kwargs):
        nonlocal call_count

        call_count += 1

        if call_count == 2:
            raise RuntimeError("模拟第二项任务创建失败")

        return original_create_task(*args, **kwargs)

    monkeypatch.setattr(
        service,
        "create_task",
        fake_create_task
    )

    with pytest.raises(
        RuntimeError,
        match="模拟第二项任务创建失败"
    ):
        service.import_study_plan_service(
            db=db_session,
            data=data,
            user_id=user_id
        )

    after_count = count_tasks(
        db_session,
        user_id=user_id
    )

    assert call_count == 2
    assert after_count == before_count