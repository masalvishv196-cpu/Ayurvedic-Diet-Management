"""PDF report routes."""
from pathlib import Path

from flask import Blueprint, jsonify, request, send_file
from flask_jwt_extended import get_jwt_identity, jwt_required

from models import DietPlan, DoshaAssessment, ProgressLog, User, db
from services.pdf_service import PdfService
from utils import NotFoundError

reports_bp = Blueprint("reports", __name__, url_prefix="/api/reports")


@reports_bp.route("/health/pdf", methods=["GET"])
@jwt_required()
def health_pdf():
  user_id = int(get_jwt_identity())
  user = db.session.get(User, user_id)
  dosha = DoshaAssessment.query.filter_by(user_id=user_id).order_by(DoshaAssessment.created_at.desc()).first()
  diets = DietPlan.query.filter_by(user_id=user_id).order_by(DietPlan.created_at.desc()).limit(5).all()
  progress = ProgressLog.query.filter_by(user_id=user_id).order_by(ProgressLog.logged_date.desc()).limit(10).all()

  path = PdfService().generate_health_report(user, dosha, diets, progress)
  return jsonify({"file_path": path, "download_url": f"/api/reports/download?path={path}"})


@reports_bp.route("/download", methods=["GET"])
@jwt_required()
def download():
  path = request.args.get("path", "")
  if not path or not Path(path).exists():
    raise NotFoundError("Report file not found")
  return send_file(path, as_attachment=True)


@reports_bp.route("/health", methods=["GET"])
def health_check():
  return jsonify({"status": "ok", "service": "Ayurvedic Diet Management System"})
