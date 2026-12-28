from app.extensions import db, bcrypt
from app.models.base import TimestampMixin


class User(TimestampMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(
        db.Enum("student", "admin", name="user_role_enum"),
        nullable=False,
        default="student",
        index=True,
    )
    institution = db.Column(db.String(150), nullable=True)
    experience_level = db.Column(
        db.Enum(
            "complete_beginner",
            "some_programming",
            "basic_gamedev",
            name="experience_level_enum",
        ),
        nullable=False,
        default="complete_beginner",
    )
    bio = db.Column(db.Text, nullable=True)
    is_demo = db.Column(db.Boolean, nullable=False, default=False, index=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    # Relationships
    progress_records = db.relationship(
        "UserProgress", back_populates="user", cascade="all, delete-orphan"
    )
    learning_sessions = db.relationship(
        "LearningSession", back_populates="user", cascade="all, delete-orphan"
    )
    assessment_attempts = db.relationship(
        "AssessmentAttempt", back_populates="user", cascade="all, delete-orphan"
    )
    feedback_entries = db.relationship(
        "Feedback", back_populates="user", cascade="all, delete-orphan"
    )

    def set_password(self, raw_password: str) -> None:
        self.password_hash = bcrypt.generate_password_hash(raw_password).decode("utf-8")

    def check_password(self, raw_password: str) -> bool:
        return bcrypt.check_password_hash(self.password_hash, raw_password)

    def to_dict(self, include_stats: bool = False) -> dict:
        data = {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "role": self.role,
            "institution": self.institution or "",
            "experience_level": self.experience_level,
            "bio": self.bio or "",
            "is_demo": self.is_demo,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_stats:
            completed = sum(
                1 for p in self.progress_records if p.status == "completed"
            )
            total_seconds = sum(
                (p.time_spent_seconds or 0) for p in self.progress_records
            )
            data["completed_tasks"] = completed
            data["total_learning_hours"] = round(total_seconds / 3600.0, 2)
            data["assessment_attempts_count"] = len(self.assessment_attempts)
            data["feedback_count"] = len(self.feedback_entries)
        return data
