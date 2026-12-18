import click
from flask import Flask, jsonify
from config import Config
from app.extensions import db, login_manager, csrf


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    @login_manager.unauthorized_handler
    def unauthorized():
        return jsonify(error="Login required"), 401

    from app.auth.routes import auth_bp
    app.register_blueprint(auth_bp, url_prefix="/auth")

    @app.get("/")
    def health():
        return jsonify(app="SmartServe", status="running")

    # ---- CLI commands ----
    @app.cli.command("init-db")
    def init_db():
        """Create all tables."""
        db.create_all()
        click.echo("Tables created.")

    @app.cli.command("create-admin")
    @click.option("--name", prompt=True)
    @click.option("--email", prompt=True)
    @click.option("--mobile", prompt=True)
    @click.password_option()
    def create_admin(name, email, mobile, password):
        """Admins are created only from the command line."""
        admin = User(name=name, email=email.lower(), mobile=mobile,
                     role="admin", city="HQ", status="active")
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()
        click.echo("Admin created.")

    return app