import logging
import secrets
import time

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from flask_login import LoginManager, logout_user
from markupsafe import Markup
from sqlalchemy.exc import OperationalError

from .api_client import ApiError
from .config import Config
from .helpers import local_dt, money
from .models import User, db

log = logging.getLogger("nominaflex.webapp")
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "Inicie sesión para continuar."
login_manager.login_message_category = "warning"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def _init_db(app: Flask, retries: int = 20, delay: float = 2.0) -> None:
    """Crea la tabla si no existe (el script de despliegue ya crea el primer administrador)."""
    with app.app_context():
        for attempt in range(1, retries + 1):
            try:
                db.create_all()
                return
            except OperationalError:
                log.warning("webapp-db no responde (intento %s/%s)", attempt, retries)
                if attempt == retries:
                    raise
                time.sleep(delay)


def create_app(init_db: bool = True) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    login_manager.init_app(app)
    app.jinja_env.filters["money"] = money
    app.jinja_env.filters["local_dt"] = local_dt

    from .views import attendance, auth, employees, payroll, users, vacations

    for module in (auth, users, employees, attendance, vacations, payroll):
        app.register_blueprint(module.bp)

    # --- CSRF mínimo: token por sesión exigido en todo POST ---
    def csrf_token() -> str:
        if "csrf" not in session:
            session["csrf"] = secrets.token_hex(16)
        return session["csrf"]

    app.jinja_env.globals["csrf_token"] = csrf_token
    app.jinja_env.globals["csrf"] = lambda: Markup(
        f'<input type="hidden" name="csrf_token" value="{csrf_token()}">'
    )

    @app.before_request
    def check_csrf():
        if request.method == "POST":
            sent = request.form.get("csrf_token", "")
            if not sent or not secrets.compare_digest(sent, session.get("csrf", "")):
                abort(400, "Formulario inválido o vencido. Recargue la página.")

    # --- errores de la API ---
    @app.errorhandler(ApiError)
    def api_error(err: ApiError):
        if err.status == 401:  # token vencido o inválido
            logout_user()
            session.clear()
            flash("Su sesión venció. Inicie sesión de nuevo.", "warning")
            return redirect(url_for("auth.login"))
        if err.status == 403:
            flash("No tiene el nivel de acceso necesario para esa operación.", "danger")
            return redirect(url_for("auth.dashboard"))
        if err.status == 503:
            return render_template("error.html", code=503, message=err.detail), 503
        flash(err.detail, "danger")
        return redirect(request.referrer or url_for("auth.dashboard"))

    @app.errorhandler(403)
    def forbidden(_):
        return render_template("error.html", code=403, message="No tiene permiso para ver esta página."), 403

    @app.errorhandler(404)
    def not_found(_):
        return render_template("error.html", code=404, message="Página no encontrada."), 404

    @app.errorhandler(400)
    def bad_request(err):
        return render_template("error.html", code=400, message=getattr(err, "description", "Solicitud inválida.")), 400

    @app.get("/health")
    def health():
        return {"status": "ok"}

    if init_db:
        _init_db(app)
    return app