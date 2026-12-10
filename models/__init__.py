"""SQLAlchemy ORM models."""
from datetime import datetime, date

import bcrypt
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
  __tablename__ = "users"
  id = db.Column(db.Integer, primary_key=True)
  email = db.Column(db.String(120), unique=True, nullable=False)
  password_hash = db.Column(db.String(255), nullable=False)
  full_name = db.Column(db.String(150), nullable=False)
  role = db.Column(db.Enum("admin", "user", "nutritionist", name="user_role"), default="user")
  age = db.Column(db.Integer)
  gender = db.Column(db.Enum("male", "female", "other", name="gender_type"))
  height_cm = db.Column(db.Float)
  weight_kg = db.Column(db.Float)
  blood_group = db.Column(db.String(5))
  phone = db.Column(db.String(20))
  primary_dosha = db.Column(db.String(20))
  health_goal = db.Column(db.String(100))
  medical_conditions = db.Column(db.Text)
  allergies = db.Column(db.Text)
  is_active = db.Column(db.Boolean, default=True)
  created_at = db.Column(db.DateTime, default=datetime.utcnow)
  updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

  dosha_assessments = db.relationship("DoshaAssessment", backref="user", lazy="dynamic")
  diet_plans = db.relationship("DietPlan", backref="user", lazy="dynamic")
  progress_logs = db.relationship("ProgressLog", backref="user", lazy="dynamic")

  def set_password(self, password: str):
    self.password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

  def check_password(self, password: str) -> bool:
    return bcrypt.checkpw(password.encode(), self.password_hash.encode())

  def to_dict(self):
    return {
      "id": self.id, "email": self.email, "full_name": self.full_name, "role": self.role,
      "age": self.age, "gender": self.gender, "height_cm": self.height_cm,
      "weight_kg": self.weight_kg, "blood_group": self.blood_group, "phone": self.phone,
      "primary_dosha": self.primary_dosha, "health_goal": self.health_goal,
      "medical_conditions": self.medical_conditions, "allergies": self.allergies,
      "is_active": self.is_active,
      "created_at": self.created_at.isoformat() if self.created_at else None,
    }


class DoshaAssessment(db.Model):
  __tablename__ = "dosha_assessments"
  id = db.Column(db.Integer, primary_key=True)
  user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
  vata_score = db.Column(db.Float, default=0)
  pitta_score = db.Column(db.Float, default=0)
  kapha_score = db.Column(db.Float, default=0)
  dominant_dosha = db.Column(db.String(20), nullable=False)
  secondary_dosha = db.Column(db.String(20))
  answers_json = db.Column(db.JSON)
  recommendations = db.Column(db.Text)
  created_at = db.Column(db.DateTime, default=datetime.utcnow)

  def to_dict(self):
    return {
      "id": self.id, "vata_score": self.vata_score, "pitta_score": self.pitta_score,
      "kapha_score": self.kapha_score, "dominant_dosha": self.dominant_dosha,
      "secondary_dosha": self.secondary_dosha, "recommendations": self.recommendations,
      "created_at": self.created_at.isoformat() if self.created_at else None,
    }


class DietPlan(db.Model):
  __tablename__ = "diet_plans"
  id = db.Column(db.Integer, primary_key=True)
  user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
  dosha = db.Column(db.String(20), nullable=False)
  meal_type = db.Column(db.Enum("breakfast", "lunch", "dinner", "snack", name="meal_type"), nullable=False)
  foods_json = db.Column(db.JSON)
  avoid_foods = db.Column(db.JSON)
  gemini_response = db.Column(db.Text)
  calories_estimate = db.Column(db.Integer)
  created_at = db.Column(db.DateTime, default=datetime.utcnow)

  def to_dict(self):
    return {
      "id": self.id, "dosha": self.dosha, "meal_type": self.meal_type,
      "foods": self.foods_json, "avoid_foods": self.avoid_foods,
      "gemini_response": self.gemini_response, "calories_estimate": self.calories_estimate,
      "created_at": self.created_at.isoformat() if self.created_at else None,
    }


class DiseasePrediction(db.Model):
  __tablename__ = "disease_predictions"
  id = db.Column(db.Integer, primary_key=True)
  user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
  symptoms_json = db.Column(db.JSON, nullable=False)
  predicted_disease = db.Column(db.String(150), nullable=False)
  confidence = db.Column(db.Float, nullable=False)
  top_predictions = db.Column(db.JSON)
  risk_level = db.Column(db.Enum("low", "medium", "high", name="risk_level"), default="low")
  precautions = db.Column(db.Text)
  created_at = db.Column(db.DateTime, default=datetime.utcnow)

  def to_dict(self):
    return {
      "id": self.id, "symptoms": self.symptoms_json, "predicted_disease": self.predicted_disease,
      "confidence": self.confidence, "top_predictions": self.top_predictions,
      "risk_level": self.risk_level, "precautions": self.precautions,
      "created_at": self.created_at.isoformat() if self.created_at else None,
    }


class ProgressLog(db.Model):
  __tablename__ = "progress_logs"
  id = db.Column(db.Integer, primary_key=True)
  user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
  weight_kg = db.Column(db.Float)
  bmi = db.Column(db.Float)
  energy_level = db.Column(db.Integer)
  sleep_hours = db.Column(db.Float)
  water_intake_ml = db.Column(db.Integer)
  mood = db.Column(db.String(30))
  notes = db.Column(db.Text)
  logged_date = db.Column(db.Date, nullable=False, default=date.today)
  created_at = db.Column(db.DateTime, default=datetime.utcnow)

  def to_dict(self):
    return {
      "id": self.id, "weight_kg": self.weight_kg, "bmi": self.bmi,
      "energy_level": self.energy_level, "sleep_hours": self.sleep_hours,
      "water_intake_ml": self.water_intake_ml, "mood": self.mood, "notes": self.notes,
      "logged_date": self.logged_date.isoformat() if self.logged_date else None,
    }


class ChatMessage(db.Model):
  __tablename__ = "chat_messages"
  id = db.Column(db.Integer, primary_key=True)
  user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
  role = db.Column(db.Enum("user", "assistant", name="chat_role"), nullable=False)
  message = db.Column(db.Text, nullable=False)
  context = db.Column(db.String(50))
  created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Report(db.Model):
  __tablename__ = "reports"
  id = db.Column(db.Integer, primary_key=True)
  user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
  report_type = db.Column(db.String(30), nullable=False)
  file_path = db.Column(db.String(500), nullable=False)
  generated_by = db.Column(db.Integer, db.ForeignKey("users.id"))
  created_at = db.Column(db.DateTime, default=datetime.utcnow)


class AuditLog(db.Model):
  __tablename__ = "audit_logs"
  id = db.Column(db.Integer, primary_key=True)
  user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
  action = db.Column(db.String(100), nullable=False)
  resource = db.Column(db.String(100))
  details = db.Column(db.JSON)
  created_at = db.Column(db.DateTime, default=datetime.utcnow)


class FoodItem(db.Model):
  __tablename__ = "food_database"
  id = db.Column(db.Integer, primary_key=True)
  name = db.Column(db.String(150), nullable=False)
  category = db.Column(db.String(50))
  dosha_effect = db.Column(db.String(20))
  benefits = db.Column(db.Text)
  calories_per_100g = db.Column(db.Integer)
  is_active = db.Column(db.Boolean, default=True)

  def to_dict(self):
    return {"id": self.id, "name": self.name, "category": self.category,
            "dosha_effect": self.dosha_effect, "benefits": self.benefits,
            "calories_per_100g": self.calories_per_100g}
