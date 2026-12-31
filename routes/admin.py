
"""Admin panel routes."""
from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt_identity, jwt_required
from sqlalchemy import func

from models import (
    AuditLog,
    ChatMessage,
    DietPlan,
    DiseasePrediction,
    DoshaAssessment,
    FoodItem,
    ProgressLog,
    Report,
    User,
    db,
)
from utils import AppError, AuthError, NotFoundError

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


def _admin_only():
    user = db.session.get(User, int(get_jwt_identity()))
    if not user or user.role != "admin":
        raise AuthError("Admin access required")
    return user


@admin_bp.route("/stats", methods=["GET"])
@jwt_required()
def admin_stats():
    _admin_only()

    dosha_dist = db.session.query(
        DoshaAssessment.dominant_dosha,
        func.count(DoshaAssessment.id)
    ).group_by(DoshaAssessment.dominant_dosha).all()

    return jsonify({
        "total_users": User.query.count(),
        "active_users": User.query.filter_by(is_active=True).count(),
        "total_assessments": DoshaAssessment.query.count(),
        "total_diet_plans": DietPlan.query.count(),
        "total_predictions": DiseasePrediction.query.count(),
        "dosha_distribution": {d: c for d, c in dosha_dist},
        "recent_users": [
            u.to_dict()
            for u in User.query.order_by(
                User.created_at.desc()
            ).limit(10).all()
        ],
    })


@admin_bp.route("/users", methods=["GET"])
@jwt_required()
def list_users():
    _admin_only()

    return jsonify([
        u.to_dict()
        for u in User.query.order_by(
            User.created_at.desc()
        ).all()
    ])


@admin_bp.route("/users/<int:uid>/toggle", methods=["POST"])
@jwt_required()
def toggle_user(uid):
    admin_user = _admin_only()

    if admin_user.id == uid:
        raise AppError(
            "You cannot deactivate your own admin account", 400
        )

    user = db.session.get(User, uid)

    if not user:
        raise NotFoundError("User not found")

    user.is_active = not user.is_active

    db.session.add(AuditLog(
        user_id=admin_user.id,
        action="toggle_user",
        resource=f"user:{uid}",
        details={
            "user_id": uid,
            "is_active": user.is_active
        },
    ))

    db.session.commit()
    return jsonify(user.to_dict())


# Permanent Delete User API
@admin_bp.route("/users/<int:uid>", methods=["DELETE"])
@jwt_required()
def delete_user(uid):
    admin_user = _admin_only()

    if admin_user.id == uid:
        raise AppError(
            "You cannot delete your own admin account", 400
        )

    user = db.session.get(User, uid)

    if not user:
        raise NotFoundError("User not found")

    if user.role == "admin":
        raise AppError("Admin account cannot be deleted", 400)

    try:
        # Preserve reports generated for other users
        Report.query.filter(
            Report.generated_by == uid,
            Report.user_id != uid
        ).update(
            {Report.generated_by: None},
            synchronize_session=False
        )

        # Delete records belonging to this user
        Report.query.filter_by(user_id=uid).delete(
            synchronize_session=False
        )

        DoshaAssessment.query.filter_by(user_id=uid).delete(
            synchronize_session=False
        )

        DietPlan.query.filter_by(user_id=uid).delete(
            synchronize_session=False
        )

        DiseasePrediction.query.filter_by(user_id=uid).delete(
            synchronize_session=False
        )

        ProgressLog.query.filter_by(user_id=uid).delete(
            synchronize_session=False
        )

        ChatMessage.query.filter_by(user_id=uid).delete(
            synchronize_session=False
        )

        # Preserve audit history
        AuditLog.query.filter_by(user_id=uid).update(
            {AuditLog.user_id: None},
            synchronize_session=False
        )

        db.session.add(AuditLog(
            user_id=admin_user.id,
            action="delete_user",
            resource=f"user:{uid}",
            details={"deleted_user_email": user.email}
        ))

        db.session.delete(user)
        db.session.commit()

        return jsonify({
            "message": "User permanently deleted successfully"
        }), 200

    except Exception:
        db.session.rollback()
        raise


@admin_bp.route("/foods", methods=["GET"])
def list_foods():
    return jsonify([
        f.to_dict()
        for f in FoodItem.query.filter_by(is_active=True).all()
    ])
