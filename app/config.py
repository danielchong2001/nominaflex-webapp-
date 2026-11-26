import os
from datetime import timedelta


def _required(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"Falta la variable de entorno {name}")
    return value


class Config:
    """Configuración desde el entorno; los secretos nunca viven en el código."""

    SECRET_KEY = _required("SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = _required("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
    API_URL = os.environ.get("API_URL", "http://api-service:8000")
    SERVICE_KEY = _required("SERVICE_KEY")
    # La sesión dura lo mismo que el token de la API (30 min)
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
