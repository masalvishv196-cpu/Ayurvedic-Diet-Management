"""Dosha assessment routes."""
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from ai.dosha_analyzer import DoshaAnalyzer
from models import DoshaAssessment, User, db

dosha_bp = Blueprint("dosha", __name__, url_prefix="/api/dosha")


@dosha_bp.route("/questions", methods=["GET"])
@jwt_required()
def questions():
  return jsonify({"questions": DoshaAnalyzer().get_questions()})


@dosha_bp.route("/assess", methods=["POST"])
@jwt_required()
def assess():
  user_id = int(get_jwt_identity())
  data = request.get_json() or {}
  answers = data.get("answers", {})
  if not answers:
    return jsonify({"error": "Answers required"}), 400

  result = DoshaAnalyzer().calculate(answers)
  assessment = DoshaAssessment(
    user_id=user_id,
    vata_score=result["vata_score"],
    pitta_score=result["pitta_score"],
    kapha_score=result["kapha_score"],
    dominant_dosha=result["dominant_dosha"],
    secondary_dosha=result.get("secondary_dosha"),
    answers_json=answers,
    recommendations=result["recommendations"],
  )
  db.session.add(assessment)

  user = db.session.get(User, user_id)
  user.primary_dosha = result["dominant_dosha"]
  db.session.commit()

  return jsonify({**result, "assessment_id": assessment.id}), 201


@dosha_bp.route("/history", methods=["GET"])
@jwt_required()
def history():
  user_id = int(get_jwt_identity())
  items = DoshaAssessment.query.filter_by(user_id=user_id).order_by(DoshaAssessment.created_at.desc()).limit(10).all()
  return jsonify([a.to_dict() for a in items])
