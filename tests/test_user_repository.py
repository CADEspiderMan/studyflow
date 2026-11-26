from app.repository import create_user , get_user_by_email , get_user_by_id

def test_get_user_by_email(db_session):
    user = create_user(
        db_session,
        email = "test@example.com",
        hashed_password = "fake_hash_for_test",

    )
    db_session.commit()

    email = get_user_by_email(db_session , email = "test@example.com")

    assert email.email == user.email

def test_get_user_by_email_not_found(db_session):
    result = get_user_by_email(
        db_session,
        "notfound@example.com",
    )

    assert result is None

def test_create_user(db_session):
    user = create_user(
        db_session,
        email = "student@example.com",
        hashed_password = "fake_hash_for_test"
    )

    assert user.id is not None
    assert user.hashed_password =="fake_hash_for_test"

    found_user = get_user_by_email(db_session, "student@example.com")

    assert found_user is not None
    assert found_user.id == user.id
    assert found_user.email == "student@example.com"
    
def test_get_user_by_id(db_session):
    user = create_user(
        db_session,
        email = "cade@example.com",
        hashed_password = "fake_hash_for_test"
    )

    user_id = user.id

    result = get_user_by_id(db_session , user_id)

    assert result is not None
    assert result.id == user_id
    assert result.email == "cade@example.com"

def test_get_user_by_id_not_found(db_session):
    result = get_user_by_id(
        db_session,
        99999
    )

    assert result is None

