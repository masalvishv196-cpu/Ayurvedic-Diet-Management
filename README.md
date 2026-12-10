# Ayurvedic Diet Management System

A production-ready **Ayurvedic healthcare web application** with dosha assessment, **Gemini AI-powered diet recommendations**, ML disease prediction, wellness chatbot, progress tracking, PDF reports, and admin analytics.

Built with **Flask**, **MySQL**, **scikit-learn**, **Google Gemini AI**, **Chart.js**, and **bcrypt**.

---

## Quick Start (Windows)

### Prerequisites

| Tool | Version |
|------|---------|
| Python | 3.12+ |
| MySQL | 8.0+ |
| Google Gemini API Key | [Get free key](https://aistudio.google.com/apikey) |

### 1. Navigate to project folder

```powershell
cd "E:\Nexacomsystem\Industrial Trainning 2026-27\code\Project code\AyurvedicDietManagement"
```

### 2. Create virtual environment

```powershell
python -m venv venv
py -3.12 -m venv venv 
.\venv\Scripts\Activate
```

### 3. Install dependencies

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment

```powershell
copy .env.example .env
```

Edit `.env`:

```env
DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/ayurvedic_diet_db
SECRET_KEY=your-long-secret-key-at-least-32-characters
JWT_SECRET_KEY=your-jwt-secret-key-at-least-32-characters
GEMINI_API_KEY=your-gemini-api-key-from-google-ai-studio
GEMINI_MODEL=gemini-2.0-flash
```

> **Gemini API Key** is required for AI diet suggestions and AyurBot chatbot. Without it, the app uses offline fallback recommendations.

### 5. Create MySQL database

```sql
CREATE DATABASE IF NOT EXISTS ayurvedic_diet_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Import schema (optional — Flask auto-creates tables):

```powershell
mysql -u root -p ayurvedic_diet_db < database/schema.sql
```

### 6. Train ML disease prediction model

```powershell
python train_model.py
```

### 7. Run the application

```powershell
python app.py
```

Open: **http://localhost:5000**

### 8. Default login credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | `admin@ayurveda.com` | `Admin@123` |
| User | `user@ayurveda.com` | `User@123` |

### 9. Run tests

```powershell
$env:FLASK_ENV="testing"
pytest tests/ -v
```

---

## How to Use

### Step 1 — Register or Login
- Open http://localhost:5000
- Login with demo credentials or register a new account

### Step 2 — Complete Dosha Assessment
- Go to **Dosha Test** in the sidebar
- Answer 10 questions about your body type, digestion, sleep, etc.
- View your Vata / Pitta / Kapha percentages

### Step 3 — Get AI Diet Plan (Gemini)
- Go to **Diet Plan**
- Select your dosha and meal type (breakfast/lunch/dinner/snack)
- Click **Get AI Recommendation** — Gemini AI generates personalized Ayurvedic meal plan
- Click **Full Day Plan** for all meals at once

### Step 4 — Health Check (ML)
- Go to **Health Check**
- Select symptoms (fever, cough, fatigue, etc.)
- ML model predicts possible conditions with confidence scores

### Step 5 — Chat with AyurBot
- Go to **AyurBot**
- Ask questions about Ayurveda, herbs, diet, dosha balance
- Powered by Google Gemini AI

### Step 6 — Track Progress
- Go to **Progress**
- Log daily weight, energy, sleep, water intake, mood

### Step 7 — Download PDF Report
- From **Dashboard**, click **Download Health Report**
- Includes dosha results, diet plans, and progress data

---

## Gemini AI Setup (Detailed)

1. Visit [Google AI Studio](https://aistudio.google.com/apikey)
2. Sign in with your Google account
3. Click **Create API Key**
4. Copy the key into `.env`:
   ```
   GEMINI_API_KEY=AIzaSy...your-key-here
   ```
5. Restart the Flask app
6. Diet recommendations and chatbot will show **"Gemini AI"** badge when active

**What Gemini powers:**
- Personalized meal plans based on dosha, age, weight, allergies
- Full-day diet schedules
- AyurBot conversational health assistant
- Ayurvedic tips and recipe suggestions

**Offline fallback:** If Gemini is unavailable, the app uses built-in Ayurvedic food databases per dosha.

---

## Project Structure

```
AyurvedicDietManagement/
├── app.py                  # Flask application factory
├── wsgi.py                 # Production entry point
├── config.py               # Configuration
├── train_model.py          # ML model training
├── requirements.txt
├── ai/
│   ├── dosha_analyzer.py       # Vata/Pitta/Kapha scoring
│   ├── diet_engine.py          # Gemini diet integration
│   └── disease_predictor.py    # Random Forest ML
├── services/
│   ├── gemini_service.py       # Google Gemini API
│   └── pdf_service.py          # ReportLab PDF reports
├── routes/                 # REST API blueprints
├── models/                 # SQLAlchemy ORM
├── database/schema.sql     # MySQL DDL
├── templates/              # Bootstrap 5 UI
├── static/                 # CSS, JS, Chart.js
└── tests/                  # pytest suite
```

---

## Features

| Feature | Technology |
|---------|-----------|
| Authentication | JWT + bcrypt |
| Dosha Assessment | 10-question Ayurvedic quiz |
| Diet Recommendations | **Google Gemini AI** |
| Disease Prediction | scikit-learn Random Forest |
| AI Chatbot | **Google Gemini AI** (AyurBot) |
| Progress Tracking | MySQL + Chart.js |
| PDF Reports | ReportLab |
| Admin Panel | User & analytics dashboard |
| UI Theme | Green Ayurvedic Material Design |

---

## API Documentation

Base URL: `http://localhost:5000/api`

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Register user |
| POST | `/auth/login` | Login, returns JWT |
| GET/PUT | `/auth/me` | Profile |

### Dosha
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/dosha/questions` | Get assessment questions |
| POST | `/dosha/assess` | Submit answers, get dosha scores |
| GET | `/dosha/history` | Past assessments |

### Diet (Gemini AI)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/diet/recommend` | Single meal AI recommendation |
| POST | `/diet/full-day` | Full day meal plan |
| GET | `/diet/history` | Past diet plans |

### Disease ML
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/disease/symptoms` | Available symptoms |
| POST | `/disease/predict` | ML prediction |

### Chatbot (Gemini AI)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/chatbot/message` | Send message to AyurBot |
| GET | `/chatbot/history` | Chat history |

### Progress & Reports
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/progress/log` | Log daily progress |
| GET | `/progress/logs` | Progress history |
| GET | `/reports/health/pdf` | Generate PDF report |

### Admin
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/admin/stats` | Dashboard analytics |
| GET | `/admin/users` | User list |

---

## Docker Deployment

```powershell
# Set Gemini key in environment
$env:GEMINI_API_KEY="your-key"
docker-compose up --build
```

App: http://localhost:5001 | MySQL: port 3308

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| MySQL connection error | Check `DATABASE_URL` in `.env` |
| Gemini not working | Verify `GEMINI_API_KEY` in `.env`, restart app |
| Offline diet plans | Normal without API key — configure Gemini for AI plans |
| bcrypt error on Windows | `pip install bcrypt --upgrade` |
| Tests fail | Run with `$env:FLASK_ENV="testing"` |

---

## Disclaimer

This application is for **educational and wellness guidance** purposes only. It does not replace professional medical advice. Always consult a qualified Ayurvedic practitioner or physician for health decisions.

---

## License

Educational Project — Nexacomsystem Industrial Training 2026-27.
