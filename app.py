from flask import Flask, jsonify, render_template
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect

from config import Config
from models import User, db
from routes import bp

login_manager = LoginManager()
csrf = CSRFProtect()


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config.update(overrides or {})
    if not app.config["SECRET_KEY"]:
        raise RuntimeError("SECRET_KEY is missing. Copy .env.example to .env and set it.")

    db.init_app(app)
    login_manager.login_view = "main.login"
    login_manager.init_app(app)
    csrf.init_app(app)

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    app.register_blueprint(bp)
    app.register_error_handler(404, lambda e: (render_template("error.html", message="Page not found."), 404))

    with app.app_context():
        db.create_all()  # creates missing tables; does not alter existing ones
    return app


if __name__ == "__main__":
    create_app().run(debug=True)
