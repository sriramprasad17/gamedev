from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import LearningTask, UserProgress, LearningSession
from app.models.base import utcnow
from app.utils.auth import auth_required, get_current_user
from app.utils.helpers import resolve_framework
from app.utils.validators import validate_rating

tasks_bp = Blueprint("tasks", __name__, url_prefix="/api/tasks")


@tasks_bp.get("/framework/<identifier>")
@auth_required
def list_tasks_for_framework(identifier):
    fw = resolve_framework(identifier)
    if not fw:
        return jsonify({"error": "Framework not found."}), 404

    user = get_current_user()
    tasks = (
        LearningTask.query.filter_by(framework_id=fw.id)
        .order_by(LearningTask.task_number)
        .all()
    )
    prog_rows = UserProgress.query.filter_by(user_id=user.id, framework_id=fw.id).all()
    prog_map = {p.task_id: p.to_dict() for p in prog_rows}

    active_sessions = LearningSession.query.filter_by(
        user_id=user.id, framework_id=fw.id, is_active=True
    ).all()
    active_map = {s.task_id: s.to_dict() for s in active_sessions}

    output = []
    for t in tasks:
        item = t.to_dict()
        item["progress"] = prog_map.get(t.id) or {
            "status": "not_started",
            "time_spent_seconds": 0,
            "time_spent_minutes": 0.0,
            "difficulty_rating": None,
            "submission_notes": "",
        }
        item["active_session"] = active_map.get(t.id)
        output.append(item)

    return jsonify({"framework": fw.to_dict(), "tasks": output}), 200


@tasks_bp.get("/<int:task_id>")
@auth_required
def get_task(task_id):
    user = get_current_user()
    task = db.session.get(LearningTask, task_id)
    if not task:
        return jsonify({"error": "Task not found."}), 404

    # Opening a task MUST NOT mark it as completed or started.
    progress = UserProgress.query.filter_by(user_id=user.id, task_id=task.id).first()
    active_session = (
        LearningSession.query.filter_by(
            user_id=user.id, task_id=task.id, is_active=True
        )
        .order_by(LearningSession.started_at.desc())
        .first()
    )
    item = task.to_dict()
    item["progress"] = (
        progress.to_dict()
        if progress
        else {
            "status": "not_started",
            "time_spent_seconds": 0,
            "time_spent_minutes": 0.0,
            "difficulty_rating": None,
            "submission_notes": "",
        }
    )
    item["active_session"] = active_session.to_dict() if active_session else None
    item["module"] = task.module.to_dict() if task.module else None
    return jsonify({"task": item}), 200


@tasks_bp.post("/<int:task_id>/start")
@auth_required
def start_task(task_id):
    user = get_current_user()
    task = db.session.get(LearningTask, task_id)
    if not task:
        return jsonify({"error": "Task not found."}), 404

    now = utcnow()
    progress = UserProgress.query.filter_by(user_id=user.id, task_id=task.id).first()
    if not progress:
        progress = UserProgress(
            user_id=user.id,
            framework_id=task.framework_id,
            module_id=task.module_id,
            task_id=task.id,
            status="in_progress",
            started_at=now,
            time_spent_seconds=0,
            is_demo=user.is_demo,
        )
        db.session.add(progress)
    elif progress.status == "not_started":
        progress.status = "in_progress"
        progress.started_at = progress.started_at or now

    # Pause any other active session belonging to this user so only one task timer runs at a time
    other_active = LearningSession.query.filter(
        LearningSession.user_id == user.id,
        LearningSession.is_active.is_(True),
        LearningSession.task_id != task.id,
    ).all()
    for other in other_active:
        other.status = "paused"
        other.is_active = False
        other.ended_at = now

    session = (
        LearningSession.query.filter_by(
            user_id=user.id, task_id=task.id, is_active=True
        )
        .order_by(LearningSession.started_at.desc())
        .first()
    )
    if not session:
        session = LearningSession(
            user_id=user.id,
            framework_id=task.framework_id,
            module_id=task.module_id,
            task_id=task.id,
            started_at=now,
            last_heartbeat_at=now,
            active_seconds=0,
            is_active=True,
            status="active",
            is_demo=user.is_demo,
        )
        db.session.add(session)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Could not start task session."}), 500

    return (
        jsonify(
            {
                "message": "Task session started. Active learning timer is running.",
                "progress": progress.to_dict(),
                "session": session.to_dict(),
            }
        ),
        200,
    )


@tasks_bp.post("/<int:task_id>/complete")
@auth_required
def complete_task(task_id):
    user = get_current_user()
    task = db.session.get(LearningTask, task_id)
    if not task:
        return jsonify({"error": "Task not found."}), 404

    data = request.get_json(silent=True) or {}
    diff_rating = data.get("difficulty_rating")
    if diff_rating is not None:
        r_err = validate_rating(diff_rating, "Difficulty rating")
        if r_err:
            return jsonify({"error": r_err}), 400
        diff_rating = int(diff_rating)
    else:
        return (
            jsonify(
                {"error": "Please provide a difficulty rating (1–5) before submitting."}
            ),
            400,
        )

    submission_notes = (data.get("submission_notes") or "").strip()
    if len(submission_notes) > 2000:
        return (
            jsonify({"error": "Submission notes must be 2000 characters or fewer."}),
            400,
        )

    now = utcnow()
    progress = UserProgress.query.filter_by(user_id=user.id, task_id=task.id).first()
    if not progress:
        progress = UserProgress(
            user_id=user.id,
            framework_id=task.framework_id,
            module_id=task.module_id,
            task_id=task.id,
            status="in_progress",
            started_at=now,
            time_spent_seconds=0,
            is_demo=user.is_demo,
        )
        db.session.add(progress)

    # Flush final active session seconds safely (capped to prevent idle inflation)
    active_sessions = LearningSession.query.filter_by(
        user_id=user.id, task_id=task.id, is_active=True
    ).all()

    added_seconds = 0
    for sess in active_sessions:
        client_delta = data.get("final_active_delta_seconds")
        wall_elapsed = max(0, int((now - sess.last_heartbeat_at).total_seconds()))
        if client_delta is not None:
            try:
                delta = max(0, min(int(client_delta), wall_elapsed + 2, 60))
            except (TypeError, ValueError):
                delta = min(wall_elapsed, 60)
        else:
            delta = min(wall_elapsed, 60)
        sess.active_seconds = (sess.active_seconds or 0) + delta
        sess.last_heartbeat_at = now
        sess.ended_at = now
        sess.status = "completed"
        sess.is_active = False
        added_seconds += delta

    # Recalculate authoritative total active seconds from all sessions for this user+task
    db.session.flush()
    all_task_sessions = LearningSession.query.filter_by(
        user_id=user.id, task_id=task.id
    ).all()
    total_session_seconds = sum((s.active_seconds or 0) for s in all_task_sessions)
    progress.time_spent_seconds = max(
        progress.time_spent_seconds or 0, total_session_seconds
    )

    progress.status = "completed"
    progress.started_at = progress.started_at or now
    progress.completed_at = progress.completed_at or now
    progress.difficulty_rating = diff_rating
    progress.submission_notes = submission_notes or progress.submission_notes

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to complete task."}), 500

    # Calculate updated framework progress percentage
    total_fw_tasks = LearningTask.query.filter_by(framework_id=task.framework_id).count()
    completed_fw_tasks = UserProgress.query.filter_by(
        user_id=user.id, framework_id=task.framework_id, status="completed"
    ).count()
    fw_pct = (
        round((completed_fw_tasks / total_fw_tasks) * 100.0, 1)
        if total_fw_tasks > 0
        else 0.0
    )

    return (
        jsonify(
            {
                "message": "Task marked as completed and saved.",
                "progress": progress.to_dict(),
                "framework_progress_percentage": fw_pct,
                "added_seconds": added_seconds,
            }
        ),
        200,
    )
