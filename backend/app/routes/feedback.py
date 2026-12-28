from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import Feedback
from app.utils.auth import auth_required, get_current_user
from app.utils.helpers import resolve_framework
from app.utils.validators import validate_rating, require_fields

feedback_bp = Blueprint("feedback", __name__, url_prefix="/api/feedback")


@feedback_bp.get("/mine")
@auth_required
def my_feedback():
    user = get_current_user()
    rows = (
        Feedback.query.filter_by(user_id=user.id)
        .order_by(Feedback.created_at.desc())
        .all()
    )
    return jsonify({"feedback": [r.to_dict() for r in rows]}), 200


@feedback_bp.get("/framework/<identifier>")
def framework_feedback(identifier):
    fw = resolve_framework(identifier)
    if not fw:
        return jsonify({"error": "Framework not found."}), 404
    scope = (request.args.get("data_scope") or "real").lower()
    query = Feedback.query.filter_by(framework_id=fw.id)
    if scope == "real":
        query = query.filter(Feedback.is_demo.is_(False))
    elif scope == "demo":
        query = query.filter(Feedback.is_demo.is_(True))
    rows = query.order_by(Feedback.created_at.desc()).limit(50).all()
    return (
        jsonify(
            {
                "framework": fw.to_dict(),
                "feedback": [r.to_dict(include_user=False) for r in rows],
            }
        ),
        200,
    )


@feedback_bp.post("/")
@feedback_bp.post("")
@auth_required
def create_feedback():
    user = get_current_user()
    data = request.get_json(silent=True) or {}
    err = require_fields(
        data, ["overall_rating", "difficulty_rating", "learning_experience"]
    )
    if err:
        return jsonify({"error": err}), 400

    fw = resolve_framework(data.get("framework_id") or data.get("framework_slug"))
    if not fw:
        return jsonify({"error": "Please select a valid framework."}), 400

    for key, label in [
        ("overall_rating", "Overall experience rating"),
        ("difficulty_rating", "Difficulty rating"),
    ]:
        r_err = validate_rating(data.get(key), label)
        if r_err:
            return jsonify({"error": r_err}), 400

    experience = data["learning_experience"].strip()
    if len(experience) < 10:
        return (
            jsonify(
                {"error": "Please share at least 10 characters about your learning experience."}
            ),
            400,
        )

    entry = Feedback(
        user_id=user.id,
        framework_id=fw.id,
        overall_rating=int(data["overall_rating"]),
        difficulty_rating=int(data["difficulty_rating"]),
        learning_experience=experience,
        challenges_faced=(data.get("challenges_faced") or "").strip() or None,
        suggestions=(data.get("suggestions") or "").strip() or None,
        is_demo=user.is_demo,
    )
    try:
        db.session.add(entry)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to submit feedback."}), 500

    return (
        jsonify(
            {
                "message": "Thank you! Your feedback has been recorded.",
                "feedback": entry.to_dict(),
            }
        ),
        201,
    )


@feedback_bp.put("/<int:feedback_id>")
@auth_required
def update_feedback(feedback_id):
    user = get_current_user()
    entry = db.session.get(Feedback, feedback_id)
    if not entry:
        return jsonify({"error": "Feedback not found."}), 404
    if entry.user_id != user.id and user.role != "admin":
        return jsonify({"error": "Forbidden."}), 403

    data = request.get_json(silent=True) or {}
    if "overall_rating" in data:
        r_err = validate_rating(data["overall_rating"], "Overall experience rating")
        if r_err:
            return jsonify({"error": r_err}), 400
        entry.overall_rating = int(data["overall_rating"])
    if "difficulty_rating" in data:
        r_err = validate_rating(data["difficulty_rating"], "Difficulty rating")
        if r_err:
            return jsonify({"error": r_err}), 400
        entry.difficulty_rating = int(data["difficulty_rating"])
    if "learning_experience" in data:
        text = (data["learning_experience"] or "").strip()
        if len(text) < 10:
            return (
                jsonify({"error": "Learning experience must be at least 10 characters."}),
                400,
            )
        entry.learning_experience = text
    if "challenges_faced" in data:
        entry.challenges_faced = (data["challenges_faced"] or "").strip() or None
    if "suggestions" in data:
        entry.suggestions = (data["suggestions"] or "").strip() or None

    db.session.commit()
    return jsonify({"message": "Feedback updated.", "feedback": entry.to_dict()}), 200


@feedback_bp.delete("/<int:feedback_id>")
@auth_required
def delete_feedback(feedback_id):
    user = get_current_user()
    entry = db.session.get(Feedback, feedback_id)
    if not entry:
        return jsonify({"error": "Feedback not found."}), 404
    if entry.user_id != user.id and user.role != "admin":
        return jsonify({"error": "Forbidden."}), 403

    db.session.delete(entry)
    db.session.commit()
    return jsonify({"message": "Feedback deleted."}), 200
