from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token,
    get_jwt,
    jwt_required,
)
from app.extensions import db, revoked_tokens
from app.models import User
from app.utils.auth import auth_required, get_current_user
from app.utils.validators import (
    is_valid_email,
    validate_password,
    require_fields,
    VALID_EXPERIENCE,
)

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    err = require_fields(data, ["full_name", "email", "password"])
    if err:
        return jsonify({"error": err}), 400

    full_name = data["full_name"].strip()
    email = data["email"].strip().lower()
    password = data["password"]
    institution = (data.get("institution") or "").strip() or None
    experience_level = (data.get("experience_level") or "complete_beginner").strip()

    if len(full_name) < 2 or len(full_name) > 120:
        return jsonify({"error": "Full name must be between 2 and 120 characters."}), 400
    if not is_valid_email(email):
        return jsonify({"error": "Please provide a valid email address."}), 400
    pw_err = validate_password(password)
    if pw_err:
        return jsonify({"error": pw_err}), 400
    if experience_level not in VALID_EXPERIENCE:
        experience_level = "complete_beginner"

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "An account with this email already exists."}), 409

    user = User(
        full_name=full_name,
        email=email,
        role="student",  # Always assign student role on public registration
        institution=institution,
        experience_level=experience_level,
        is_demo=False,
        is_active=True,
    )
    user.set_password(password)

    try:
        db.session.add(user)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to register account. Please try again."}), 500

    token = create_access_token(
        identity=str(user.id), additional_claims={"role": user.role}
    )
    return (
        jsonify(
            {
                "message": "Registration successful.",
                "access_token": token,
                "user": user.to_dict(),
            }
        ),
        201,
    )


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    err = require_fields(data, ["email", "password"])
    if err:
        return jsonify({"error": err}), 400

    email = data["email"].strip().lower()
    password = data["password"]

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password."}), 401
    if not user.is_active:
        return jsonify({"error": "This account has been deactivated."}), 403

    token = create_access_token(
        identity=str(user.id), additional_claims={"role": user.role}
    )
    return jsonify(
        {
            "message": "Login successful.",
            "access_token": token,
            "user": user.to_dict(),
        }
    )


@auth_bp.post("/logout")
@jwt_required()
def logout():
    jti = get_jwt().get("jti")
    if jti:
        revoked_tokens.add(jti)
    return jsonify({"message": "Logged out successfully."}), 200


@auth_bp.get("/me")
@auth_required
def me():
    user = get_current_user()
    return jsonify({"user": user.to_dict(include_stats=True)}), 200
