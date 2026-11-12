from sqlalchemy.orm import DeclarativeBase , Mapped , mapped_column 
from sqlalchemy import func , CheckConstraint , DateTime , String , Date , Text
from datetime import datetime , date



class Base(DeclarativeBase):
    pass

class Task(Base):
    __tablename__ = "tasks"

    __table_args__ = (
        CheckConstraint(
            "priority IN ('low', 'medium', 'high')",
            name = "ck_tasks_priority"
        ),
        CheckConstraint(
            "status IN ('todo' , 'in_progress' , 'done')",
            name = "ck_tasks_status"

        ),
    )

    id : Mapped[int] = mapped_column(
            primary_key = True,
            autoincrement = True,
        )
    
    title : Mapped[str] = mapped_column(
        String(100),
        nullable = False,
    )

    description : Mapped[str | None] = mapped_column(
        Text,
        nullable = True,
    )

    priority : Mapped[str] = mapped_column(
        String(10),
        nullable = False,
        server_default = "medium",
    )

    status : Mapped[str] = mapped_column(
        String(20),
        nullable = False,
        server_default = "todo",
    )

    due_date : Mapped[date | None] =mapped_column(
        Date,
        nullable = True,
    )

    created_at : Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable = False,
        server_default = func.now(),
    )


