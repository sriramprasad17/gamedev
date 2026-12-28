from app.extensions import db
from app.models.base import TimestampMixin


class Feedback(TimestampMixin, db.Model):
    __tablename__ = "feedback"
    __table_args__ = (
        db.CheckConstraint(
            "overall_rating >= 1 AND overall_rating <= 5",
            name="ck_feedback_overall_rating",
        ),
        db.CheckConstraint(
            "difficulty_rating >= 1 AND difficulty_rating <= 5",
            name="ck_feedback_difficulty_rating",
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
    overall_rating = db.Column(db.Integer, nullable=False)
    difficulty_rating = db.Column(db.Integer, nullable=False)
    learning_experience = db.Column(db.Text, nullable=False)
    challenges_faced = db.Column(db.Text, nullable=True)
    suggestions = db.Column(db.Text, nullable=True)
    is_demo = db.Column(db.Boolean, nullable=False, default=False, index=True)

    user = db.relationship("User", back_populates="feedback_entries")
    framework = db.relationship("Framework", back_populates="feedback_entries")

    def to_dict(self, include_user: bool = False) -> dict:
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "framework_id": self.framework_id,
            "framework_name": self.framework.name if self.framework else None,
            "framework_slug": self.framework.slug if self.framework else None,
            "overall_rating": self.overall_rating,
            "difficulty_rating": self.difficulty_rating,
            "learning_experience": self.learning_experience,
            "challenges_faced": self.challenges_faced or "",
            "suggestions": self.suggestions or "",
            "is_demo": self.is_demo,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_user and self.user:
            data["student_name"] = self.user.full_name
            data["student_email"] = self.user.email
        return data
