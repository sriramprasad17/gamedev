from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import (
    AssessmentQuestion,
    AssessmentAttempt,
    AssessmentAnswer,
    Framework,
)
from app.models.base import utcnow
from app.utils.auth import auth_required, get_current_user
from app.utils.helpers import resolve_framework
from app.utils.validators import VALID_ASSESSMENT_TYPES, VALID_OPTIONS

assessments_bp = Blueprint("assessments", __name__, url_prefix="/api/assessments")


@assessments_bp.get("/framework/<identifier>/questions")
@auth_required
def get_questions(identifier):
    fw = resolve_framework(identifier)
    if not fw:
        return jsonify({"error": "Framework not found."}), 404

    assessment_type = (request.args.get("type") or "pre").strip().lower()
    if assessment_type not in VALID_ASSESSMENT_TYPES:
        return (
            jsonify({"error": "Invalid assessment type. Use 'pre' or 'post'."}),
            400,
        )

    questions = (
        AssessmentQuestion.query.filter_by(
            framework_id=fw.id, assessment_type=assessment_type, is_active=True
        )
        .order_by(AssessmentQuestion.question_order, AssessmentQuestion.id)
        .all()
    )
    user = get_current_user()
    previous_attempts = (
        AssessmentAttempt.query.filter_by(
            user_id=user.id, framework_id=fw.id, assessment_type=assessment_type
        )
        .order_by(AssessmentAttempt.submitted_at.desc())
        .all()
    )

    return (
        jsonify(
            {
                "framework": fw.to_dict(),
                "assessment_type": assessment_type,
                "questions": [q.to_dict(include_answer=False) for q in questions],
                "previous_attempts": [a.to_dict() for a in previous_attempts],
            }
        ),
        200,
    )


@assessments_bp.post("/submit")
@auth_required
def submit_assessment():
    """
    Create a brand-new timestamped assessment attempt without overwriting prior attempts.
    """
    user = get_current_user()
    data = request.get_json(silent=True) or {}

    fw = resolve_framework(data.get("framework_id") or data.get("framework_slug"))
    if not fw:
        return jsonify({"error": "Valid framework_id or framework_slug is required."}), 400

    assessment_type = (data.get("assessment_type") or "").strip().lower()
    if assessment_type not in VALID_ASSESSMENT_TYPES:
        return (
            jsonify({"error": "assessment_type must be 'pre' or 'post'."}),
            400,
        )

    answers_payload = data.get("answers")
    if not isinstance(answers_payload, dict) or not answers_payload:
        return (
            jsonify({"error": "Please answer the questions before submitting."}),
            400,
        )

    time_taken_seconds = 0
    if data.get("time_taken_seconds") is not None:
        try:
            time_taken_seconds = max(0, min(int(data["time_taken_seconds"]), 7200))
        except (TypeError, ValueError):
            time_taken_seconds = 0

    questions = (
        AssessmentQuestion.query.filter_by(
            framework_id=fw.id, assessment_type=assessment_type, is_active=True
        )
        .order_by(AssessmentQuestion.question_order, AssessmentQuestion.id)
        .all()
    )
    if not questions:
        return (
            jsonify({"error": "No active questions configured for this assessment."}),
            404,
        )

    # Validate every question has a valid option A/B/C/D
    cleaned_answers = {}
    for q in questions:
        raw_choice = answers_payload.get(str(q.id))
        if raw_choice is None:
            raw_choice = answers_payload.get(q.id)
        if not raw_choice:
            return (
                jsonify(
                    {
                        "error": f"Please answer all {len(questions)} questions before submitting."
                    }
                ),
                400,
            )
        choice = str(raw_choice).strip().upper()
        if choice not in VALID_OPTIONS:
            return (
                jsonify({"error": f"Invalid option '{choice}' for question {q.id}."}),
                400,
            )
        cleaned_answers[q.id] = choice

    # Calculate next immutable attempt number
    last_attempt = (
        AssessmentAttempt.query.filter_by(
            user_id=user.id, framework_id=fw.id, assessment_type=assessment_type
        )
        .order_by(AssessmentAttempt.attempt_number.desc())
        .first()
    )
    attempt_number = (last_attempt.attempt_number + 1) if last_attempt else 1

    score = 0
    attempt = AssessmentAttempt(
        user_id=user.id,
        framework_id=fw.id,
        assessment_type=assessment_type,
        attempt_number=attempt_number,
        score=0,
        total_questions=len(questions),
        percentage=0.0,
        time_taken_seconds=time_taken_seconds,
        submitted_at=utcnow(),
        is_demo=user.is_demo,
    )
    db.session.add(attempt)
    db.session.flush()

    for q in questions:
        selected = cleaned_answers[q.id]
        is_correct = selected == q.correct_option
        if is_correct:
            score += 1
        db.session.add(
            AssessmentAnswer(
                attempt_id=attempt.id,
                question_id=q.id,
                selected_option=selected,
                is_correct=is_correct,
            )
        )

    attempt.score = score
    attempt.percentage = round((score / len(questions)) * 100.0, 1)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to save assessment attempt."}), 500

    return (
        jsonify(
            {
                "message": f"{assessment_type.title()}-test submitted successfully (Attempt #{attempt_number}).",
                "attempt": attempt.to_dict(include_answers=True),
            }
        ),
        201,
    )


@assessments_bp.get("/attempts")
@auth_required
def list_attempts():
    user = get_current_user()
    framework_param = request.args.get("framework")
    query = AssessmentAttempt.query.filter_by(user_id=user.id)
    if framework_param:
        fw = resolve_framework(framework_param)
        if fw:
            query = query.filter_by(framework_id=fw.id)
    attempts = query.order_by(AssessmentAttempt.submitted_at.desc()).all()
    return jsonify({"attempts": [a.to_dict() for a in attempts]}), 200


@assessments_bp.get("/attempts/<int:attempt_id>")
@auth_required
def get_attempt_detail(attempt_id):
    user = get_current_user()
    attempt = AssessmentAttempt.query.get(attempt_id)
    if not attempt:
        return jsonify({"error": "Attempt not found."}), 404
    if attempt.user_id != user.id and user.role != "admin":
        return jsonify({"error": "Forbidden."}), 403
    return jsonify({"attempt": attempt.to_dict(include_answers=True)}), 200


@assessments_bp.get("/framework/<identifier>/summary")
@auth_required
def framework_assessment_summary(identifier):
    fw = resolve_framework(identifier)
    if not fw:
        return jsonify({"error": "Framework not found."}), 404
    user = get_current_user()
    attempts = (
        AssessmentAttempt.query.filter_by(user_id=user.id, framework_id=fw.id)
        .order_by(AssessmentAttempt.submitted_at.asc())
        .all()
    )
    pre = [a for a in attempts if a.assessment_type == "pre"]
    post = [a for a in attempts if a.assessment_type == "post"]
    first_pre = pre[0].percentage if pre else None
    latest_post = post[-1].percentage if post else None
    improvement = (
        round(latest_post - first_pre, 1)
        if first_pre is not None and latest_post is not None
        else None
    )
    return (
        jsonify(
            {
                "framework": fw.to_dict(),
                "pre_attempts": [a.to_dict() for a in pre],
                "post_attempts": [a.to_dict() for a in post],
                "first_pre_score": first_pre,
                "latest_post_score": latest_post,
                "improvement": improvement,
            }
        ),
        200,
    )
