import os
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv

from .extensions import db
from .routes.auth import auth_bp
from .routes.profile import profile_bp

load_dotenv()


def create_app(test_config: dict | None = None) -> Flask:
    """Application factory so tests can spin up isolated app instances."""
    app = Flask(__name__)

    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///app.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JWT_SECRET"] = os.getenv("JWT_SECRET", "dev-secret-do-not-use-in-prod")
    app.config["JWT_EXP_MINUTES"] = int(os.getenv("JWT_EXP_MINUTES", "60"))

    if test_config:
        app.config.update(test_config)

    # Frontend is served separately (e.g. a static file server on a
    # different port), so allow cross-origin requests to the API.
    CORS(app)

    db.init_app(app)

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(profile_bp, url_prefix="/profile")

    with app.app_context():
        db.create_all()

    @app.get("/health")
    def health():
        return {"status": "ok"}, 200

    return app
