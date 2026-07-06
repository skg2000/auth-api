from flask import Blueprint, g, jsonify, request

from ..extensions import db
from ..middleware import login_required

profile_bp = Blueprint("profile", __name__)


@profile_bp.get("/me")
@login_required
def get_my_profile():
    return jsonify(g.current_user.to_public_dict()), 200


@profile_bp.put("/me")
@login_required
def update_my_profile():
    data = request.get_json(silent=True) or {}
    user = g.current_user

    if "name" in data:
        name = (data.get("name") or "").strip()
        if not name:
            return jsonify({"error": "name cannot be empty"}), 400
        user.name = name

    if "bio" in data:
        user.bio = (data.get("bio") or "").strip()

    if "avatar_url" in data:
        user.avatar_url = (data.get("avatar_url") or "").strip()

    db.session.commit()
    return jsonify(user.to_public_dict()), 200
