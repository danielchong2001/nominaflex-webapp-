from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user

from ..helpers import admin_required
from ..models import LEVELS, User, db

bp = Blueprint("users", __name__, url_prefix="/users")


@bp.get("")
@admin_required
def index():
    """CU-03 (activación de cuentas)."""
    users = User.query.order_by(User.is_active_account, User.username).all()
    return render_template("users.html", users=users, levels=LEVELS)


@bp.post("/<int:user_id>/update")
@admin_required
def update(user_id):
    user = db.get_or_404(User, user_id)
    action = request.form.get("action")
    if user.id == current_user.id:
        flash("No puede cambiar su propia cuenta; pida a otro administrador que lo haga.", "warning")
    elif action == "activate":
        user.is_active_account = True
        flash(f"Cuenta de {user.username} activada.", "success")
    elif action == "deactivate":
        user.is_active_account = False
        flash(f"Cuenta de {user.username} desactivada.", "success")
    elif action == "level" and request.form.get("level") in LEVELS:
        user.level = request.form["level"]
        flash(f"Nivel de {user.username}: {user.level}. Aplica en su próximo inicio de sesión.", "success")
    else:
        flash("Acción no válida.", "danger")
    db.session.commit()
    return redirect(url_for("users.index"))