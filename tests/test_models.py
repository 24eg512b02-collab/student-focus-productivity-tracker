from app import create_app
from models import User, UserProfile, db


def test_password_is_hashed_and_profile_linked():
    app = create_app({"TESTING": True, "SECRET_KEY": "test", "SQLALCHEMY_DATABASE_URI": "sqlite://"})
    with app.app_context():
        user = User(email="a@example.com", profile=UserProfile(full_name="Asha"))
        user.set_password("s3cret-pass")
        db.session.add(user)
        db.session.commit()
        assert user.password_hash != "s3cret-pass"
        assert user.check_password("s3cret-pass")
        assert not user.check_password("wrong")
        assert user.profile.user_id == user.id
    assert app.test_client().get("/health").json == {"status": "ok"}
