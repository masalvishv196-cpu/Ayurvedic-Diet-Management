"""Application tests."""


def test_health(client):
  res = client.get("/api/reports/health")
  assert res.status_code == 200
  assert res.get_json()["status"] == "ok"


def test_login(client):
  res = client.post("/api/auth/login", json={"email": "user@ayurveda.com", "password": "User@123"})
  assert res.status_code == 200
  assert "token" in res.get_json()


def test_register(client):
  res = client.post("/api/auth/register", json={
    "email": "newuser@test.com", "password": "Test1234", "full_name": "New User", "age": 25,
  })
  assert res.status_code == 201


def test_dosha_assess(client, auth_headers):
  answers = {str(i): 0 for i in range(1, 11)}
  res = client.post("/api/dosha/assess", json={"answers": answers}, headers=auth_headers)
  assert res.status_code == 201
  data = res.get_json()
  assert "dominant_dosha" in data
  assert data["vata_score"] >= 0


def test_diet_recommend(client, auth_headers):
  res = client.post("/api/diet/recommend", json={"dosha": "Vata", "meal_type": "lunch"}, headers=auth_headers)
  assert res.status_code == 200
  data = res.get_json()
  assert "recommended_foods" in data or "meal_type" in data


def test_disease_predict(client, auth_headers):
  res = client.post("/api/disease/predict", json={"symptoms": {"fever": 1, "cough": 1}}, headers=auth_headers)
  assert res.status_code == 200
  data = res.get_json()
  assert "predicted_disease" in data
  assert len(data["top_predictions"]) >= 1


def test_progress_log(client, auth_headers):
  res = client.post("/api/progress/log", json={"weight_kg": 60, "energy_level": 7}, headers=auth_headers)
  assert res.status_code == 201


def test_chatbot(client, auth_headers):
  res = client.post("/api/chatbot/message", json={"message": "What foods are good for Vata?"}, headers=auth_headers)
  assert res.status_code == 200
  assert "reply" in res.get_json()


def test_dosha_analyzer():
  from ai.dosha_analyzer import DoshaAnalyzer
  result = DoshaAnalyzer().calculate({str(i): 0 for i in range(1, 11)})
  assert result["dominant_dosha"] in ("Vata", "Pitta", "Kapha")
