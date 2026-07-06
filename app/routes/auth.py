from flask import Blueprint, jsonify, request

from ..auth_utils import generate_token, hash_password, is_valid_email, verify_password
from ..extensions import db
from ..models import User
from ..rate_limit import is_blocked, record_failure, record_success

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not name or not email or not password:
        return jsonify({"error": "name, email, and password are required"}), 400

    if not is_valid_email(email):
        return jsonify({"error": "Invalid email format"}), 400

    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400

    if User.query.filter_by(email=email).first() is not None:
        return jsonify({"error": "Email is already registered"}), 409

    user = User(name=name, email=email, password_hash=hash_password(password))
    db.session.add(user)
    db.session.commit()

    token = generate_token(user.id)
    return jsonify({"token": token, "user": user.to_public_dict()}), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "email and password are required"}), 400

    blocked, seconds_remaining = is_blocked(email)
    if blocked:
        return jsonify({
            "error": f"Too many failed attempts. Try again in {seconds_remaining} seconds."
        }), 429

    generic_error = {"error": "Invalid email or password"}, 401

    user = User.query.filter_by(email=email).first()
    if user is None or not verify_password(password, user.password_hash):
        record_failure(email)
        return generic_error

    record_success(email)
    token = generate_token(user.id)
    return jsonify({"token": token, "user": user.to_public_dict()}), 200
