from flask import Blueprint, request, jsonify
from app.extensions import db
from app.utils.auth import auth_required, get_current_user
from app.utils.validators import validate_password, require_fields, VALID_EXPERIENCE

users_bp = Blueprint("users", __name__, url_prefix="/api/users")


@users_bp.get("/profile")
@auth_required
def get_profile():
    user = get_current_user()
    return jsonify({"user": user.to_dict(include_stats=True)}), 200


@users_bp.put("/profile")
@users_bp.patch("/profile")
@auth_required
def update_profile():
    user = get_current_user()
    data = request.get_json(silent=True) or {}

    if "full_name" in data:
        full_name = (data.get("full_name") or "").strip()
        if len(full_name) < 2 or len(full_name) > 120:
            return (
                jsonify({"error": "Full name must be between 2 and 120 characters."}),
                400,
            )
        user.full_name = full_name

    if "institution" in data:
        institution = (data.get("institution") or "").strip()
        if len(institution) > 150:
            return (
                jsonify({"error": "Institution must be 150 characters or fewer."}),
                400,
            )
        user.institution = institution or None

    if "experience_level" in data:
        exp = (data.get("experience_level") or "").strip()
        if exp not in VALID_EXPERIENCE:
            return jsonify({"error": "Invalid experience level selected."}), 400
        user.experience_level = exp

    if "bio" in data:
        bio = (data.get("bio") or "").strip()
        if len(bio) > 500:
            return jsonify({"error": "Bio must be 500 characters or fewer."}), 400
        user.bio = bio or None

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to update profile."}), 500

    return (
        jsonify(
            {
                "message": "Profile updated successfully.",
                "user": user.to_dict(include_stats=True),
            }
        ),
        200,
    )


@users_bp.put("/change-password")
@auth_required
def change_password():
    user = get_current_user()
    data = request.get_json(silent=True) or {}
    err = require_fields(data, ["current_password", "new_password"])
    if err:
        return jsonify({"error": err}), 400

    if not user.check_password(data["current_password"]):
        return jsonify({"error": "Current password is incorrect."}), 400

    pw_err = validate_password(data["new_password"])
    if pw_err:
        return jsonify({"error": pw_err}), 400

    if data["current_password"] == data["new_password"]:
        return (
            jsonify({"error": "New password must differ from current password."}),
            400,
        )

    user.set_password(data["new_password"])
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to change password."}), 500

    return jsonify({"message": "Password changed successfully."}), 200
