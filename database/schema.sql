-- Ayurvedic Diet Management System - PostgreSQL Schema

-- Create ENUM types
CREATE TYPE user_role AS ENUM ('admin', 'user', 'nutritionist');
CREATE TYPE gender_type AS ENUM ('male', 'female', 'other');
CREATE TYPE meal_type AS ENUM ('breakfast', 'lunch', 'dinner', 'snack');
CREATE TYPE risk_level AS ENUM ('low', 'medium', 'high');
CREATE TYPE chat_role AS ENUM ('user', 'assistant');

-- Users Table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(150) NOT NULL,
    role user_role NOT NULL DEFAULT 'user',
    age INTEGER,
    gender gender_type,
    height_cm REAL,
    weight_kg REAL,
    blood_group VARCHAR(5),
    phone VARCHAR(20),
    primary_dosha VARCHAR(20),
    health_goal VARCHAR(100),
    medical_conditions TEXT,
    allergies TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Dosha Assessments
CREATE TABLE IF NOT EXISTS dosha_assessments (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    vata_score REAL DEFAULT 0,
    pitta_score REAL DEFAULT 0,
    kapha_score REAL DEFAULT 0,
    dominant_dosha VARCHAR(20) NOT NULL,
    secondary_dosha VARCHAR(20),
    answers_json JSONB,
    recommendations TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Diet Plans
CREATE TABLE IF NOT EXISTS diet_plans (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    dosha VARCHAR(20) NOT NULL,
    meal_type meal_type NOT NULL,
    foods_json JSONB,
    avoid_foods JSONB,
    gemini_response TEXT,
    calories_estimate INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Disease Predictions
CREATE TABLE IF NOT EXISTS disease_predictions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    symptoms_json JSONB NOT NULL,
    predicted_disease VARCHAR(150) NOT NULL,
    confidence REAL NOT NULL,
    top_predictions JSONB,
    risk_level risk_level DEFAULT 'low',
    precautions TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Progress Logs
CREATE TABLE IF NOT EXISTS progress_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    weight_kg REAL,
    bmi REAL,
    energy_level INTEGER,
    sleep_hours REAL,
    water_intake_ml INTEGER,
    mood VARCHAR(30),
    notes TEXT,
    logged_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Chat Messages
CREATE TABLE IF NOT EXISTS chat_messages (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    role chat_role NOT NULL,
    message TEXT NOT NULL,
    context VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Reports
CREATE TABLE IF NOT EXISTS reports (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    report_type VARCHAR(30) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    generated_by INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Audit Logs
CREATE TABLE IF NOT EXISTS audit_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER,
    action VARCHAR(100) NOT NULL,
    resource VARCHAR(100),
    details JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- Food Database
CREATE TABLE IF NOT EXISTS food_database (
    id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    category VARCHAR(50),
    dosha_effect VARCHAR(20),
    benefits TEXT,
    calories_per_100g INTEGER,
    is_active BOOLEAN DEFAULT TRUE
);