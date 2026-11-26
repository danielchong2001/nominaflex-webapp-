from datetime import datetime, timezone

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

LEVELS = ("operador", "administrador")


class User(UserMixin, db.Model):
    """Usuarios del sistema (personal de RR. HH.). Vive solo en webapp-db."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(30), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(100), nullable=False)
    password_hash = db.Column(db.String(60), nullable=False)  # bcrypt
    level = db.Column(db.String(15), nullable=False, default="operador")
    is_active_account = db.Column("is_active", db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    @property
    def is_active(self) -> bool:  # Flask-Login
        return bool(self.is_active_account)

    @property
    def is_admin(self) -> bool:
        return self.level == "administrador"
