from app.extensions import db
from app.models.base import TimestampMixin


class Framework(TimestampMixin, db.Model):
    __tablename__ = "frameworks"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    slug = db.Column(db.String(80), unique=True, nullable=False, index=True)
    tagline = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    primary_language = db.Column(db.String(80), nullable=False)
    difficulty_label = db.Column(db.String(40), nullable=False, default="Beginner Friendly")
    paradigm = db.Column(db.String(120), nullable=False)
    best_for = db.Column(db.String(200), nullable=False)
    learning_curve_note = db.Column(db.Text, nullable=False)
    official_url = db.Column(db.String(255), nullable=True)
    accent_color = db.Column(db.String(20), nullable=False, default="#38bdf8")
    icon_key = db.Column(db.String(40), nullable=False, default="gamepad")
    estimated_total_hours = db.Column(db.Float, nullable=False, default=5.0)
    display_order = db.Column(db.Integer, nullable=False, default=0)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    # Relationships
    modules = db.relationship(
        "LearningModule",
        back_populates="framework",
        cascade="all, delete-orphan",
        order_by="LearningModule.module_number",
    )
    tasks = db.relationship(
        "LearningTask",
        back_populates="framework",
        cascade="all, delete-orphan",
        order_by="LearningTask.task_number",
    )
    assessment_questions = db.relationship(
        "AssessmentQuestion",
        back_populates="framework",
        cascade="all, delete-orphan",
    )
    assessment_attempts = db.relationship(
        "AssessmentAttempt",
        back_populates="framework",
        cascade="all, delete-orphan",
    )
    feedback_entries = db.relationship(
        "Feedback",
        back_populates="framework",
        cascade="all, delete-orphan",
    )

    def to_dict(self, include_counts: bool = False) -> dict:
        data = {
            "id": self.id,
            "name": self.name,
            "slug": self.slug,
            "tagline": self.tagline,
            "description": self.description,
            "primary_language": self.primary_language,
            "difficulty_label": self.difficulty_label,
            "paradigm": self.paradigm,
            "best_for": self.best_for,
            "learning_curve_note": self.learning_curve_note,
            "official_url": self.official_url or "",
            "accent_color": self.accent_color,
            "icon_key": self.icon_key,
            "estimated_total_hours": self.estimated_total_hours,
            "display_order": self.display_order,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_counts:
            data["module_count"] = len(self.modules)
            data["task_count"] = len(self.tasks)
            data["pre_test_count"] = sum(
                1
                for q in self.assessment_questions
                if q.assessment_type == "pre" and q.is_active
            )
            data["post_test_count"] = sum(
                1
                for q in self.assessment_questions
                if q.assessment_type == "post" and q.is_active
            )
        return data
