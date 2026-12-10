"""Dashboard analytics routes."""
from datetime import date, timedelta

from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from sqlalchemy import func

from models import DietPlan, DoshaAssessment, ProgressLog, User, db
from services.gemini_service import GeminiService
from utils import calc_bmi

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")
gemini_service = GeminiService()


@dashboard_bp.route("/stats", methods=["GET"])
@jwt_required()
def stats():
  user_id = int(get_jwt_identity())
  user = db.session.get(User, user_id)
  is_admin = user.role == "admin"

  dosha = DoshaAssessment.query.filter_by(user_id=user_id).order_by(DoshaAssessment.created_at.desc()).first()
  latest_progress = ProgressLog.query.filter_by(user_id=user_id).order_by(ProgressLog.logged_date.desc()).first()
  diet_count = DietPlan.query.filter_by(user_id=user_id).count()

  bmi = calc_bmi(user.weight_kg, user.height_cm) if user.weight_kg and user.height_cm else (
    latest_progress.bmi if latest_progress else 0
  )

  labels, weights = [], []
  logs = ProgressLog.query.filter_by(user_id=user_id).order_by(ProgressLog.logged_date.desc()).limit(14).all()
  for log in reversed(logs):
    labels.append(log.logged_date.strftime("%d %b") if log.logged_date else "")
    weights.append(log.weight_kg or 0)

  energy_labels, energy_vals = [], []
  for log in reversed(logs[-7:]):
    energy_labels.append(log.logged_date.strftime("%a") if log.logged_date else "")
    energy_vals.append(log.energy_level or 0)

  return jsonify({
    "user": user.to_dict(),
    "bmi": bmi,
    "bmi_category": _bmi_category(bmi),
    "primary_dosha": user.primary_dosha or (dosha.dominant_dosha if dosha else None),
    "dosha_scores": {
      "vata": dosha.vata_score if dosha else 0,
      "pitta": dosha.pitta_score if dosha else 0,
      "kapha": dosha.kapha_score if dosha else 0,
    } if dosha else None,
    "diet_plans_count": diet_count,
    "total_users": User.query.count() if is_admin else 1,
    "weight_trend": {"labels": labels, "values": weights},
    "energy_trend": {"labels": energy_labels, "values": energy_vals},
    "latest_progress": latest_progress.to_dict() if latest_progress else None,
  })


@dashboard_bp.route("/insight", methods=["GET"])
@jwt_required()
def insight():
  """Dynamic, Gemini-generated wellness insight based on the user's current stats.
  Regenerated on each call so it stays current with fresh dosha/progress/diet data."""
  user_id = int(get_jwt_identity())
  user = db.session.get(User, user_id)

  dosha = DoshaAssessment.query.filter_by(user_id=user_id).order_by(DoshaAssessment.created_at.desc()).first()
  diet_count = DietPlan.query.filter_by(user_id=user_id).count()
  logs = ProgressLog.query.filter_by(user_id=user_id).order_by(ProgressLog.logged_date.desc()).limit(14).all()

  labels, weights = [], []
  for log in reversed(logs):
    labels.append(log.logged_date.strftime("%d %b") if log.logged_date else "")
    weights.append(log.weight_kg or 0)

  energy_labels, energy_vals = [], []
  for log in reversed(logs[-7:]):
    energy_labels.append(log.logged_date.strftime("%a") if log.logged_date else "")
    energy_vals.append(log.energy_level or 0)

  bmi = calc_bmi(user.weight_kg, user.height_cm) if user.weight_kg and user.height_cm else (
    logs[0].bmi if logs else 0
  )
  primary_dosha = user.primary_dosha or (dosha.dominant_dosha if dosha else None)

  data = gemini_service.get_dashboard_insight(
    user_profile=user.to_dict(),
    dosha=primary_dosha,
    bmi=bmi,
    bmi_category=_bmi_category(bmi),
    weight_trend={"labels": labels, "values": weights},
    energy_trend={"labels": energy_labels, "values": energy_vals},
    diet_count=diet_count,
  )
  return jsonify(data)


def _bmi_category(bmi: float) -> str:
  if bmi <= 0:
    return "Unknown"
  if bmi < 18.5:
    return "Underweight"
  if bmi < 25:
    return "Normal"
  if bmi < 30:
    return "Overweight"
  return "Obese"