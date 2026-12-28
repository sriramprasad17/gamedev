from flask import Blueprint, jsonify
from app.models import Framework, LearningTask, UserProgress, LearningSession
from app.utils.auth import auth_required, get_current_user
from app.utils.helpers import resolve_framework

progress_bp = Blueprint("progress", __name__, url_prefix="/api/progress")


@progress_bp.get("/summary")
@auth_required
def get_summary():
    user = get_current_user()
    frameworks = (
        Framework.query.filter_by(is_active=True)
        .order_by(Framework.display_order, Framework.id)
        .all()
    )
    total_tasks = LearningTask.query.count()
    rows = UserProgress.query.filter_by(user_id=user.id).all()

    completed = sum(1 for r in rows if r.status == "completed")
    in_progress = sum(1 for r in rows if r.status == "in_progress")
    total_seconds = sum((r.time_spent_seconds or 0) for r in rows)

    by_framework = []
    for fw in frameworks:
        fw_total = len(fw.tasks)
        fw_rows = [r for r in rows if r.framework_id == fw.id]
        fw_completed = sum(1 for r in fw_rows if r.status == "completed")
        fw_in_progress = sum(1 for r in fw_rows if r.status == "in_progress")
        fw_sec = sum((r.time_spent_seconds or 0) for r in fw_rows)
        ratings = [
            r.difficulty_rating for r in fw_rows if r.difficulty_rating is not None
        ]
        by_framework.append(
            {
                "framework_id": fw.id,
                "name": fw.name,
                "slug": fw.slug,
                "accent_color": fw.accent_color,
                "total_tasks": fw_total,
                "completed_tasks": fw_completed,
                "in_progress_tasks": fw_in_progress,
                "pending_tasks": max(fw_total - fw_completed, 0),
                "progress_percentage": (
                    round((fw_completed / fw_total) * 100.0, 1) if fw_total > 0 else 0.0
                ),
                "time_spent_seconds": fw_sec,
                "time_spent_hours": round(fw_sec / 3600.0, 2),
                "avg_difficulty_rating": (
                    round(sum(ratings) / len(ratings), 2) if ratings else None
                ),
            }
        )

    return (
        jsonify(
            {
                "overall": {
                    "total_tasks": total_tasks,
                    "completed_tasks": completed,
                    "in_progress_tasks": in_progress,
                    "pending_tasks": max(total_tasks - completed, 0),
                    "progress_percentage": (
                        round((completed / total_tasks) * 100.0, 1)
                        if total_tasks > 0
                        else 0.0
                    ),
                    "total_learning_seconds": total_seconds,
                    "total_learning_hours": round(total_seconds / 3600.0, 2),
                },
                "frameworks": by_framework,
            }
        ),
        200,
    )


@progress_bp.get("/framework/<identifier>")
@auth_required
def get_framework_progress(identifier):
    fw = resolve_framework(identifier)
    if not fw:
        return jsonify({"error": "Framework not found."}), 404
    user = get_current_user()
    rows = (
        UserProgress.query.filter_by(user_id=user.id, framework_id=fw.id)
        .order_by(UserProgress.task_id)
        .all()
    )
    total = len(fw.tasks)
    completed = sum(1 for r in rows if r.status == "completed")
    return (
        jsonify(
            {
                "framework": fw.to_dict(),
                "total_tasks": total,
                "completed_tasks": completed,
                "pending_tasks": max(total - completed, 0),
                "progress_percentage": (
                    round((completed / total) * 100.0, 1) if total > 0 else 0.0
                ),
                "records": [r.to_dict() for r in rows],
            }
        ),
        200,
    )


@progress_bp.get("/history")
@auth_required
def get_history():
    user = get_current_user()
    progress_rows = (
        UserProgress.query.filter_by(user_id=user.id)
        .order_by(UserProgress.updated_at.desc())
        .all()
    )
    sessions = (
        LearningSession.query.filter_by(user_id=user.id)
        .order_by(LearningSession.started_at.desc())
        .limit(50)
        .all()
    )
    return (
        jsonify(
            {
                "progress_records": [r.to_dict() for r in progress_rows],
                "sessions": [s.to_dict() for s in sessions],
            }
        ),
        200,
    )
