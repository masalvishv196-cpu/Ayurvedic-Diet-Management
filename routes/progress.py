"""Progress tracking routes."""
from datetime import date

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from models import ProgressLog, User, db
from utils import AppError, calc_bmi, to_float, to_int

progress_bp = Blueprint("progress", __name__, url_prefix="/api/progress")


@progress_bp.route("/log", methods=["POST"])
@jwt_required()
def log_progress():
  user_id = int(get_jwt_identity())
  user = db.session.get(User, user_id)
  if not user:
    raise AppError("User not found", 404)

  data = request.get_json() or {}

  weight = to_float(data.get("weight_kg"))
  if weight is None:
    weight = user.weight_kg

  height = to_float(user.height_cm)
  bmi = calc_bmi(weight, height) if weight and height else to_float(data.get("bmi"))

  entry = ProgressLog(
    user_id=user_id,
    weight_kg=weight,
    bmi=bmi,
    energy_level=to_int(data.get("energy_level")),
    sleep_hours=to_float(data.get("sleep_hours")),
    water_intake_ml=to_int(data.get("water_intake_ml")),
    mood=data.get("mood") or None,
    notes=data.get("notes") or None,
    logged_date=date.today(),
  )

  if weight:
    user.weight_kg = weight

  db.session.add(entry)
  db.session.commit()
  return jsonify(entry.to_dict()), 201


@progress_bp.route("/logs", methods=["GET"])
@jwt_required()
def get_logs():
  user_id = int(get_jwt_identity())
  items = ProgressLog.query.filter_by(user_id=user_id).order_by(ProgressLog.logged_date.desc()).limit(30).all()
  return jsonify([l.to_dict() for l in items])