
from pathlib import Path

from flask import (
    Blueprint,
    jsonify,
    send_file,
    current_app
)

from flask_jwt_extended import (
    get_jwt_identity,
    jwt_required
)

from models import (
    User,
    DoshaAssessment,
    DietPlan,
    DiseasePrediction,
    ProgressLog,
    Report,
    db
)

from services.pdf_service import PdfService


reports_bp = Blueprint(
    "reports",
    __name__,
    url_prefix="/api/reports"
)


def get_report_folder():

    folder = current_app.config.get("REPORTS_FOLDER")

    if folder:
        return Path(folder).resolve()

    return (
        Path(current_app.instance_path) / "reports"
    ).resolve()


@reports_bp.route("/health/pdf", methods=["GET"])
@jwt_required()
def generate_health_pdf():

    try:

        user_id = get_jwt_identity()

        user = db.session.get(User, user_id)

        if not user:

            return jsonify({
                "success": False,
                "message": "User not found."
            }), 404

        dosha = (
            DoshaAssessment.query
            .filter_by(user_id=user.id)
            .order_by(DoshaAssessment.created_at.desc())
            .first()
        )

        diet_plans = (
            DietPlan.query
            .filter_by(user_id=user.id)
            .order_by(DietPlan.created_at.desc())
            .limit(10)
            .all()
        )

        disease_prediction = (
            DiseasePrediction.query
            .filter_by(user_id=user.id)
            .order_by(DiseasePrediction.created_at.desc())
            .first()
        )

        progress_logs = (
            ProgressLog.query
            .filter_by(user_id=user.id)
            .order_by(ProgressLog.logged_date.desc())
            .limit(10)
            .all()
        )

        pdf_service = PdfService()

        result = pdf_service.generate_health_report(
            user=user,
            dosha=dosha,
            diet_plans=diet_plans,
            disease_prediction=disease_prediction,
            progress_logs=progress_logs
        )

        report = Report(
            user_id=user.id,
            report_type="Health Report",
            file_path=result["file_path"],
            generated_by=str(user.id)
        )

        db.session.add(report)
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Health report generated successfully.",
            "report_id": report.id,
            "filename": result["filename"],
            "download_url": (
                f"/api/reports/download/{report.id}"
            )
        }), 200

    except Exception:

        db.session.rollback()

        current_app.logger.exception(
            "Health report generation failed"
        )

        return jsonify({
            "success": False,
            "message": (
                "Unable to generate health report. "
                "Please check server logs."
            )
        }), 500


@reports_bp.route(
    "/download/<int:report_id>",
    methods=["GET"]
)
@jwt_required()
def download_health_pdf(report_id):

    try:

        user_id = get_jwt_identity()

        report = Report.query.filter_by(
            id=report_id,
            user_id=user_id
        ).first()

        if not report:

            return jsonify({
                "success": False,
                "message": "Report not found."
            }), 404

        report_folder = get_report_folder()

        file_path = Path(
            report.file_path
        ).resolve()

        try:
            file_path.relative_to(report_folder)

        except ValueError:

            return jsonify({
                "success": False,
                "message": "Invalid report file path."
            }), 403

        if not file_path.exists():

            return jsonify({
                "success": False,
                "message": "PDF file does not exist."
            }), 404

        return send_file(
            str(file_path),
            mimetype="application/pdf",
            as_attachment=True,
            download_name="Ayurvedic_Health_Report.pdf",
            conditional=True
        )

    except Exception:

        current_app.logger.exception(
            "Health report download failed"
        )

        return jsonify({
            "success": False,
            "message": "Unable to download report."
        }), 500


@reports_bp.route("/health", methods=["GET"])
@jwt_required()
def health_report_status():

    return jsonify({
        "success": True,
        "message": "Health report service is working."
    }), 200
