from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..helpers import api, token

bp = Blueprint("vacations", __name__, url_prefix="/vacations")


@bp.get("")
@login_required
def index():
    return render_template("vacations_index.html", employees=api().employees(token(), only_active=True))


@bp.get("/<int:employee_id>")
@login_required
def balance(employee_id):
    """CU-09."""
    return render_template("vacations.html", b=api().vacation_balance(token(), employee_id))


@bp.post("/<int:employee_id>")
@login_required
def register(employee_id):
    """CU-10. Solo Administrador: la API responde 403 si el nivel no alcanza."""
    if not current_user.is_admin:
        flash("Registrar vacaciones requiere nivel Administrador.", "danger")
        return redirect(url_for("vacations.balance", employee_id=employee_id))
    api().register_vacation(
        token(), employee_id, request.form.get("start_date", ""), request.form.get("end_date", "")
    )
    flash("Vacaciones registradas.", "success")
    return redirect(url_for("vacations.balance", employee_id=employee_id))