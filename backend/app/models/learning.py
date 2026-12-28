from app.extensions import db
from app.models.base import TimestampMixin


class LearningModule(TimestampMixin, db.Model):
    __tablename__ = "learning_modules"
    __table_args__ = (
        db.UniqueConstraint(
            "framework_id", "module_number", name="uq_framework_module_number"
        ),
    )

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    framework_id = db.Column(
        db.Integer,
        db.ForeignKey("frameworks.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    module_number = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(180), nullable=False)
    description = db.Column(db.Text, nullable=False)
    objectives = db.Column(db.JSON, nullable=False, default=list)
    learning_materials = db.Column(db.JSON, nullable=False, default=list)
    expected_outcome = db.Column(db.Text, nullable=False)
    estimated_minutes = db.Column(db.Integer, nullable=False, default=45)
    difficulty_level = db.Column(
        db.Enum("beginner", "easy", "intermediate", name="module_difficulty_enum"),
        nullable=False,
        default="beginner",
    )
    is_published = db.Column(db.Boolean, nullable=False, default=True)

    framework = db.relationship("Framework", back_populates="modules")
    tasks = db.relationship(
        "LearningTask",
        back_populates="module",
        cascade="all, delete-orphan",
        order_by="LearningTask.task_number",
    )

    def to_dict(self, include_tasks: bool = False) -> dict:
        data = {
            "id": self.id,
            "framework_id": self.framework_id,
            "framework_slug": self.framework.slug if self.framework else None,
            "framework_name": self.framework.name if self.framework else None,
            "module_number": self.module_number,
            "title": self.title,
            "description": self.description,
            "objectives": self.objectives or [],
            "learning_materials": self.learning_materials or [],
            "expected_outcome": self.expected_outcome,
            "estimated_minutes": self.estimated_minutes,
            "difficulty_level": self.difficulty_level,
            "is_published": self.is_published,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_tasks:
            data["tasks"] = [t.to_dict() for t in self.tasks]
        return data


class LearningTask(TimestampMixin, db.Model):
    __tablename__ = "learning_tasks"
    __table_args__ = (
        db.UniqueConstraint(
            "framework_id", "task_number", name="uq_framework_task_number"
        ),
    )

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    module_id = db.Column(
        db.Integer,
        db.ForeignKey("learning_modules.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    framework_id = db.Column(
        db.Integer,
        db.ForeignKey("frameworks.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    task_number = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(180), nullable=False)
    instructions = db.Column(db.Text, nullable=False)
    steps = db.Column(db.JSON, nullable=False, default=list)
    expected_outcome = db.Column(db.Text, nullable=False)
    estimated_minutes = db.Column(db.Integer, nullable=False, default=30)
    submission_prompt = db.Column(db.String(255), nullable=True)

    module = db.relationship("LearningModule", back_populates="tasks")
    framework = db.relationship("Framework", back_populates="tasks")
    progress_records = db.relationship(
        "UserProgress", back_populates="task", cascade="all, delete-orphan"
    )
    sessions = db.relationship(
        "LearningSession", back_populates="task", cascade="all, delete-orphan"
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "module_id": self.module_id,
            "framework_id": self.framework_id,
            "framework_slug": self.framework.slug if self.framework else None,
            "framework_name": self.framework.name if self.framework else None,
            "module_number": self.module.module_number if self.module else None,
            "module_title": self.module.title if self.module else None,
            "task_number": self.task_number,
            "title": self.title,
            "instructions": self.instructions,
            "steps": self.steps or [],
            "expected_outcome": self.expected_outcome,
            "estimated_minutes": self.estimated_minutes,
            "submission_prompt": self.submission_prompt or "",
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
