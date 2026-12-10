"""Dosha assessment engine — Vata, Pitta, Kapha scoring."""

DOSHA_QUESTIONS = [
  {"id": 1, "question": "Body frame", "options": [
    {"text": "Thin, light, difficulty gaining weight", "vata": 3, "pitta": 0, "kapha": 0},
    {"text": "Medium build, muscular", "vata": 0, "pitta": 3, "kapha": 0},
    {"text": "Large, heavy, gains weight easily", "vata": 0, "pitta": 0, "kapha": 3},
  ]},
  {"id": 2, "question": "Skin type", "options": [
    {"text": "Dry, rough, cool", "vata": 3, "pitta": 0, "kapha": 0},
    {"text": "Warm, oily, sensitive, reddish", "vata": 0, "pitta": 3, "kapha": 0},
    {"text": "Thick, oily, smooth, cool", "vata": 0, "pitta": 0, "kapha": 3},
  ]},
  {"id": 3, "question": "Appetite", "options": [
    {"text": "Irregular, variable", "vata": 3, "pitta": 0, "kapha": 0},
    {"text": "Strong, gets irritable if meals are missed", "vata": 0, "pitta": 3, "kapha": 0},
    {"text": "Steady, can skip meals easily", "vata": 0, "pitta": 0, "kapha": 3},
  ]},
  {"id": 4, "question": "Digestion", "options": [
    {"text": "Gas, bloating, constipation", "vata": 3, "pitta": 0, "kapha": 0},
    {"text": "Acid reflux, burning sensation", "vata": 0, "pitta": 3, "kapha": 0},
    {"text": "Slow, heavy feeling after eating", "vata": 0, "pitta": 0, "kapha": 3},
  ]},
  {"id": 5, "question": "Sleep pattern", "options": [
    {"text": "Light, interrupted, difficulty falling asleep", "vata": 3, "pitta": 0, "kapha": 0},
    {"text": "Moderate, wakes if too warm", "vata": 0, "pitta": 3, "kapha": 0},
    {"text": "Deep, long, hard to wake up", "vata": 0, "pitta": 0, "kapha": 3},
  ]},
  {"id": 6, "question": "Energy levels", "options": [
    {"text": "Bursts of energy, then fatigue", "vata": 3, "pitta": 0, "kapha": 0},
    {"text": "Intense, competitive, driven", "vata": 0, "pitta": 3, "kapha": 0},
    {"text": "Steady, calm, endurance", "vata": 0, "pitta": 0, "kapha": 3},
  ]},
  {"id": 7, "question": "Mental activity", "options": [
    {"text": "Restless, anxious, many thoughts", "vata": 3, "pitta": 0, "kapha": 0},
    {"text": "Sharp, focused, argumentative", "vata": 0, "pitta": 3, "kapha": 0},
    {"text": "Calm, slow to learn but good memory", "vata": 0, "pitta": 0, "kapha": 3},
  ]},
  {"id": 8, "question": "Climate preference", "options": [
    {"text": "Prefers warm, dislikes cold/wind", "vata": 3, "pitta": 0, "kapha": 0},
    {"text": "Prefers cool, dislikes heat", "vata": 0, "pitta": 3, "kapha": 0},
    {"text": "Prefers warm and dry, dislikes damp", "vata": 0, "pitta": 0, "kapha": 3},
  ]},
  {"id": 9, "question": "Emotional tendency", "options": [
    {"text": "Fearful, worried, nervous", "vata": 3, "pitta": 0, "kapha": 0},
    {"text": "Angry, irritable, impatient", "vata": 0, "pitta": 3, "kapha": 0},
    {"text": "Calm, attached, forgiving", "vata": 0, "pitta": 0, "kapha": 3},
  ]},
  {"id": 10, "question": "Speech pattern", "options": [
    {"text": "Fast, talkative, scattered", "vata": 3, "pitta": 0, "kapha": 0},
    {"text": "Sharp, precise, persuasive", "vata": 0, "pitta": 3, "kapha": 0},
    {"text": "Slow, melodious, deliberate", "vata": 0, "pitta": 0, "kapha": 3},
  ]},
]

DOSHA_RECOMMENDATIONS = {
  "Vata": (
    "Favor warm, moist, grounding foods. Include ghee, cooked grains, root vegetables, "
    "and warm spices (ginger, cumin). Avoid cold, dry, raw foods. Maintain regular meal times "
    "and practice oil massage (Abhyanga)."
  ),
  "Pitta": (
    "Favor cooling, sweet, bitter foods. Include cucumber, coconut, leafy greens, and sweet fruits. "
    "Avoid spicy, sour, salty, and fried foods. Stay cool, practice moderation, and avoid skipping meals."
  ),
  "Kapha": (
    "Favor light, warm, spicy foods. Include legumes, barley, honey, and pungent spices. "
    "Avoid heavy, oily, sweet, and cold foods. Exercise regularly and avoid daytime naps."
  ),
}


class DoshaAnalyzer:
  def get_questions(self) -> list:
    return DOSHA_QUESTIONS

  def calculate(self, answers: dict) -> dict:
    """answers: {question_id: option_index}"""
    scores = {"Vata": 0, "Pitta": 0, "Kapha": 0}
    for q in DOSHA_QUESTIONS:
      qid = str(q["id"])
      if qid not in answers:
        continue
      idx = int(answers[qid])
      if 0 <= idx < len(q["options"]):
        opt = q["options"][idx]
        scores["Vata"] += opt["vata"]
        scores["Pitta"] += opt["pitta"]
        scores["Kapha"] += opt["kapha"]

    total = sum(scores.values()) or 1
    pct = {k: round(v / total * 100, 1) for k, v in scores.items()}
    ranked = sorted(pct.items(), key=lambda x: x[1], reverse=True)
    dominant = ranked[0][0]
    secondary = ranked[1][0] if ranked[1][1] > 15 else None

    return {
      "vata_score": pct["Vata"],
      "pitta_score": pct["Pitta"],
      "kapha_score": pct["Kapha"],
      "dominant_dosha": dominant,
      "secondary_dosha": secondary,
      "recommendations": DOSHA_RECOMMENDATIONS.get(dominant, ""),
      "chart_data": {"labels": list(pct.keys()), "values": list(pct.values())},
    }
