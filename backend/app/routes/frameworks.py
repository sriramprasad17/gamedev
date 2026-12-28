from flask import Blueprint, jsonify
from flask_jwt_extended import verify_jwt_in_request
from app.models import Framework, UserProgress, AssessmentAttempt
from app.utils.auth import get_current_user
from app.utils.helpers import resolve_framework

frameworks_bp = Blueprint("frameworks", __name__, url_prefix="/api/frameworks")


def _try_get_optional_user():
    try:
        verify_jwt_in_request(optional=True)
        return get_current_user()
    except Exception:
        return None


@frameworks_bp.get("/")
@frameworks_bp.get("")
def list_frameworks():
    frameworks = (
        Framework.query.filter_by(is_active=True)
        .order_by(Framework.display_order, Framework.id)
        .all()
    )
    user = _try_get_optional_user()
    progress_by_fw = {}
    if user:
        prog_rows = UserProgress.query.filter_by(user_id=user.id).all()
        attempts = AssessmentAttempt.query.filter_by(user_id=user.id).all()
        for fw in frameworks:
            fw_total = len(fw.tasks)
            fw_rows = [p for p in prog_rows if p.framework_id == fw.id]
            completed = sum(1 for p in fw_rows if p.status == "completed")
            in_prog = sum(1 for p in fw_rows if p.status == "in_progress")
            seconds = sum((p.time_spent_seconds or 0) for p in fw_rows)
            fw_att = [a for a in attempts if a.framework_id == fw.id]
            pre_done = any(a.assessment_type == "pre" for a in fw_att)
            post_done = any(a.assessment_type == "post" for a in fw_att)
            progress_by_fw[fw.id] = {
                "completed_tasks": completed,
                "in_progress_tasks": in_prog,
                "total_tasks": fw_total,
                "progress_percentage": (
                    round((completed / fw_total) * 100.0, 1) if fw_total > 0 else 0.0
                ),
                "learning_hours": round(seconds / 3600.0, 2),
                "pre_test_completed": pre_done,
                "post_test_completed": post_done,
            }

    result = []
    for fw in frameworks:
        data = fw.to_dict(include_counts=True)
        if fw.id in progress_by_fw:
            data["user_progress"] = progress_by_fw[fw.id]
        result.append(data)

    return jsonify({"frameworks": result}), 200


@frameworks_bp.get("/<identifier>")
def get_framework(identifier):
    fw = resolve_framework(identifier)
    if not fw or not fw.is_active:
        return jsonify({"error": "Framework not found."}), 404

    data = fw.to_dict(include_counts=True)
    user = _try_get_optional_user()
    progress_map = {}
    if user:
        prog_rows = UserProgress.query.filter_by(
            user_id=user.id, framework_id=fw.id
        ).all()
        progress_map = {p.task_id: p.to_dict() for p in prog_rows}
        attempts = (
            AssessmentAttempt.query.filter_by(user_id=user.id, framework_id=fw.id)
            .order_by(AssessmentAttempt.submitted_at.desc())
            .all()
        )
        data["assessment_summary"] = {
            "pre_attempts": [
                a.to_dict() for a in attempts if a.assessment_type == "pre"
            ],
            "post_attempts": [
                a.to_dict() for a in attempts if a.assessment_type == "post"
            ],
        }

    modules_out = []
    completed_count = 0
    total_tasks = 0
    for mod in sorted(fw.modules, key=lambda m: m.module_number):
        if not mod.is_published:
            continue
        mod_dict = mod.to_dict()
        tasks_out = []
        for task in sorted(mod.tasks, key=lambda t: t.task_number):
            total_tasks += 1
            t_dict = task.to_dict()
            prog = progress_map.get(task.id)
            t_dict["progress"] = prog or {
                "status": "not_started",
                "time_spent_seconds": 0,
                "time_spent_minutes": 0.0,
                "difficulty_rating": None,
                "submission_notes": "",
            }
            if prog and prog["status"] == "completed":
                completed_count += 1
            tasks_out.append(t_dict)
        mod_dict["tasks"] = tasks_out
        mod_dict["completed"] = bool(
            tasks_out and all(t["progress"]["status"] == "completed" for t in tasks_out)
        )
        modules_out.append(mod_dict)

    data["modules"] = modules_out
    data["overall_progress_percentage"] = (
        round((completed_count / total_tasks) * 100.0, 1) if total_tasks > 0 else 0.0
    )
    data["completed_tasks"] = completed_count
    data["total_tasks"] = total_tasks
    return jsonify({"framework": data}), 200
