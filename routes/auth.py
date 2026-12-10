"""Authentication routes."""
from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required

from models import AuditLog, User, db
from utils import AuthError, ValidationError, validate_age, validate_email, validate_password

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
  data = request.get_json() or {}
  email = validate_email(data.get("email", ""))
  if User.query.filter_by(email=email).first():
    raise ValidationError("Email already registered")

  user = User(
    email=email,
    full_name=(data.get("full_name") or "").strip(),
    role="user",
    age=validate_age(data.get("age")),
    gender=data.get("gender") if data.get("gender") in ("male", "female", "other") else None,
    health_goal=data.get("health_goal", ""),
  )
  user.set_password(validate_password(data.get("password", "")))
  db.session.add(user)
  db.session.commit()

  token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
  return jsonify({"token": token, "user": user.to_dict()}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
  data = request.get_json() or {}
  user = User.query.filter_by(email=validate_email(data.get("email", ""))).first()
  if not user or not user.check_password(data.get("password", "")):
    raise AuthError("Invalid email or password")
  if not user.is_active:
    raise AuthError("Account is deactivated")

  token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
  db.session.add(AuditLog(user_id=user.id, action="login"))
  db.session.commit()
  return jsonify({"token": token, "user": user.to_dict()})


@auth_bp.route("/me", methods=["GET", "PUT"])
@jwt_required()
def profile():
  user = db.session.get(User, int(get_jwt_identity()))
  if request.method == "GET":
    return jsonify(user.to_dict())

  data = request.get_json() or {}
  for field in ("full_name", "age", "gender", "height_cm", "weight_kg", "blood_group",
                "phone", "health_goal", "medical_conditions", "allergies", "primary_dosha"):
    if field in data:
      if field == "age":
        setattr(user, field, validate_age(data[field]))
      else:
        setattr(user, field, data[field])
  db.session.commit()
  return jsonify(user.to_dict())
