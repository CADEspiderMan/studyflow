from fastapi import APIRouter, Depends

from app.schemas import (
    StudyPlanRequest,
    StudyPlanResponse,
    StudyReportResponse,
    ImportStudyPlanRequest,
    ImportStudyPlanResponse

)
from sqlalchemy.orm import Session
from app.schemas import StructuredStudyPlan
from app.database import get_db
from app.services.ai_service import AIService
from app.services.service import import_study_plan_service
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

@router.post(
    "/structured-study-plan",
    response_model = StructuredStudyPlan
)
async def generate_structured_study_plan(
    data : StudyPlanRequest,
    current_user : User = Depends(get_current_user),
    ai_service : AIService = Depends(get_ai_service)
):
    plan = await ai_service.generate_structed_study_plan(
        goal = data.goal,
        current_level = data.current_level,
        daily_hours = data.daily_hours,
        days = data.days,
    )

    return plan

@router.post(
    "/import-study-plan",
    response_model = ImportStudyPlanResponse,
    status_code = 201
)
def import_study_plan(
    data : ImportStudyPlanRequest,
    current_user : User = Depends(get_current_user),
    db : Session = Depends(get_db)
):

    return import_study_plan_service(
        db = db,
        data = data,
        user_id = current_user.id
        )

