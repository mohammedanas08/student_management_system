"""
app/__init__.py

Application factory.

Usage:
    from app import create_app
    app = create_app(config)

Keeps circular-import risk zero — extensions are initialised here,
not at module level.
"""

from flask import Flask, jsonify
from flask_cors import CORS
from flasgger import Swagger

from app.database.connection import init_pool
from app.routes.student_routes import students_bp
from app.routes.health_routes import health_bp
from app.utils.logger import get_logger

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Swagger / Flasgger template
# ---------------------------------------------------------------------------

_SWAGGER_TEMPLATE = {
    "swagger": "2.0",
    "info": {
        "title": "Student Record Management API",
        "description": (
            "A production-style REST API for managing student records. "
            "Built with Python, Flask, and MySQL (raw SQL)."
        ),
        "version": "1.0.0",
        "contact": {"email": "admin@studentapi.local"},
    },
    "basePath": "/",
    "schemes": ["http", "https"],
    "consumes": ["application/json"],
    "produces": ["application/json"],
}

_SWAGGER_CONFIG = {
    "headers": [],
    "specs": [
        {
            "endpoint": "apispec",
            "route": "/apispec.json",
            "rule_filter": lambda rule: True,
            "model_filter": lambda tag: True,
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/apidocs",
}


# ---------------------------------------------------------------------------
# Factory
# ---------------------------------------------------------------------------

def create_app(config) -> Flask:
    """
    Create and configure the Flask application.

    Args:
        config: A config class from app.config.settings.

    Returns:
        Configured Flask application instance.
    """
    app = Flask(__name__)
    app.config.from_object(config)

    # CORS — allow all origins in dev (tighten in production)
    CORS(app, resources={r"/*": {"origins": "*"}})

    # Swagger UI at /apidocs
    Swagger(app, template=_SWAGGER_TEMPLATE, config=_SWAGGER_CONFIG)

    # Initialise MySQL connection pool
    init_pool(config)

    # Register blueprints
    app.register_blueprint(health_bp)
    app.register_blueprint(students_bp)

    @app.route("/")
    def index():
        return jsonify({
            "success": True,
            "message": "Welcome to the Student Record Management API. Visit /apidocs for documentation."
        }), 200

    # ---------------------------------------------------------------------------
    # Centralised error handlers
    # ---------------------------------------------------------------------------

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"success": False, "message": "Endpoint not found."}), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({"success": False, "message": "Method not allowed."}), 405

    @app.errorhandler(500)
    def internal_error(error):
        logger.error("Unhandled server error: %s", error)
        return jsonify({"success": False, "message": "An internal server error occurred."}), 500

    logger.info(
        "Flask app created — ENV=%s DEBUG=%s DB=%s",
        app.config.get("FLASK_ENV", "development"),
        app.config.get("DEBUG"),
        config.MYSQL_DATABASE,
    )

    return app
