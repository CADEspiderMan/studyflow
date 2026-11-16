from datetime import date , datetime
from typing import Literal
from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    field_validator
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


