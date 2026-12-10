"""AI Chatbot routes — Gemini powered AyurBot."""
from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from models import ChatMessage, User, db
from services.gemini_service import GeminiService

chatbot_bp = Blueprint("chatbot", __name__, url_prefix="/api/chatbot")


@chatbot_bp.route("/message", methods=["POST"])
@jwt_required()
def send_message():
  user_id = int(get_jwt_identity())
  user = db.session.get(User, user_id)
  data = request.get_json() or {}
  message = (data.get("message") or "").strip()
  if not message:
    return jsonify({"error": "Message required"}), 400

  db.session.add(ChatMessage(user_id=user_id, role="user", message=message, context="ayurveda"))
  history = ChatMessage.query.filter_by(user_id=user_id).order_by(ChatMessage.created_at.desc()).limit(10).all()
  history_list = [{"role": m.role, "message": m.message} for m in reversed(history)]

  gemini = GeminiService()
  reply = gemini.chat(message, user.to_dict(), history_list)
  db.session.add(ChatMessage(user_id=user_id, role="assistant", message=reply, context="ayurveda"))
  db.session.commit()

  return jsonify({"reply": reply, "ai_powered": gemini.is_available})


@chatbot_bp.route("/history", methods=["GET"])
@jwt_required()
def history():
  user_id = int(get_jwt_identity())
  items = ChatMessage.query.filter_by(user_id=user_id).order_by(ChatMessage.created_at.asc()).limit(50).all()
  return jsonify([{"role": m.role, "message": m.message, "created_at": m.created_at.isoformat()} for m in items])