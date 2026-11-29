from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..helpers import admin_required, api, token

bp = Blueprint("payroll", __name__, url_prefix="/payroll")


@bp.get("")
@admin_required
def index():
    return render_template("payrolls.html", payrolls=api().payrolls(token()), default_period=date.today().strftime("%Y-%m"))


@bp.post("")
@admin_required
def generate():
    """CU-11."""
    created = api().generate_payroll(token(), request.form.get("period", "").strip())
    flash(f"Planilla {created['period']} generada.", "success")
    return redirect(url_for("payroll.detail", payroll_id=created["id"]))


@bp.get("/<int:payroll_id>")
@admin_required
def detail(payroll_id):
    """CU-12."""
    return render_template("payroll_detail.html", p=api().payroll(token(), payroll_id))