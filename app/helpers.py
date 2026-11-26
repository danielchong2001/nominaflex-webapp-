from datetime import datetime, timedelta, timezone
from functools import wraps

from flask import abort, current_app, flash, redirect, session, url_for
from flask_login import current_user, login_required

from .api_client import ApiClient

PANAMA = timezone(timedelta(hours=-5))  # Panamá no usa horario de verano


def api() -> ApiClient:
    return ApiClient(current_app.config["API_URL"], current_app.config["SERVICE_KEY"])


def token() -> str:
    return session.get("api_token", "")


def admin_required(view):
    """Atajo de interfaz: la autoridad real sobre cada operación es la API (RNF1)."""

    @wraps(view)
    @login_required
    def wrapper(*args, **kwargs):
        if not current_user.is_admin:
            abort(403)
        return view(*args, **kwargs)

    return wrapper


def money(value) -> str:
    try:
        return f"{float(value):,.2f}"
    except (TypeError, ValueError):
        return str(value)


def local_dt(value) -> str:
    if not value:
        return "—"
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return str(value)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(PANAMA).strftime("%Y-%m-%d %H:%M")


def go_back(default="auth.dashboard"):
    return redirect(url_for(default))
