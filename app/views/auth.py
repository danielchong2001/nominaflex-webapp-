import re

import bcrypt
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, login_user, logout_user

from ..api_client import ApiError
from ..helpers import api
from ..models import User, db

bp = Blueprint("auth", __name__)

BCRYPT_ROUNDS = 12
# Hash de relleno para que el tiempo de respuesta no delate si el usuario existe
_DUMMY_HASH = bcrypt.hashpw(b"relleno", bcrypt.gensalt(rounds=BCRYPT_ROUNDS))


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=BCRYPT_ROUNDS)).decode()


@bp.get("/")
@login_required
def dashboard():
    return render_template("dashboard.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    """CU-01. La WebApp valida la contraseña y pide el token a la API."""
    if current_user.is_authenticated:
        return redirect(url_for("auth.dashboard"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()
        stored = user.password_hash.encode() if user else _DUMMY_HASH
        valid = bcrypt.checkpw(password.encode(), stored) and user is not None
        if not valid:
            flash("Usuario o contraseña incorrectos.", "danger")
        elif not user.is_active:
            flash("Su cuenta está pendiente de activación por un administrador.", "warning")
        else:
            try:
                session["api_token"] = api().get_token(user.id, user.username, user.level)
            except ApiError as err:
                flash(err.detail, "danger")
                return render_template("login.html"), 503
            login_user(user)
            session.permanent = True
            return redirect(url_for("auth.dashboard"))
    return render_template("login.html")


@bp.post("/logout")
@login_required
def logout():
    """CU-02."""
    logout_user()
    session.clear()
    flash("Sesión cerrada.", "info")
    return redirect(url_for("auth.login"))


@bp.route("/register", methods=["GET", "POST"])
def register():
    """CU-03 (registro). La cuenta nace con nivel Operador y desactivada hasta que un administrador la active."""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        full_name = request.form.get("full_name", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")
        error = None
        if not re.fullmatch(r"[A-Za-z0-9_.]{3,30}", username):
            error = "El usuario debe tener de 3 a 30 caracteres (letras, números, punto o guion bajo)."
        elif not full_name or len(full_name) > 100:
            error = "Indique su nombre completo."
        elif len(password) < 8:
            error = "La contraseña debe tener al menos 8 caracteres."
        elif len(password.encode()) > 72:
            error = "La contraseña no puede superar los 72 bytes."
        elif password != confirm:
            error = "Las contraseñas no coinciden."
        elif User.query.filter_by(username=username).first():
            error = "Ese nombre de usuario ya está en uso."
        if error:
            flash(error, "danger")
            return render_template("register.html", form=request.form), 422
        db.session.add(
            User(
                username=username,
                full_name=full_name,
                password_hash=hash_password(password),
                level="operador",
                is_active_account=False,
            )
        )
        db.session.commit()
        flash("Cuenta creada. Un administrador debe activarla antes de que pueda iniciar sesión.", "success")
        return redirect(url_for("auth.login"))
    return render_template("register.html", form={})