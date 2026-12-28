from flask import Blueprint, request, jsonify, current_app
from app.extensions import db
from app.models import LearningSession, LearningTask, UserProgress
from app.models.base import utcnow
from app.utils.auth import auth_required, get_current_user

sessions_bp = Blueprint("sessions", __name__, url_prefix="/api/sessions")


def _sync_progress_seconds(user_id: int, task_id: int):
    sessions = LearningSession.query.filter_by(user_id=user_id, task_id=task_id).all()
    total = sum((s.active_seconds or 0) for s in sessions)
    progress = UserProgress.query.filter_by(user_id=user_id, task_id=task_id).first()
    if progress:
        progress.time_spent_seconds = max(progress.time_spent_seconds or 0, total)
    return total


@sessions_bp.get("/active")
@auth_required
def get_active_session():
    user = get_current_user()
    sess = (
        LearningSession.query.filter_by(user_id=user.id, is_active=True)
        .order_by(LearningSession.started_at.desc())
        .first()
    )
    return jsonify({"session": sess.to_dict() if sess else None}), 200


@sessions_bp.post("/start")
@auth_required
def start_session():
    user = get_current_user()
    data = request.get_json(silent=True) or {}
    task_id = data.get("task_id")
    if not task_id:
        return jsonify({"error": "task_id is required."}), 400

    task = LearningTask.query.get(task_id)
    if not task:
        return jsonify({"error": "Task not found."}), 404

    now = utcnow()
    # Pause any other active session
    for other in LearningSession.query.filter_by(
        user_id=user.id, is_active=True
    ).all():
        if other.task_id != task.id:
            other.is_active = False
            other.status = "paused"
            other.ended_at = now

    existing = LearningSession.query.filter_by(
        user_id=user.id, task_id=task.id, is_active=True
    ).first()
    if existing:
        existing.last_heartbeat_at = now
        existing.status = "active"
        db.session.commit()
        return jsonify({"session": existing.to_dict(), "reused": True}), 200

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

    sess = LearningSession(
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
    db.session.add(sess)
    db.session.commit()
    return jsonify({"session": sess.to_dict(), "reused": False}), 201


@sessions_bp.post("/<int:session_id>/heartbeat")
@auth_required
def heartbeat(session_id):
    user = get_current_user()
    sess = LearningSession.query.filter_by(id=session_id, user_id=user.id).first()
    if not sess:
        return jsonify({"error": "Session not found."}), 404
    if not sess.is_active or sess.status != "active":
        return jsonify({"error": "Session is not currently active."}), 409

    data = request.get_json(silent=True) or {}
    now = utcnow()
    max_cap = current_app.config.get("MAX_HEARTBEAT_DELTA_SECONDS", 60)
    wall_elapsed = max(0, int((now - sess.last_heartbeat_at).total_seconds()))

    # Never trust blind client values; bound by wall clock AND max_cap per heartbeat
    raw_delta = data.get("delta_seconds")
    if raw_delta is not None:
        try:
            delta = max(0, min(int(raw_delta), wall_elapsed + 2, max_cap))
        except (TypeError, ValueError):
            return jsonify({"error": "delta_seconds must be an integer."}), 400
    else:
        delta = min(wall_elapsed, max_cap)

    sess.active_seconds = (sess.active_seconds or 0) + delta
    sess.last_heartbeat_at = now
    total_task_seconds = _sync_progress_seconds(user.id, sess.task_id)
    db.session.commit()

    return (
        jsonify(
            {
                "session": sess.to_dict(),
                "added_seconds": delta,
                "total_task_seconds": total_task_seconds,
            }
        ),
        200,
    )


@sessions_bp.post("/<int:session_id>/pause")
@auth_required
def pause_session(session_id):
    user = get_current_user()
    sess = LearningSession.query.filter_by(id=session_id, user_id=user.id).first()
    if not sess:
        return jsonify({"error": "Session not found."}), 404

    data = request.get_json(silent=True) or {}
    now = utcnow()
    if sess.is_active and sess.status == "active":
        max_cap = current_app.config.get("MAX_HEARTBEAT_DELTA_SECONDS", 60)
        wall_elapsed = max(0, int((now - sess.last_heartbeat_at).total_seconds()))
        raw_delta = data.get("delta_seconds")
        if raw_delta is not None:
            try:
                delta = max(0, min(int(raw_delta), wall_elapsed + 2, max_cap))
            except (TypeError, ValueError):
                delta = 0
        else:
            delta = min(wall_elapsed, max_cap)
        sess.active_seconds = (sess.active_seconds or 0) + delta

    sess.status = "paused"
    sess.last_heartbeat_at = now
    total_task_seconds = _sync_progress_seconds(user.id, sess.task_id)
    db.session.commit()
    return (
        jsonify(
            {
                "session": sess.to_dict(),
                "total_task_seconds": total_task_seconds,
            }
        ),
        200,
    )


@sessions_bp.post("/<int:session_id>/resume")
@auth_required
def resume_session(session_id):
    user = get_current_user()
    sess = LearningSession.query.filter_by(id=session_id, user_id=user.id).first()
    if not sess:
        return jsonify({"error": "Session not found."}), 404
    if sess.status == "completed":
        return jsonify({"error": "Cannot resume a completed session."}), 400

    now = utcnow()
    for other in LearningSession.query.filter(
        LearningSession.user_id == user.id,
        LearningSession.is_active.is_(True),
        LearningSession.id != sess.id,
    ).all():
        other.is_active = False
        other.status = "paused"
        other.ended_at = now

    sess.is_active = True
    sess.status = "active"
    sess.last_heartbeat_at = now
    sess.ended_at = None
    db.session.commit()
    return jsonify({"session": sess.to_dict()}), 200


@sessions_bp.post("/<int:session_id>/end")
@auth_required
def end_session(session_id):
    user = get_current_user()
    sess = LearningSession.query.filter_by(id=session_id, user_id=user.id).first()
    if not sess:
        return jsonify({"error": "Session not found."}), 404

    now = utcnow()
    sess.is_active = False
    if sess.status != "completed":
        sess.status = "paused"
    sess.ended_at = now
    sess.last_heartbeat_at = now
    total_task_seconds = _sync_progress_seconds(user.id, sess.task_id)
    db.session.commit()
    return (
        jsonify(
            {
                "session": sess.to_dict(),
                "total_task_seconds": total_task_seconds,
            }
        ),
        200,
    )


@sessions_bp.get("/history")
@auth_required
def session_history():
    user = get_current_user()
    sessions = (
        LearningSession.query.filter_by(user_id=user.id)
        .order_by(LearningSession.started_at.desc())
        .limit(100)
        .all()
    )
    return jsonify({"sessions": [s.to_dict() for s in sessions]}), 200
