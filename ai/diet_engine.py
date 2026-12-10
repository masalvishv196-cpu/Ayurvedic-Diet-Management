"""Diet recommendation engine — combines dosha rules with Gemini AI."""
from services.gemini_service import GeminiService


class DietEngine:
  def __init__(self):
    self.gemini = GeminiService()

  def generate_plan(self, user_profile: dict, dosha: str, meal_type: str,
                     secondary_dosha: str | None = None) -> dict:
    plan = self.gemini.get_diet_recommendation(user_profile, dosha, meal_type, secondary_dosha)
    plan["ai_powered"] = self.gemini.is_available
    plan["dosha"] = dosha
    plan["meal_type"] = meal_type
    return plan

  def generate_full_day(self, user_profile: dict, dosha: str,
                         secondary_dosha: str | None = None) -> dict:
    meals = {}
    for meal in ("breakfast", "lunch", "dinner", "snack"):
      meals[meal] = self.generate_plan(user_profile, dosha, meal, secondary_dosha)
    return {"dosha": dosha, "meals": meals}