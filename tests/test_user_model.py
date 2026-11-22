from app.models import User
import pytest
from sqlalchemy.exc import IntegrityError

def test_user_defaults(db_session):
    user = User(
        email = "test@example.com",
        hashed_password = "fake_hashed_password"
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    assert user.id  is not None
    assert user.is_active is True
    assert user.created_at is not None

def test_user_email_unique(db_session):
    user1 = User(
        email = "test@example.com",
        hashed_password = "fake_hashed_password"

    )

    db_session.add(user1)
    db_session.commit()

    user2 = User(
        email = "test@example.com",
        hashed_password = "another_hashed_password"
    
    )

    db_session.add(user2)

    with pytest.raises(IntegrityError):
        db_session.commit()

    db_session.rollback()

