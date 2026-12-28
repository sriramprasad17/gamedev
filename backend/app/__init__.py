from flask import Flask, jsonify
from config import config_by_name
from app.extensions import db, migrate, jwt, bcrypt, cors


def create_app(config_name: str = "development") -> Flask:
    app = Flask(__name__)
    cfg = config_by_name.get(config_name, config_by_name["development"])
    app.config.from_object(cfg)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    bcrypt.init_app(app)
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
        supports_credentials=True,
    )

    # Import models so Flask-Migrate detects every table
    from app import models  # noqa: F401

    # Register API blueprints
    from app.routes.auth import auth_bp
    from app.routes.users import users_bp
    from app.routes.frameworks import frameworks_bp
    from app.routes.modules import modules_bp
    from app.routes.tasks import tasks_bp
    from app.routes.progress import progress_bp
    from app.routes.sessions import sessions_bp
    from app.routes.assessments import assessments_bp
    from app.routes.analytics import analytics_bp
    from app.routes.feedback import feedback_bp
    from app.routes.admin import admin_bp

    for bp in (
        auth_bp,
        users_bp,
        frameworks_bp,
        modules_bp,
        tasks_bp,
        progress_bp,
        sessions_bp,
        assessments_bp,
        analytics_bp,
        feedback_bp,
        admin_bp,
    ):
        app.register_blueprint(bp)

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "game-learning-analysis-api"}), 200

    # JWT Error Handlers
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({"error": "Authorization token is missing."}), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({"error": "Invalid authorization token."}), 401

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({"error": "Your session has expired. Please log in again."}), 401

    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return jsonify({"error": "Token has been revoked. Please log in again."}), 401

    # Global HTTP Error Handlers
    @app.errorhandler(404)
    def not_found(err):
        return jsonify({"error": "Requested resource was not found."}), 404

    @app.errorhandler(405)
    def method_not_allowed(err):
        return jsonify({"error": "HTTP method not allowed on this endpoint."}), 405

    @app.errorhandler(500)
    def internal_error(err):
        db.session.rollback()
        return jsonify({"error": "An unexpected server error occurred."}), 500

    return app
