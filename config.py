"""Application configuration."""
import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()
BASE_DIR = Path(__file__).resolve().parent


class Config:
  SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-in-production")
  JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "jwt-dev-secret-change-me")
  JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)

  SQLALCHEMY_DATABASE_URI = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:password@localhost:3306/ayurvedic_diet_db",
  )
  SQLALCHEMY_TRACK_MODIFICATIONS = False
  SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

  GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
  # gemini-2.0-flash is old; gemini-2.5-flash is the current stable default.
  # Override via .env if you want a newer/different model.
  GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

  DISEASE_MODEL_PATH = BASE_DIR / os.getenv("DISEASE_MODEL_PATH", "ai/models/disease_model.joblib")
  LABEL_ENCODER_PATH = BASE_DIR / os.getenv("LABEL_ENCODER_PATH", "ai/models/disease_labels.joblib")

  UPLOAD_FOLDER = BASE_DIR / "uploads"
  REPORTS_FOLDER = BASE_DIR / "reports"
  LOGS_FOLDER = BASE_DIR / "logs"

  DOSHA_TYPES = ("Vata", "Pitta", "Kapha")
  MEAL_TYPES = ("breakfast", "lunch", "dinner", "snack")


class DevelopmentConfig(Config):
  DEBUG = True


class ProductionConfig(Config):
  DEBUG = False


class TestingConfig(Config):
  TESTING = True
  SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
  GEMINI_API_KEY = "test-key"


config_map = {
  "development": DevelopmentConfig,
  "production": ProductionConfig,
  "testing": TestingConfig,
}