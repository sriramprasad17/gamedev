from app.extensions import db
from app.models.base import TimestampMixin, utcnow


class UserProgress(TimestampMixin, db.Model):
    __tablename__ = "user_progress"
    __table_args__ = (
        db.UniqueConstraint("user_id", "task_id", name="uq_user_task_progress"),
        db.CheckConstraint(
            "difficulty_rating IS NULL OR (difficulty_rating >= 1 AND difficulty_rating <= 5)",
            name="ck_progress_difficulty_range",
        ),
        db.CheckConstraint(
            "time_spent_seconds >= 0",
            name="ck_progress_time_nonnegative",
        ),
    )

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    framework_id = db.Column(
        db.Integer,
        db.ForeignKey("frameworks.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    module_id = db.Column(
        db.Integer,
        db.ForeignKey("learning_modules.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    task_id = db.Column(
        db.Integer,
        db.ForeignKey("learning_tasks.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status = db.Column(
        db.Enum("not_started", "in_progress", "completed", name="progress_status_enum"),
        nullable=False,
        default="not_started",
        index=True,
    )
    started_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True, index=True)
    time_spent_seconds = db.Column(db.Integer, nullable=False, default=0)
    difficulty_rating = db.Column(db.Integer, nullable=True)
    submission_notes = db.Column(db.Text, nullable=True)
    is_demo = db.Column(db.Boolean, nullable=False, default=False, index=True)

    user = db.relationship("User", back_populates="progress_records")
    framework = db.relationship("Framework")
    module = db.relationship("LearningModule")
    task = db.relationship("LearningTask", back_populates="progress_records")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "framework_id": self.framework_id,
            "framework_name": self.framework.name if self.framework else None,
            "framework_slug": self.framework.slug if self.framework else None,
            "module_id": self.module_id,
            "module_title": self.module.title if self.module else None,
            "task_id": self.task_id,
            "task_title": self.task.title if self.task else None,
            "task_number": self.task.task_number if self.task else None,
            "status": self.status,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "time_spent_seconds": self.time_spent_seconds,
            "time_spent_minutes": round((self.time_spent_seconds or 0) / 60.0, 1),
            "difficulty_rating": self.difficulty_rating,
            "submission_notes": self.submission_notes or "",
            "is_demo": self.is_demo,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class LearningSession(TimestampMixin, db.Model):
    __tablename__ = "learning_sessions"
    __table_args__ = (
        db.CheckConstraint(
            "active_seconds >= 0", name="ck_session_active_seconds_nonnegative"
        ),
    )

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    framework_id = db.Column(
        db.Integer,
        db.ForeignKey("frameworks.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    module_id = db.Column(
        db.Integer,
        db.ForeignKey("learning_modules.id", ondelete="SET NULL"),
        nullable=True,
    )
    task_id = db.Column(
        db.Integer,
        db.ForeignKey("learning_tasks.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    started_at = db.Column(db.DateTime, default=utcnow, nullable=False, index=True)
    last_heartbeat_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    ended_at = db.Column(db.DateTime, nullable=True)
    active_seconds = db.Column(db.Integer, nullable=False, default=0)
    is_active = db.Column(db.Boolean, nullable=False, default=True, index=True)
    status = db.Column(
        db.Enum(
            "active", "paused", "completed", "abandoned", name="session_status_enum"
        ),
        nullable=False,
        default="active",
    )
    is_demo = db.Column(db.Boolean, nullable=False, default=False, index=True)

    user = db.relationship("User", back_populates="learning_sessions")
    framework = db.relationship("Framework")
    module = db.relationship("LearningModule")
    task = db.relationship("LearningTask", back_populates="sessions")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "framework_id": self.framework_id,
            "framework_name": self.framework.name if self.framework else None,
            "framework_slug": self.framework.slug if self.framework else None,
            "module_id": self.module_id,
            "task_id": self.task_id,
            "task_title": self.task.title if self.task else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "last_heartbeat_at": (
                self.last_heartbeat_at.isoformat() if self.last_heartbeat_at else None
            ),
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
            "active_seconds": self.active_seconds,
            "active_minutes": round((self.active_seconds or 0) / 60.0, 1),
            "is_active": self.is_active,
            "status": self.status,
            "is_demo": self.is_demo,
        }
