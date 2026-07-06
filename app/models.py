import uuid
from datetime import datetime, timezone

from .extensions import db


def gen_uuid() -> str:
    return str(uuid.uuid4())


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.String(36), primary_key=True, default=gen_uuid)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), nullable=False, unique=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    bio = db.Column(db.String(500), nullable=True, default="")
    avatar_url = db.Column(db.String(500), nullable=True, default="")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_public_dict(self) -> dict:
        """Never include password_hash here."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "bio": self.bio or "",
            "avatar_url": self.avatar_url or "",
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
