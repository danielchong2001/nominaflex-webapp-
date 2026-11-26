from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from ..api_client import ApiError
from ..helpers import admin_required, api, token

bp = Blueprint("employees", __name__, url_prefix="/employees")

FIELDS = ("cedula", "first_name", "last_name", "email", "position", "department", "base_salary", "hire_date")


def _payload(form, editing=False):
    data = {f: form.get(f, "").strip() for f in FIELDS}
    data["email"] = data["email"] or None
    if editing:
        data.pop("cedula")
        data.pop("hire_date")
        data["is_active"] = form.get("is_active") == "on"
    return data


@bp.get("")
@login_required
def index():
    """CU-07."""
    q = request.args.get("q", "").strip()
    only_active = request.args.get("only_active") == "on"
    return render_template(
        "employees.html", employees=api().employees(token(), q or None, only_active), q=q, only_active=only_active
    )


@bp.route("/new", methods=["GET", "POST"])
@login_required
def new():
    """CU-05."""
    if request.method == "POST":
        try:
            api().create_employee(token(), _payload(request.form))
        except ApiError as err:
            if err.status in (401, 403, 503):
                raise
            flash(err.detail, "danger")
            return render_template("employee_form.html", employee=request.form, editing=False), 422
        flash("Empleado registrado.", "success")
        return redirect(url_for("employees.index"))
    return render_template("employee_form.html", employee={}, editing=False)


@bp.route("/<int:employee_id>/edit", methods=["GET", "POST"])
@admin_required
def edit(employee_id):
    """CU-06."""
    if request.method == "POST":
        try:
            api().update_employee(token(), employee_id, _payload(request.form, editing=True))
        except ApiError as err:
            if err.status in (401, 403, 503):
                raise
            flash(err.detail, "danger")
            current = api().employee(token(), employee_id)
            current.update({k: v for k, v in request.form.items() if k in FIELDS})
            return render_template("employee_form.html", employee=current, editing=True), 422
        flash("Empleado actualizado.", "success")
        return redirect(url_for("employees.index"))
    return render_template("employee_form.html", employee=api().employee(token(), employee_id), editing=True)
