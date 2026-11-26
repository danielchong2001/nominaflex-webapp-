from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from ..helpers import api, token

bp = Blueprint("attendance", __name__, url_prefix="/attendance")


@bp.get("")
@login_required
def index():
    """CU-09, y formulario de CU-08."""
    employee_id = request.args.get("employee_id", type=int)
    date_from = request.args.get("date_from", "")
    date_to = request.args.get("date_to", "")
    client = api()
    employees = client.employees(token(), only_active=True)
    rows = client.attendance(token(), employee_id, date_from, date_to)
    return render_template(
        "attendance.html",
        employees=employees,
        rows=rows,
        employee_id=employee_id,
        date_from=date_from,
        date_to=date_to,
    )


@bp.post("/<kind>")
@login_required
def mark(kind):
    """CU-08. La hora la pone la API, no el navegador (RNF3)."""
    if kind not in ("check-in", "check-out"):
        return redirect(url_for("attendance.index"))
    employee_id = request.form.get("employee_id", type=int)
    if not employee_id:
        flash("Seleccione un empleado.", "danger")
        return redirect(url_for("attendance.index"))
    row = api().check(token(), kind, employee_id)
    verb = "Entrada" if kind == "check-in" else "Salida"
    flash(f"{verb} registrada para {row['employee_name']}.", "success")
    return redirect(url_for("attendance.index"))
