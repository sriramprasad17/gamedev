from flask import Blueprint, jsonify
from flask_jwt_extended import verify_jwt_in_request
from app.models import LearningModule, UserProgress
from app.utils.auth import get_current_user
from app.utils.helpers import resolve_framework

modules_bp = Blueprint("modules", __name__, url_prefix="/api/modules")


def _try_get_user():
    try:
        verify_jwt_in_request(optional=True)
        return get_current_user()
    except Exception:
        return None


@modules_bp.get("/")
@modules_bp.get("")
def list_modules():
    modules = (
        LearningModule.query.filter_by(is_published=True)
        .order_by(LearningModule.framework_id, LearningModule.module_number)
        .all()
    )
    return jsonify({"modules": [m.to_dict(include_tasks=True) for m in modules]}), 200


@modules_bp.get("/framework/<identifier>")
def list_modules_for_framework(identifier):
    fw = resolve_framework(identifier)
    if not fw:
        return jsonify({"error": "Framework not found."}), 404

    user = _try_get_user()
    prog_map = {}
    if user:
        rows = UserProgress.query.filter_by(
            user_id=user.id, framework_id=fw.id
        ).all()
        prog_map = {r.task_id: r.to_dict() for r in rows}

    modules = (
        LearningModule.query.filter_by(framework_id=fw.id, is_published=True)
        .order_by(LearningModule.module_number)
        .all()
    )
    output = []
    for mod in modules:
        item = mod.to_dict(include_tasks=True)
        for t in item["tasks"]:
            t["progress"] = prog_map.get(t["id"]) or {
                "status": "not_started",
                "time_spent_seconds": 0,
                "time_spent_minutes": 0.0,
                "difficulty_rating": None,
            }
        item["completed"] = bool(
            item["tasks"]
            and all(t["progress"]["status"] == "completed" for t in item["tasks"])
        )
        output.append(item)

    return jsonify({"framework": fw.to_dict(), "modules": output}), 200


@modules_bp.get("/<int:module_id>")
def get_module(module_id):
    mod = LearningModule.query.get(module_id)
    if not mod or not mod.is_published:
        return jsonify({"error": "Learning module not found."}), 404

    item = mod.to_dict(include_tasks=True)
    user = _try_get_user()
    if user:
        rows = UserProgress.query.filter_by(
            user_id=user.id, module_id=mod.id
        ).all()
        prog_map = {r.task_id: r.to_dict() for r in rows}
        for t in item["tasks"]:
            t["progress"] = prog_map.get(t["id"]) or {
                "status": "not_started",
                "time_spent_seconds": 0,
                "time_spent_minutes": 0.0,
                "difficulty_rating": None,
                "submission_notes": "",
            }
        item["completed"] = bool(
            item["tasks"]
            and all(t["progress"]["status"] == "completed" for t in item["tasks"])
        )
    return jsonify({"module": item}), 200
