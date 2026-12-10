"""Logging, exceptions, validators."""
import logging
import re
import sys
from pathlib import Path


def setup_logging(log_dir: Path) -> logging.Logger:
  log_dir.mkdir(parents=True, exist_ok=True)
  logger = logging.getLogger("ayurvedic_diet")
  logger.setLevel(logging.INFO)
  if logger.handlers:
    return logger
  fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
  fh = logging.FileHandler(log_dir / "app.log", encoding="utf-8")
  fh.setFormatter(fmt)
  sh = logging.StreamHandler(sys.stdout)
  sh.setFormatter(fmt)
  logger.addHandler(fh)
  logger.addHandler(sh)
  return logger


class AppError(Exception):
  def __init__(self, message: str, status_code: int = 400):
    super().__init__(message)
    self.message = message
    self.status_code = status_code


class AuthError(AppError):
  def __init__(self, message="Authentication failed"):
    super().__init__(message, 401)


class NotFoundError(AppError):
  def __init__(self, message="Not found"):
    super().__init__(message, 404)


class ValidationError(AppError):
  def __init__(self, message="Validation failed"):
    super().__init__(message, 422)


EMAIL_RE = re.compile(r"^[\w.\-]+@[\w.\-]+\.\w+$")


def validate_email(email: str) -> str:
  email = (email or "").strip().lower()
  if not EMAIL_RE.match(email):
    raise ValidationError("Invalid email address")
  return email


def validate_password(password: str) -> str:
  if not password or len(password) < 8:
    raise ValidationError("Password must be at least 8 characters")
  if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
    raise ValidationError("Password must contain letters and numbers")
  return password


def validate_age(age) -> int | None:
  if age is None:
    return None
  age = int(age)
  if age < 1 or age > 120:
    raise ValidationError("Age must be between 1 and 120")
  return age


def to_float(value, default=None):
  """Safely coerce a value (possibly a string from a JSON body/form) to float."""
  if value is None or value == "":
    return default
  try:
    return float(value)
  except (TypeError, ValueError):
    return default


def to_int(value, default=None):
  """Safely coerce a value (possibly a string from a JSON body/form) to int."""
  if value is None or value == "":
    return default
  try:
    return int(float(value))
  except (TypeError, ValueError):
    return default


def calc_bmi(weight_kg, height_cm) -> float:
  weight_kg = to_float(weight_kg)
  height_cm = to_float(height_cm)
  if not weight_kg or not height_cm:
    return 0.0
  h = height_cm / 100
  return round(weight_kg / (h * h), 2)