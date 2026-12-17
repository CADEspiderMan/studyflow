from fastapi import APIRouter, Depends

from app.schemas import (
    StudyPlanRequest,
    StudyPlanResponse,
    StudyReportResponse
)
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.ai_service import AIService
from app.dependencies import get_ai_service
from app.models import User
from app.dependencies import get_current_user

router = APIRouter(
    prefix="/ai",
    tags=["AI"]
)

@router.post(
    "/study-plan",
    response_model = StudyPlanResponse
)
async def generate_study_plan(
    data : StudyPlanRequest,
    current_user : User = Depends(get_current_user),
    ai_service : AIService = Depends(get_ai_service)
):

    plan = await ai_service.generate_study_plan(
        goal = data.goal,
        current_level= data.current_level,
        daily_hours = data.daily_hours,
        days = data.days
    )

    return StudyPlanResponse(
        plan = plan
    )

@router.post(
    "/study-report",
    response_model = StudyReportResponse
)
async def  generate_study_report(
    current_user : User = Depends(get_current_user),
    db : Session = Depends(get_db),
    ai_service : AIService = Depends(get_ai_service)
):
    report = await ai_service.generate_study_report(
        db = db,
        user_id = current_user.id        
    )

    return StudyReportResponse(
        report = report
    )

# POST /ai/study-report
#          │
#          ▼
#     AI Router
#          │
#          ├── get_current_user()
#          │         └── JWT 身份认证
#          │
#          ├── get_db()
#          │         └── 数据库会话
#          │
#          └── get_ai_service()
#                    │
#                    ▼
#               AIService
#                    │
#                    ├── current_user.id
#                    ├── Repository 查询
#                    ├── 学习任务统计
#                    └── Prompt 构建
#                             │
#                             ▼
#                         AIClient
#                             │
#                             ▼
#                        DeepSeek API
#                             │
#                             ▼
#                     StudyReportResponse