import re
import secrets
from datetime import timedelta
from flask import Blueprint, request, jsonify, current_app
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import or_
from app.extensions import db
from app.models import User, PasswordResetOTP, utcnow
from app.decorators import role_required

auth_bp = Blueprint("auth", __name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MOBILE_RE = re.compile(r"^[6-9]\d{9}$")


def find_user(identifier):
    identifier = (identifier or "").strip().lower()
    return User.query.filter(
        or_(User.email == identifier, User.mobile == identifier)
    ).first()


# ---------- FR-AU-01: Register ----------
@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    mobile = (data.get("mobile") or "").strip()
    city = (data.get("city") or "").strip()
    password = data.get("password") or ""
    role = data.get("role")

    errors = {}
    if len(name) < 2:
        errors["name"] = "Name is required"
    if not EMAIL_RE.match(email):
        errors["email"] = "Enter a valid email"
    if not MOBILE_RE.match(mobile):
        errors["mobile"] = "Enter a valid 10-digit mobile number"
    if not city:
        errors["city"] = "City is required"
    if len(password) < 8:
        errors["password"] = "Password must be at least 8 characters"
    if role not in ("customer", "technician"):
        errors["role"] = "Role must be customer or technician"
    if errors:
        return jsonify(errors=errors), 400

    if User.query.filter_by(email=email).first():
        return jsonify(errors={"email": "Email already registered"}), 409
    if User.query.filter_by(mobile=mobile).first():
        return jsonify(errors={"mobile": "Mobile already registered"}), 409

    user = User(
        name=name, email=email, mobile=mobile, city=city, role=role,
        # technicians stay pending until admin approves (FR-TE-01)
        status="pending" if role == "technician" else "active",
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return jsonify(message="Registered successfully", user=user.to_dict()), 201


# ---------- FR-AU-02: Login ----------
@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    user = find_user(data.get("identifier"))

    if not user or not user.check_password(data.get("password") or ""):
        return jsonify(error="Invalid credentials"), 401
    if user.status == "suspended":
        return jsonify(error="Account suspended. Contact admin."), 403

    login_user(user)
    return jsonify(message="Login successful", user=user.to_dict())


# ---------- FR-AU-04: Logout ----------
@auth_bp.post("/logout")
@login_required
def logout():
    logout_user()
    return jsonify(message="Logged out")


@auth_bp.get("/me")
@login_required
def me():
    return jsonify(user=current_user.to_dict())


# ---------- FR-AU-04: Password reset with simulated OTP ----------
@auth_bp.post("/forgot-password")
def forgot_password():
    data = request.get_json(silent=True) or {}
    user = find_user(data.get("identifier"))

    response = {"message": "If the account exists, an OTP has been sent."}
    if user:
        otp = f"{secrets.randbelow(1_000_000):06d}"
        db.session.add(PasswordResetOTP(
            user_id=user.id, otp=otp,
            expires_at=utcnow() + timedelta(minutes=10)))
        db.session.commit()
        print(f"[SIMULATED SMS] OTP for {user.email}: {otp}")  # console = "SMS"
        if current_app.debug:
            response["dev_otp"] = otp  # only in debug mode, to ease testing
    return jsonify(response)


@auth_bp.post("/reset-password")
def reset_password():
    data = request.get_json(silent=True) or {}
    user = find_user(data.get("identifier"))
    new_password = data.get("new_password") or ""

    if len(new_password) < 8:
        return jsonify(error="Password must be at least 8 characters"), 400
    if not user:
        return jsonify(error="Invalid OTP"), 400

    record = (PasswordResetOTP.query
              .filter_by(user_id=user.id, otp=str(data.get("otp")), used=False)
              .order_by(PasswordResetOTP.id.desc()).first())
    if not record or record.expires_at < utcnow():
        return jsonify(error="Invalid or expired OTP"), 400

    user.set_password(new_password)
    record.used = True
    db.session.commit()
    return jsonify(message="Password updated. Please log in.")


# ---------- FR-AU-03: Role-protection demo routes (remove later) ----------
@auth_bp.get("/test/customer")
@role_required("customer")
def test_customer():
    return jsonify(message="Hello customer")


@auth_bp.get("/test/technician")
@role_required("technician")
def test_technician():
    return jsonify(message="Hello technician")


@auth_bp.get("/test/admin")
@role_required("admin")
def test_admin():
    return jsonify(message="Hello admin")