from app.extensions import db
from app.models.base import TimestampMixin, utcnow


class AssessmentQuestion(TimestampMixin, db.Model):
    __tablename__ = "assessment_questions"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    framework_id = db.Column(
        db.Integer,
        db.ForeignKey("frameworks.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    assessment_type = db.Column(
        db.Enum("pre", "post", name="assessment_type_enum"),
        nullable=False,
        index=True,
    )
    question_text = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(255), nullable=False)
    option_b = db.Column(db.String(255), nullable=False)
    option_c = db.Column(db.String(255), nullable=False)
    option_d = db.Column(db.String(255), nullable=False)
    correct_option = db.Column(
        db.Enum("A", "B", "C", "D", name="question_option_enum"),
        nullable=False,
    )
    explanation = db.Column(db.Text, nullable=True)
    topic_tag = db.Column(db.String(80), nullable=False, default="fundamentals")
    difficulty = db.Column(
        db.Enum("easy", "medium", name="question_difficulty_enum"),
        nullable=False,
        default="easy",
    )
    question_order = db.Column(db.Integer, nullable=False, default=1)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    framework = db.relationship("Framework", back_populates="assessment_questions")

    def to_dict(self, include_answer: bool = False) -> dict:
        data = {
            "id": self.id,
            "framework_id": self.framework_id,
            "framework_name": self.framework.name if self.framework else None,
            "framework_slug": self.framework.slug if self.framework else None,
            "assessment_type": self.assessment_type,
            "question_text": self.question_text,
            "option_a": self.option_a,
            "option_b": self.option_b,
            "option_c": self.option_c,
            "option_d": self.option_d,
            "topic_tag": self.topic_tag,
            "difficulty": self.difficulty,
            "question_order": self.question_order,
            "is_active": self.is_active,
        }
        if include_answer:
            data["correct_option"] = self.correct_option
            data["explanation"] = self.explanation or ""
        return data


class AssessmentAttempt(TimestampMixin, db.Model):
    __tablename__ = "assessment_attempts"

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
    assessment_type = db.Column(
        db.Enum("pre", "post", name="attempt_type_enum"),
        nullable=False,
        index=True,
    )
    attempt_number = db.Column(db.Integer, nullable=False, default=1)
    score = db.Column(db.Integer, nullable=False, default=0)
    total_questions = db.Column(db.Integer, nullable=False, default=0)
    percentage = db.Column(db.Float, nullable=False, default=0.0)
    time_taken_seconds = db.Column(db.Integer, nullable=False, default=0)
    submitted_at = db.Column(db.DateTime, default=utcnow, nullable=False, index=True)
    is_demo = db.Column(db.Boolean, nullable=False, default=False, index=True)

    user = db.relationship("User", back_populates="assessment_attempts")
    framework = db.relationship("Framework", back_populates="assessment_attempts")
    answers = db.relationship(
        "AssessmentAnswer",
        back_populates="attempt",
        cascade="all, delete-orphan",
    )

    def to_dict(self, include_answers: bool = False) -> dict:
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "framework_id": self.framework_id,
            "framework_name": self.framework.name if self.framework else None,
            "framework_slug": self.framework.slug if self.framework else None,
            "assessment_type": self.assessment_type,
            "attempt_number": self.attempt_number,
            "score": self.score,
            "total_questions": self.total_questions,
            "percentage": round(self.percentage, 1),
            "time_taken_seconds": self.time_taken_seconds,
            "submitted_at": (
                self.submitted_at.isoformat() if self.submitted_at else None
            ),
            "is_demo": self.is_demo,
        }
        if include_answers:
            data["answers"] = [a.to_dict() for a in self.answers]
        return data


class AssessmentAnswer(db.Model):
    __tablename__ = "assessment_answers"
    __table_args__ = (
        db.UniqueConstraint("attempt_id", "question_id", name="uq_attempt_question"),
    )

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    attempt_id = db.Column(
        db.Integer,
        db.ForeignKey("assessment_attempts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question_id = db.Column(
        db.Integer,
        db.ForeignKey("assessment_questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    selected_option = db.Column(
        db.Enum("A", "B", "C", "D", name="answer_option_enum"),
        nullable=True,
    )
    is_correct = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    attempt = db.relationship("AssessmentAttempt", back_populates="answers")
    question = db.relationship("AssessmentQuestion")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "question_id": self.question_id,
            "question_text": self.question.question_text if self.question else None,
            "topic_tag": self.question.topic_tag if self.question else None,
            "option_a": self.question.option_a if self.question else None,
            "option_b": self.question.option_b if self.question else None,
            "option_c": self.question.option_c if self.question else None,
            "option_d": self.question.option_d if self.question else None,
            "selected_option": self.selected_option,
            "correct_option": self.question.correct_option if self.question else None,
            "explanation": self.question.explanation if self.question else "",
            "is_correct": self.is_correct,
        }
