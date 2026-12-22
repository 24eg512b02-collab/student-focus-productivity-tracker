from datetime import datetime, timezone

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()


def utcnow():
    """All times are stored as UTC and converted only for display."""
    return datetime.now(timezone.utc)


class Timestamped:
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


def user_fk(**kwargs):
    return db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, **kwargs)


class User(UserMixin, Timestamped, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    profile = db.relationship("UserProfile", backref="user", uselist=False, cascade="all, delete-orphan")
    tasks = db.relationship("Task", backref="user", cascade="all, delete-orphan")
    sessions = db.relationship("StudySession", backref="user", cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class UserProfile(Timestamped, db.Model):
    __tablename__ = "user_profiles"
    id = db.Column(db.Integer, primary_key=True)
    user_id = user_fk(unique=True)
    full_name = db.Column(db.String(100), nullable=False)
    course = db.Column(db.String(100), default="")
    daily_goal_minutes = db.Column(db.Integer, default=120, nullable=False)
    timezone = db.Column(db.String(50), default="Asia/Kolkata", nullable=False)


class Task(Timestamped, db.Model):
    __tablename__ = "tasks"
    __table_args__ = (db.CheckConstraint("priority IN ('low','medium','high')", name="valid_priority"),)
    id = db.Column(db.Integer, primary_key=True)
    user_id = user_fk(index=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, default="")
    deadline = db.Column(db.Date)
    priority = db.Column(db.String(10), default="medium", nullable=False)
    completed_at = db.Column(db.DateTime(timezone=True))  # NULL means pending


class StudySession(Timestamped, db.Model):
    __tablename__ = "study_sessions"
    id = db.Column(db.Integer, primary_key=True)
    user_id = user_fk(index=True)
    subject = db.Column(db.String(100), nullable=False)
    started_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    ended_at = db.Column(db.DateTime(timezone=True))  # NULL means still running
    duration_seconds = db.Column(db.Integer, default=0, nullable=False)
