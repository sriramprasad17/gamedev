import re
from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import (
    User,
    Framework,
    LearningModule,
    LearningTask,
    UserProgress,
    AssessmentQuestion,
    AssessmentAttempt,
    Feedback,
)
from app.services.analytics_service import build_framework_comparison
from app.utils.auth import admin_required
from app.utils.validators import (
    require_fields,
    VALID_OPTIONS,
    VALID_ASSESSMENT_TYPES,
    VALID_DIFFICULTY,
    VALID_Q_DIFFICULTY,
)

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


def _slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")


@admin_bp.get("/overview")
@admin_required
def overview():
    total_users = User.query.count()
    real_students = User.query.filter_by(role="student", is_demo=False).count()
    demo_students = User.query.filter_by(role="student", is_demo=True).count()
    total_admins = User.query.filter_by(role="admin").count()
    frameworks_count = Framework.query.count()
    modules_count = LearningModule.query.count()
    tasks_count = LearningTask.query.count()
    questions_count = AssessmentQuestion.query.count()
    attempts_count = AssessmentAttempt.query.count()
    feedback_count = Feedback.query.count()
    completed_progress = UserProgress.query.filter_by(status="completed").count()

    comparison = build_framework_comparison(
        data_scope=request.args.get("data_scope", "all")
    )
    return (
        jsonify(
            {
                "stats": {
                    "total_users": total_users,
                    "real_students": real_students,
                    "demo_students": demo_students,
                    "total_admins": total_admins,
                    "total_frameworks": frameworks_count,
                    "total_modules": modules_count,
                    "total_tasks": tasks_count,
                    "total_questions": questions_count,
                    "total_attempts": attempts_count,
                    "total_feedback": feedback_count,
                    "total_completed_tasks": completed_progress,
                },
                "comparison": comparison,
            }
        ),
        200,
    )


@admin_bp.get("/users")
@admin_required
def list_users():
    scope = (request.args.get("data_scope") or "all").lower()
    role = (request.args.get("role") or "").lower()
    query = User.query
    if scope == "real":
        query = query.filter_by(is_demo=False)
    elif scope == "demo":
        query = query.filter_by(is_demo=True)
    if role in ("student", "admin"):
        query = query.filter_by(role=role)

    users = query.order_by(User.created_at.desc()).all()
    return jsonify({"users": [u.to_dict(include_stats=True) for u in users]}), 200


@admin_bp.patch("/users/<int:user_id>/status")
@admin_required
def toggle_user_status(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found."}), 404
    data = request.get_json(silent=True) or {}
    if "is_active" in data:
        user.is_active = bool(data["is_active"])
    else:
        user.is_active = not user.is_active
    db.session.commit()
    return jsonify({"message": "User status updated.", "user": user.to_dict()}), 200


@admin_bp.get("/progress")
@admin_required
def all_student_progress():
    scope = (request.args.get("data_scope") or "all").lower()
    query = UserProgress.query
    if scope == "real":
        query = query.filter_by(is_demo=False)
    elif scope == "demo":
        query = query.filter_by(is_demo=True)
    rows = query.order_by(UserProgress.updated_at.desc()).limit(200).all()
    output = []
    for r in rows:
        item = r.to_dict()
        if r.user:
            item["student_name"] = r.user.full_name
            item["student_email"] = r.user.email
        output.append(item)
    return jsonify({"progress": output}), 200


# ---------------- Framework Management ----------------
@admin_bp.get("/frameworks")
@admin_required
def admin_list_frameworks():
    frameworks = Framework.query.order_by(
        Framework.display_order, Framework.id
    ).all()
    return (
        jsonify({"frameworks": [f.to_dict(include_counts=True) for f in frameworks]}),
        200,
    )


@admin_bp.post("/frameworks")
@admin_required
def create_framework():
    data = request.get_json(silent=True) or {}
    err = require_fields(
        data, ["name", "tagline", "description", "primary_language", "paradigm", "best_for"]
    )
    if err:
        return jsonify({"error": err}), 400
    slug = (data.get("slug") or _slugify(data["name"])).strip().lower()
    if Framework.query.filter(
        (Framework.name == data["name"].strip()) | (Framework.slug == slug)
    ).first():
        return jsonify({"error": "Framework with this name or slug already exists."}), 409

    fw = Framework(
        name=data["name"].strip(),
        slug=slug,
        tagline=data["tagline"].strip(),
        description=data["description"].strip(),
        primary_language=data["primary_language"].strip(),
        difficulty_label=(data.get("difficulty_label") or "Beginner Friendly").strip(),
        paradigm=data["paradigm"].strip(),
        best_for=data["best_for"].strip(),
        learning_curve_note=(
            data.get("learning_curve_note") or "Suitable for beginner exploration."
        ).strip(),
        official_url=(data.get("official_url") or "").strip() or None,
        accent_color=(data.get("accent_color") or "#38bdf8").strip(),
        icon_key=(data.get("icon_key") or "gamepad").strip(),
        estimated_total_hours=float(data.get("estimated_total_hours") or 5.0),
        display_order=int(data.get("display_order") or 10),
        is_active=bool(data.get("is_active", True)),
    )
    db.session.add(fw)
    db.session.commit()
    return jsonify({"message": "Framework created.", "framework": fw.to_dict()}), 201


@admin_bp.put("/frameworks/<int:fw_id>")
@admin_required
def update_framework(fw_id):
    fw = Framework.query.get(fw_id)
    if not fw:
        return jsonify({"error": "Framework not found."}), 404
    data = request.get_json(silent=True) or {}
    for field in [
        "name",
        "tagline",
        "description",
        "primary_language",
        "difficulty_label",
        "paradigm",
        "best_for",
        "learning_curve_note",
        "official_url",
        "accent_color",
        "icon_key",
    ]:
        if field in data and data[field] is not None:
            setattr(fw, field, str(data[field]).strip())
    if "estimated_total_hours" in data:
        fw.estimated_total_hours = float(data["estimated_total_hours"])
    if "display_order" in data:
        fw.display_order = int(data["display_order"])
    if "is_active" in data:
        fw.is_active = bool(data["is_active"])
    db.session.commit()
    return jsonify({"message": "Framework updated.", "framework": fw.to_dict()}), 200


@admin_bp.delete("/frameworks/<int:fw_id>")
@admin_required
def delete_framework(fw_id):
    fw = Framework.query.get(fw_id)
    if not fw:
        return jsonify({"error": "Framework not found."}), 404
    db.session.delete(fw)
    db.session.commit()
    return jsonify({"message": "Framework deleted."}), 200


# ---------------- Module Management ----------------
@admin_bp.get("/modules")
@admin_required
def admin_list_modules():
    fw_id = request.args.get("framework_id", type=int)
    query = LearningModule.query
    if fw_id:
        query = query.filter_by(framework_id=fw_id)
    modules = query.order_by(
        LearningModule.framework_id, LearningModule.module_number
    ).all()
    return jsonify({"modules": [m.to_dict(include_tasks=True) for m in modules]}), 200


@admin_bp.post("/modules")
@admin_required
def create_module():
    data = request.get_json(silent=True) or {}
    err = require_fields(
        data, ["framework_id", "module_number", "title", "description", "expected_outcome"]
    )
    if err:
        return jsonify({"error": err}), 400
    fw = Framework.query.get(data["framework_id"])
    if not fw:
        return jsonify({"error": "Framework not found."}), 404

    diff = (data.get("difficulty_level") or "beginner").lower()
    if diff not in VALID_DIFFICULTY:
        diff = "beginner"

    if LearningModule.query.filter_by(
        framework_id=fw.id, module_number=int(data["module_number"])
    ).first():
        return (
            jsonify(
                {"error": "A module with this module_number already exists for this framework."}
            ),
            409,
        )

    objectives = data.get("objectives") or []
    if isinstance(objectives, str):
        objectives = [line.strip() for line in objectives.splitlines() if line.strip()]

    mod = LearningModule(
        framework_id=fw.id,
        module_number=int(data["module_number"]),
        title=data["title"].strip(),
        description=data["description"].strip(),
        objectives=objectives,
        learning_materials=data.get("learning_materials") or [],
        expected_outcome=data["expected_outcome"].strip(),
        estimated_minutes=int(data.get("estimated_minutes") or 45),
        difficulty_level=diff,
        is_published=bool(data.get("is_published", True)),
    )
    db.session.add(mod)
    db.session.commit()
    return jsonify({"message": "Module created.", "module": mod.to_dict()}), 201


@admin_bp.put("/modules/<int:module_id>")
@admin_required
def update_module(module_id):
    mod = LearningModule.query.get(module_id)
    if not mod:
        return jsonify({"error": "Module not found."}), 404
    data = request.get_json(silent=True) or {}
    for field in ["title", "description", "expected_outcome"]:
        if field in data and data[field] is not None:
            setattr(mod, field, str(data[field]).strip())
    if "objectives" in data:
        obj = data["objectives"]
        if isinstance(obj, str):
            obj = [line.strip() for line in obj.splitlines() if line.strip()]
        mod.objectives = obj
    if "learning_materials" in data and isinstance(data["learning_materials"], list):
        mod.learning_materials = data["learning_materials"]
    if "estimated_minutes" in data:
        mod.estimated_minutes = int(data["estimated_minutes"])
    if "difficulty_level" in data and data["difficulty_level"] in VALID_DIFFICULTY:
        mod.difficulty_level = data["difficulty_level"]
    if "is_published" in data:
        mod.is_published = bool(data["is_published"])
    db.session.commit()
    return jsonify({"message": "Module updated.", "module": mod.to_dict()}), 200


@admin_bp.delete("/modules/<int:module_id>")
@admin_required
def delete_module(module_id):
    mod = LearningModule.query.get(module_id)
    if not mod:
        return jsonify({"error": "Module not found."}), 404
    db.session.delete(mod)
    db.session.commit()
    return jsonify({"message": "Module deleted."}), 200


# ---------------- Task Management ----------------
@admin_bp.get("/tasks")
@admin_required
def admin_list_tasks():
    fw_id = request.args.get("framework_id", type=int)
    query = LearningTask.query
    if fw_id:
        query = query.filter_by(framework_id=fw_id)
    tasks = query.order_by(LearningTask.framework_id, LearningTask.task_number).all()
    return jsonify({"tasks": [t.to_dict() for t in tasks]}), 200


@admin_bp.post("/tasks")
@admin_required
def create_task():
    data = request.get_json(silent=True) or {}
    err = require_fields(
        data, ["module_id", "framework_id", "task_number", "title", "instructions", "expected_outcome"]
    )
    if err:
        return jsonify({"error": err}), 400
    steps = data.get("steps") or []
    if isinstance(steps, str):
        steps = [line.strip() for line in steps.splitlines() if line.strip()]

    if LearningTask.query.filter_by(
        framework_id=int(data["framework_id"]), task_number=int(data["task_number"])
    ).first():
        return jsonify({"error": "Task number already exists for this framework."}), 409

    task = LearningTask(
        module_id=int(data["module_id"]),
        framework_id=int(data["framework_id"]),
        task_number=int(data["task_number"]),
        title=data["title"].strip(),
        instructions=data["instructions"].strip(),
        steps=steps,
        expected_outcome=data["expected_outcome"].strip(),
        estimated_minutes=int(data.get("estimated_minutes") or 30),
        submission_prompt=(data.get("submission_prompt") or "").strip() or None,
    )
    db.session.add(task)
    db.session.commit()
    return jsonify({"message": "Task created.", "task": task.to_dict()}), 201


@admin_bp.put("/tasks/<int:task_id>")
@admin_required
def update_task(task_id):
    task = LearningTask.query.get(task_id)
    if not task:
        return jsonify({"error": "Task not found."}), 404
    data = request.get_json(silent=True) or {}
    for field in ["title", "instructions", "expected_outcome", "submission_prompt"]:
        if field in data and data[field] is not None:
            setattr(task, field, str(data[field]).strip())
    if "steps" in data:
        steps = data["steps"]
        if isinstance(steps, str):
            steps = [line.strip() for line in steps.splitlines() if line.strip()]
        task.steps = steps
    if "estimated_minutes" in data:
        task.estimated_minutes = int(data["estimated_minutes"])
    db.session.commit()
    return jsonify({"message": "Task updated.", "task": task.to_dict()}), 200


@admin_bp.delete("/tasks/<int:task_id>")
@admin_required
def delete_task(task_id):
    task = LearningTask.query.get(task_id)
    if not task:
        return jsonify({"error": "Task not found."}), 404
    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "Task deleted."}), 200


# ---------------- Question Management ----------------
@admin_bp.get("/questions")
@admin_required
def admin_list_questions():
    fw_id = request.args.get("framework_id", type=int)
    a_type = (request.args.get("assessment_type") or "").lower()
    query = AssessmentQuestion.query
    if fw_id:
        query = query.filter_by(framework_id=fw_id)
    if a_type in VALID_ASSESSMENT_TYPES:
        query = query.filter_by(assessment_type=a_type)
    questions = query.order_by(
        AssessmentQuestion.framework_id,
        AssessmentQuestion.assessment_type,
        AssessmentQuestion.question_order,
    ).all()
    return (
        jsonify({"questions": [q.to_dict(include_answer=True) for q in questions]}),
        200,
    )


@admin_bp.post("/questions")
@admin_required
def create_question():
    data = request.get_json(silent=True) or {}
    err = require_fields(
        data,
        [
            "framework_id",
            "assessment_type",
            "question_text",
            "option_a",
            "option_b",
            "option_c",
            "option_d",
            "correct_option",
        ],
    )
    if err:
        return jsonify({"error": err}), 400
    a_type = data["assessment_type"].strip().lower()
    if a_type not in VALID_ASSESSMENT_TYPES:
        return jsonify({"error": "assessment_type must be 'pre' or 'post'."}), 400
    correct = data["correct_option"].strip().upper()
    if correct not in VALID_OPTIONS:
        return jsonify({"error": "correct_option must be A, B, C, or D."}), 400
    diff = (data.get("difficulty") or "easy").lower()
    if diff not in VALID_Q_DIFFICULTY:
        diff = "easy"

    q = AssessmentQuestion(
        framework_id=int(data["framework_id"]),
        assessment_type=a_type,
        question_text=data["question_text"].strip(),
        option_a=data["option_a"].strip(),
        option_b=data["option_b"].strip(),
        option_c=data["option_c"].strip(),
        option_d=data["option_d"].strip(),
        correct_option=correct,
        explanation=(data.get("explanation") or "").strip() or None,
        topic_tag=(data.get("topic_tag") or "fundamentals").strip(),
        difficulty=diff,
        question_order=int(data.get("question_order") or 1),
        is_active=bool(data.get("is_active", True)),
    )
    db.session.add(q)
    db.session.commit()
    return (
        jsonify(
            {"message": "Question created.", "question": q.to_dict(include_answer=True)}
        ),
        201,
    )


@admin_bp.put("/questions/<int:question_id>")
@admin_required
def update_question(question_id):
    q = AssessmentQuestion.query.get(question_id)
    if not q:
        return jsonify({"error": "Question not found."}), 404
    data = request.get_json(silent=True) or {}
    for field in [
        "question_text",
        "option_a",
        "option_b",
        "option_c",
        "option_d",
        "explanation",
        "topic_tag",
    ]:
        if field in data and data[field] is not None:
            setattr(q, field, str(data[field]).strip())
    if "correct_option" in data:
        correct = str(data["correct_option"]).strip().upper()
        if correct not in VALID_OPTIONS:
            return jsonify({"error": "correct_option must be A, B, C, or D."}), 400
        q.correct_option = correct
    if "assessment_type" in data and data["assessment_type"] in VALID_ASSESSMENT_TYPES:
        q.assessment_type = data["assessment_type"]
    if "difficulty" in data and data["difficulty"] in VALID_Q_DIFFICULTY:
        q.difficulty = data["difficulty"]
    if "question_order" in data:
        q.question_order = int(data["question_order"])
    if "is_active" in data:
        q.is_active = bool(data["is_active"])
    db.session.commit()
    return (
        jsonify(
            {"message": "Question updated.", "question": q.to_dict(include_answer=True)}
        ),
        200,
    )


@admin_bp.delete("/questions/<int:question_id>")
@admin_required
def delete_question(question_id):
    q = AssessmentQuestion.query.get(question_id)
    if not q:
        return jsonify({"error": "Question not found."}), 404
    db.session.delete(q)
    db.session.commit()
    return jsonify({"message": "Question deleted."}), 200


# ---------------- Feedback Management ----------------
@admin_bp.get("/feedback")
@admin_required
def admin_list_feedback():
    scope = (request.args.get("data_scope") or "all").lower()
    query = Feedback.query
    if scope == "real":
        query = query.filter_by(is_demo=False)
    elif scope == "demo":
        query = query.filter_by(is_demo=True)
    rows = query.order_by(Feedback.created_at.desc()).all()
    return jsonify({"feedback": [r.to_dict(include_user=True) for r in rows]}), 200
