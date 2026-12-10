"""Flask application factory."""
import os
from pathlib import Path

from flask import Flask, jsonify, render_template
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_migrate import Migrate

from config import config_map
from models import FoodItem, User, db
from utils import AppError, setup_logging


def create_app(config_name=None):
  app = Flask(__name__, template_folder="templates", static_folder="static")
  env = config_name or os.getenv("FLASK_ENV", "development")
  app.config.from_object(config_map.get(env, config_map["development"]))

  for folder in (app.config["UPLOAD_FOLDER"], app.config["REPORTS_FOLDER"],
                 app.config["LOGS_FOLDER"], Path(app.config["DISEASE_MODEL_PATH"]).parent):
    Path(folder).mkdir(parents=True, exist_ok=True)

  setup_logging(app.config["LOGS_FOLDER"])
  db.init_app(app)
  Migrate(app, db)
  JWTManager(app)
  CORS(app)

  limiter = Limiter(get_remote_address, app=app, default_limits=["300 per hour"], storage_uri="memory://")
  if app.config.get("TESTING"):
    limiter.enabled = False

  _register_blueprints(app)
  _register_pages(app)
  _register_errors(app)

  with app.app_context():
    db.create_all()
    _seed(app)

  return app


def _register_blueprints(app):
  from routes.auth import auth_bp
  from routes.dashboard import dashboard_bp
  from routes.dosha import dosha_bp
  from routes.diet import diet_bp
  from routes.disease import disease_bp
  from routes.chatbot import chatbot_bp
  from routes.progress import progress_bp
  from routes.reports import reports_bp
  from routes.admin import admin_bp
  for bp in (auth_bp, dashboard_bp, dosha_bp, diet_bp, disease_bp,
             chatbot_bp, progress_bp, reports_bp, admin_bp):
    app.register_blueprint(bp)


def _register_pages(app):
  pages = {
    "/": "index.html",
    "/register": "register.html",
    "/dashboard": "dashboard.html",
    "/profile": "profile.html",
    "/dosha": "dosha.html",
    "/diet": "diet.html",
    "/disease": "disease.html",
    "/chatbot": "chatbot.html",
    "/progress": "progress.html",
    "/admin": "admin.html",
  }
  for route, template in pages.items():
    app.add_url_rule(route, endpoint=route, view_func=lambda t=template: render_template(t))


def _register_errors(app):
  @app.errorhandler(AppError)
  def handle_app_error(e):
    return jsonify({"error": e.message}), e.status_code


def _seed(app):
  if User.query.filter_by(role="admin").first():
    return

  admin = User(email="admin@ayurveda.com", full_name="System Admin", role="admin", health_goal="Wellness")
  admin.set_password("Admin@123")
  user = User(email="user@ayurveda.com", full_name="Demo User", role="user",
              age=28, gender="female", height_cm=165, weight_kg=58, health_goal="Weight management")
  user.set_password("User@123")
  db.session.add_all([admin, user])

  foods = [
    ("Khichdi", "grain", "Vata", "Easy to digest, balances all doshas", 120),
    ("Ghee", "fat", "Vata", "Nourishing, improves digestion", 900),
    ("Turmeric Milk", "beverage", "Pitta", "Anti-inflammatory, cooling", 80),
    ("Moong Dal", "protein", "Kapha", "Light protein, detoxifying", 105),
    ("Ginger Tea", "beverage", "Vata", "Warming, aids digestion", 5),
    ("Coconut Water", "beverage", "Pitta", "Cooling, hydrating", 19),
    ("Barley", "grain", "Kapha", "Light grain, reduces kapha", 123),
    ("Ashwagandha", "herb", "Vata", "Adaptogen, reduces stress", 0),
    ("Triphala", "herb", "Kapha", "Digestive cleanser", 0),
    ("Basmati Rice", "grain", "Pitta", "Cooling, easy to digest", 130),
  ]
  for name, cat, dosha, benefits, cal in foods:
    db.session.add(FoodItem(name=name, category=cat, dosha_effect=dosha, benefits=benefits, calories_per_100g=cal))

  db.session.commit()
  app.logger.info("Seeded admin, demo user, and food database")


if __name__ == "__main__":
  create_app().run(host="0.0.0.0", port=5000, debug=True)
