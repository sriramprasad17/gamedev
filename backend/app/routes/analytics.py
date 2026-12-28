from flask import Blueprint, request, jsonify
from app.services.analytics_service import (
    build_student_dashboard,
    build_student_charts,
    build_framework_comparison,
)
from app.utils.auth import auth_required, get_current_user

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")


@analytics_bp.get("/dashboard")
@auth_required
def dashboard():
    user = get_current_user()
    data = build_student_dashboard(user.id)
    return jsonify(data), 200


@analytics_bp.get("/charts")
@auth_required
def charts():
    user = get_current_user()
    data = build_student_charts(user.id)
    return jsonify(data), 200


@analytics_bp.get("/comparison")
def comparison():
    """
    Publicly readable research comparison endpoint (respects data_scope='real'|'demo'|'all').
    Clearly labels actual vs demonstration datasets.
    """
    data_scope = request.args.get("data_scope", "real")
    frameworks_param = request.args.get("frameworks", "")
    framework_slugs = (
        [s for s in frameworks_param.split(",") if s.strip()]
        if frameworks_param
        else None
    )
    start_date = request.args.get("start_date") or None
    end_date = request.args.get("end_date") or None

    data = build_framework_comparison(
        data_scope=data_scope,
        framework_slugs=framework_slugs,
        start_date=start_date,
        end_date=end_date,
    )
    return jsonify(data), 200
