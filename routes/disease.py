"""Disease prediction routes."""
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from ai.disease_predictor import DiseasePredictor
from models import DiseasePrediction, db

disease_bp = Blueprint("disease", __name__, url_prefix="/api/disease")


@disease_bp.route("/symptoms", methods=["GET"])
@jwt_required()
def symptoms():
  return jsonify({"symptoms": DiseasePredictor.get_symptom_list()})


@disease_bp.route("/predict", methods=["POST"])
@jwt_required()
def predict():
  user_id = int(get_jwt_identity())
  data = request.get_json() or {}
  symptoms = data.get("symptoms", {})
  if not symptoms:
    return jsonify({"error": "Select at least one symptom"}), 400

  result = DiseasePredictor().predict(symptoms)
  record = DiseasePrediction(
    user_id=user_id,
    symptoms_json=symptoms,
    predicted_disease=result["predicted_disease"],
    confidence=result["confidence"],
    top_predictions=result["top_predictions"],
    risk_level=result["risk_level"],
    precautions=result["precautions"],
  )
  db.session.add(record)
  db.session.commit()
  return jsonify({**result, "prediction_id": record.id})


@disease_bp.route("/history", methods=["GET"])
@jwt_required()
def history():
  user_id = int(get_jwt_identity())
  items = DiseasePrediction.query.filter_by(user_id=user_id).order_by(DiseasePrediction.created_at.desc()).limit(10).all()
  return jsonify([p.to_dict() for p in items])
