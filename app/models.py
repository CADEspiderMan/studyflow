from sqlalchemy.orm import DeclarativeBase , Mapped , mapped_column , relationship
from sqlalchemy import (
    func,
    CheckConstraint,
    DateTime,
    String,
    Date,
    Text,
    Boolean,
    text,
    ForeignKey
    )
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
    user_id : Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable = False,
    )

    user : Mapped["User"] = relationship(
        back_populates = "tasks",
    )

class User(Base):
    __tablename__ = "users"

    id : Mapped[int] = mapped_column(
        primary_key = True,
        autoincrement = True,
    )

    email : Mapped[str] = mapped_column(
        String(255),
        nullable = False,   #不允许null
        unique = True,  #唯一约束
    )
    hashed_password : Mapped[str] = mapped_column(
        String(255),
        nullable = False,
    )

    is_active : Mapped[bool] = mapped_column(
        Boolean,
        nullable = False,
        default = True, #默认值
        server_default = text("true"),  #数据库默认值
    )

    created_at : Mapped[datetime] = mapped_column(
        DateTime(timezone = True),
        nullable = False,
        server_default = func.now(),
    )
    tasks : Mapped[list["Task"]] = relationship(
        back_populates = "user",
    )