"""Diet recommendation routes — powered by Gemini AI, based on the user's Dosha Test result."""
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from ai.diet_engine import DietEngine
from models import DietPlan, DoshaAssessment, User, db

diet_bp = Blueprint("diet", __name__, url_prefix="/api/diet")


def _resolve_dosha(user_id: int, user: User, requested_dosha: str | None):
  """The diet plan must reflect the user's actual Dosha Test result whenever one
  exists, rather than an arbitrary manual selection. Returns
  (dosha, secondary_dosha, based_on_assessment, assessment_id)."""
  assessment = (
    DoshaAssessment.query.filter_by(user_id=user_id).order_by(DoshaAssessment.created_at.desc()).first()
  )
  if assessment:
    return assessment.dominant_dosha, assessment.secondary_dosha, True, assessment.id
  # No test taken yet — fall back to whatever is on the profile or was requested.
  dosha = user.primary_dosha or requested_dosha or "Vata"
  return dosha, None, False, None


@diet_bp.route("/recommend", methods=["POST"])
@jwt_required()
def recommend():
  user_id = int(get_jwt_identity())
  user = db.session.get(User, user_id)
  data = request.get_json() or {}

  meal_type = data.get("meal_type", "lunch")
  if meal_type not in ("breakfast", "lunch", "dinner", "snack"):
    meal_type = "lunch"

  dosha, secondary_dosha, based_on_assessment, assessment_id = _resolve_dosha(
    user_id, user, data.get("dosha")
  )

  plan = DietEngine().generate_plan(user.to_dict(), dosha, meal_type, secondary_dosha)
  plan["based_on_dosha_test"] = based_on_assessment
  plan["assessment_id"] = assessment_id

  record = DietPlan(
    user_id=user_id,
    dosha=dosha,
    meal_type=meal_type,
    foods_json=plan.get("recommended_foods", []),
    avoid_foods=plan.get("avoid_foods", []),
    gemini_response=str(plan),
    calories_estimate=plan.get("calories_estimate"),
  )
  db.session.add(record)
  db.session.commit()

  return jsonify({**plan, "plan_id": record.id})


@diet_bp.route("/full-day", methods=["POST"])
@jwt_required()
def full_day():
  user_id = int(get_jwt_identity())
  user = db.session.get(User, user_id)
  data = request.get_json() or {}

  dosha, secondary_dosha, based_on_assessment, assessment_id = _resolve_dosha(
    user_id, user, data.get("dosha")
  )

  result = DietEngine().generate_full_day(user.to_dict(), dosha, secondary_dosha)
  result["based_on_dosha_test"] = based_on_assessment
  result["assessment_id"] = assessment_id
  return jsonify(result)


@diet_bp.route("/history", methods=["GET"])
@jwt_required()
def history():
  user_id = int(get_jwt_identity())
  items = DietPlan.query.filter_by(user_id=user_id).order_by(DietPlan.created_at.desc()).limit(20).all()
  return jsonify([p.to_dict() for p in items])