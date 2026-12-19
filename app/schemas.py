from datetime import date , datetime
from typing import Literal , Any
from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    field_validator,
    EmailStr,
)
class TaskCreate(BaseModel):
    title: str = Field(
        min_length = 1,
        max_length = 100,
    )

    description : str | None = Field(
        default = None,
        max_length = 500,
    )
    status : Literal["todo" , "in_progress" , "done"] = "todo"

    priority : Literal["low" , "medium" , "high"] = "medium"

    due_date : date | None = None


    @field_validator("title")
    @classmethod
    def normalize_title(cls , value : str) -> str:
        title = value.strip()
        if not title:
            raise ValueError("标题不能为空")
        
        return title

class TaskOut(BaseModel):
    model_config = ConfigDict(
        from_attributes = True,
    )

    id : int
    user_id : int
    title : str
    description : str | None = None
    priority : Literal["low" , "medium" , "high"]
    status : Literal["todo" , "in_progress" , "done"]
    due_date : date | None = None
    created_at : datetime


class TaskPage(BaseModel):
    items : list[TaskOut]
    total : int
    skip : int
    limit : int

class TaskUpdate(BaseModel):
    title : str | None = Field(
        default = None,
        max_length = 100,
    )
    description : str | None = None
    priority : Literal["low" , "medium" , "high"] | None = None
    status : Literal["todo" , "in_progress" , "done"] | None = None
    due_date : date | None = None

    @field_validator("title" , mode="before")
    @classmethod
    def normalize_title(cls, value: Any) -> Any:
        if value is None:
            raise ValueError("标题不能为 null")

        if isinstance(value, str):
            value = value.strip()
            if not value:
                raise ValueError("标题不能为空")

        return value

    @field_validator("priority", "status", mode="before")
    @classmethod
    def reject_explicit_none(cls, value):
        if value is None:
            raise ValueError("该字段不能显式设置为 null")
        return value

class UserCreate(BaseModel):
    email : EmailStr
    password : str = Field(min_length = 8 , max_length = 128)

class UserOut(BaseModel):
    id : int
    email : EmailStr
    is_active : bool
    created_at : datetime

    model_config = ConfigDict(from_attributes = True)    

class LoginRequest(BaseModel):
    email : EmailStr
    password : str

class TokenResponse(BaseModel):
    access_token :str
    token_type : str = "bearer"

class TaskStats(BaseModel):
    total : int
    todo : int
    in_progress : int
    done : int
    completion_rate : float
    overdue : int
    high_priority : int
    medium_priority : int
    low_priority : int

class StudyPlanRequest(BaseModel):
    goal : str = Field(
        min_length = 1,
        max_length = 200
    )

    current_level : str = Field(
        min_length = 1,
        max_length = 500
    )

    daily_hours : float = Field(
        gt = 0,
        le = 12
    )

    days : int = Field(
        ge = 1,
        le = 30
    )

class StudyPlanResponse(BaseModel):
    plan : str

class StudyReportResponse(BaseModel):
    report : str

class StudyPlanTask(BaseModel):

    day : int = Field(ge = 1 , le = 30)

    title : str = Field(min_length = 1, max_length = 100)

    description : str = Field(min_length = 1 , max_length = 500)

    estimated_minutes : int = Field(ge = 1 , le = 720)

    priority : Literal["low" , "medium" , "high"]

class StructuredStudyPlan(BaseModel):
    goal : str = Field(min_length = 1, max_length = 200)

    days : int = Field(ge = 1 , le = 30)

    tasks : list[StudyPlanTask] = Field(min_length = 1)

class ImportStudyPlanRequest(BaseModel):
    start_date : date

    plan : StructuredStudyPlan

class ImportStudyPlanResponse(BaseModel):
    created_count : int

    task_ids : list[int]

    message : str