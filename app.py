from pathlib import Path

from flask import Flask, flash, redirect, request, url_for

from config import Config
from extensions import csrf, db, login_manager, migrate
from models.user import User


def create_app(config_class: type[Config] = Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)

    register_extensions(app)
    register_blueprints(app)
    configure_login()
    register_context_processors(app)
    register_error_handlers(app)

    return app


def register_extensions(app: Flask) -> None:
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)


def register_blueprints(app: Flask) -> None:
    from blueprints.auth import auth_bp
    from blueprints.dashboard import dashboard_bp
    from blueprints.cards import cards_bp
    from blueprints.documents import documents_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(cards_bp)
    app.register_blueprint(documents_bp)


def configure_login() -> None:
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "info"

    @login_manager.user_loader
    def load_user(user_id: str) -> User | None:
        return User.query.get(int(user_id))


def register_context_processors(app: Flask) -> None:
    @app.context_processor
    def inject_globals():
        from datetime import datetime

        return {"current_year": datetime.utcnow().year}


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(413)
    def entity_too_large(_):
        flash("Ukuran file melebihi batas 15MB.", "danger")
        return redirect(request.referrer or url_for("documents.list_documents"))


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
