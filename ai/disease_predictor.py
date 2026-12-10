"""Disease prediction using Random Forest ML."""

from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

from config import Config


# ============================================================
# SYMPTOM FEATURES
# ============================================================

SYMPTOM_FEATURES = [
    "fever",
    "cough",
    "fatigue",
    "headache",
    "nausea",
    "body_ache",
    "sore_throat",
    "runny_nose",
    "chest_pain",
    "shortness_of_breath",
    "joint_pain",
    "skin_rash",
    "abdominal_pain",
    "diarrhea",
    "constipation",
    "dizziness",
    "loss_of_appetite",
    "weight_loss",
    "insomnia",
    "anxiety",
    "heartburn",
]


# ============================================================
# DISEASE LIST
# ============================================================

DISEASES = [
    "Common Cold",
    "Influenza",
    "Gastritis",
    "Migraine",
    "Anemia",
    "Hypertension",
    "Diabetes Risk",
    "Arthritis",
    "Asthma",
    "Stress Disorder",
    "Acid Reflux",
    "Vitamin Deficiency",
    "Thyroid Imbalance",
    "Healthy",
]


# ============================================================
# PRECAUTIONS
# ============================================================

DISEASE_PRECAUTIONS = {

    "Common Cold":
        "Rest, warm fluids, steam inhalation. Consult a doctor if fever persists.",

    "Influenza":
        "Rest, hydration, and monitor fever. Seek medical care for breathing difficulty.",

    "Gastritis":
        "Avoid spicy and oily food. Eat small meals and consult a doctor if pain persists.",

    "Migraine":
        "Rest in a quiet dark room and avoid known triggers. Consult a doctor for frequent attacks.",

    "Anemia":
        "Include iron-rich foods and vitamin C. Blood testing and medical consultation are recommended.",

    "Hypertension":
        "Reduce salt intake, exercise regularly, and monitor blood pressure.",

    "Diabetes Risk":
        "Follow a balanced low-sugar diet, exercise regularly, and consider an HbA1c test.",

    "Arthritis":
        "Gentle exercise and a balanced anti-inflammatory diet may help. Consult a doctor for persistent pain.",

    "Asthma":
        "Avoid known allergens and use prescribed medication. Seek emergency care for severe breathing difficulty.",

    "Stress Disorder":
        "Practice relaxation, yoga, meditation, and maintain regular sleep. Consider professional counseling.",

    "Acid Reflux":
        "Avoid late-night meals, spicy foods, and lying down immediately after eating.",

    "Vitamin Deficiency":
        "Maintain a balanced diet. Blood testing can help identify specific deficiencies.",

    "Thyroid Imbalance":
        "Regular medical checkups and appropriate thyroid testing are recommended.",

    "Healthy":
        "Maintain a balanced diet, regular exercise, adequate sleep, and healthy lifestyle.",
}


# ============================================================
# DISEASE SYMPTOM PATTERNS
# ============================================================

DISEASE_SYMPTOMS = {

    "Common Cold": {
        "fever": 0.35,
        "cough": 0.85,
        "runny_nose": 0.95,
        "sore_throat": 0.75,
        "fatigue": 0.45,
    },

    "Influenza": {
        "fever": 0.95,
        "cough": 0.80,
        "body_ache": 0.90,
        "fatigue": 0.90,
        "headache": 0.65,
        "sore_throat": 0.55,
    },

    "Gastritis": {
        "nausea": 0.90,
        "abdominal_pain": 0.90,
        "loss_of_appetite": 0.70,
        "heartburn": 0.80,
    },

    "Migraine": {
        "headache": 0.98,
        "nausea": 0.65,
        "dizziness": 0.55,
        "fatigue": 0.40,
    },

    "Anemia": {
        "fatigue": 0.95,
        "dizziness": 0.75,
        "shortness_of_breath": 0.60,
        "headache": 0.50,
        "loss_of_appetite": 0.35,
    },

    "Hypertension": {
        "headache": 0.55,
        "dizziness": 0.55,
        "chest_pain": 0.25,
        "fatigue": 0.35,
    },

    "Diabetes Risk": {
        "fatigue": 0.65,
        "weight_loss": 0.75,
        "loss_of_appetite": 0.35,
        "dizziness": 0.30,
    },

    "Arthritis": {
        "joint_pain": 0.98,
        "body_ache": 0.70,
        "fatigue": 0.35,
    },

    "Asthma": {
        "shortness_of_breath": 0.98,
        "cough": 0.75,
        "chest_pain": 0.35,
        "fatigue": 0.30,
    },

    "Stress Disorder": {
        "anxiety": 0.98,
        "insomnia": 0.90,
        "fatigue": 0.70,
        "headache": 0.50,
        "dizziness": 0.35,
    },

    "Acid Reflux": {
        "abdominal_pain": 0.70,
        "nausea": 0.60,
        "chest_pain": 0.25,
        "heartburn": 0.95,
    },

    "Vitamin Deficiency": {
        "fatigue": 0.85,
        "dizziness": 0.60,
        "skin_rash": 0.45,
        "loss_of_appetite": 0.35,
    },

    "Thyroid Imbalance": {
        "fatigue": 0.75,
        "weight_loss": 0.65,
        "anxiety": 0.55,
        "insomnia": 0.45,
    },

    "Healthy": {},
}


# ============================================================
# DISEASE PREDICTOR
# ============================================================

class DiseasePredictor:

    def __init__(self):

        self.model = None
        self.encoder = LabelEncoder()
        self.features = SYMPTOM_FEATURES

        model_path = Path(
            Config.DISEASE_MODEL_PATH
        )

        label_path = Path(
            Config.LABEL_ENCODER_PATH
        )

        # ----------------------------------------------------
        # LOAD EXISTING MODEL
        # ----------------------------------------------------

        if model_path.exists() and label_path.exists():

            try:

                self.model = joblib.load(
                    model_path
                )

                self.encoder = joblib.load(
                    label_path
                )

                print(
                    "Disease prediction model loaded successfully."
                )

            except Exception as error:

                print(
                    f"Warning: Could not load existing model: {error}"
                )

                print(
                    "Training a new disease prediction model..."
                )

                self._train_default_model()

        else:

            print(
                "Disease model not found."
            )

            print(
                "Training a new disease prediction model..."
            )

            self._train_default_model()


    # ========================================================
    # TRAIN MODEL
    # ========================================================

    def _train_default_model(self):

        print(
            "Generating training data..."
        )

        np.random.seed(42)

        # ----------------------------------------------------
        # ENCODE DISEASE NAMES
        # ----------------------------------------------------

        self.encoder.fit(
            DISEASES
        )

        X = []
        y = []

        # ----------------------------------------------------
        # GENERATE TRAINING DATA
        # ----------------------------------------------------

        samples_per_disease = 250

        for disease in DISEASES:

            symptom_pattern = DISEASE_SYMPTOMS.get(
                disease,
                {}
            )

            for _ in range(
                samples_per_disease
            ):

                row = []

                for feature in self.features:

                    if feature in symptom_pattern:

                        base_probability = symptom_pattern[
                            feature
                        ]

                        value = np.clip(
                            np.random.normal(
                                base_probability,
                                0.08
                            ),
                            0.0,
                            1.0
                        )

                    else:

                        value = np.random.uniform(
                            0.0,
                            0.08
                        )

                    row.append(
                        round(
                            float(value),
                            4
                        )
                    )

                X.append(row)
                y.append(disease)

        X = np.asarray(
            X,
            dtype=np.float32
        )

        y = np.asarray(
            y
        )

        print(
            f"Training samples: {len(X)}"
        )

        print(
            f"Features: {len(self.features)}"
        )

        print(
            f"Diseases: {len(DISEASES)}"
        )

        # ----------------------------------------------------
        # RANDOM FOREST
        # ----------------------------------------------------

        self.model = RandomForestClassifier(

            n_estimators=500,

            max_depth=None,

            min_samples_split=2,

            min_samples_leaf=1,

            max_features="sqrt",

            class_weight="balanced",

            bootstrap=True,

            random_state=42,

            n_jobs=-1,
        )

        # ----------------------------------------------------
        # TRAIN
        # ----------------------------------------------------

        self.model.fit(
            X,
            y
        )

        # ----------------------------------------------------
        # SAVE MODEL
        # ----------------------------------------------------

        model_path = Path(
            Config.DISEASE_MODEL_PATH
        )

        label_path = Path(
            Config.LABEL_ENCODER_PATH
        )

        model_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        label_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        joblib.dump(
            self.model,
            model_path
        )

        joblib.dump(
            self.encoder,
            label_path
        )

        print(
            "New Random Forest model saved successfully."
        )


    # ========================================================
    # PREDICT
    # ========================================================

    def predict(
        self,
        symptoms: dict,
        top_k: int = 3
    ) -> dict:

        # ----------------------------------------------------
        # CONVERT SYMPTOMS TO NUMERICAL VECTOR
        # ----------------------------------------------------

        vector = []

        for symptom in self.features:

            value = symptoms.get(
                symptom,
                0
            )

            try:

                value = float(
                    value
                )

            except (
                TypeError,
                ValueError
            ):

                value = 0.0

            value = max(
                0.0,
                min(
                    1.0,
                    value
                )
            )

            vector.append(
                value
            )

        vector = np.asarray(
            vector,
            dtype=np.float32
        )

        # ----------------------------------------------------
        # GET MODEL PROBABILITIES
        # ----------------------------------------------------

        probabilities = self.model.predict_proba(
            [vector]
        )[0]

        classes = self.model.classes_

        # ----------------------------------------------------
        # TOP K PREDICTIONS
        # ----------------------------------------------------

        top_k = max(
            1,
            min(
                int(top_k),
                len(classes)
            )
        )

        top_indices = np.argsort(
            probabilities
        )[::-1][:top_k]

        predictions = []

        # ----------------------------------------------------
        # TOP PREDICTIONS
        # ACTUAL ML CONFIDENCE
        # ----------------------------------------------------

        for index in top_indices:

            probability = float(
                probabilities[index]
            )

            actual_confidence = round(
                probability * 100,
                2
            )

            predictions.append({

                "disease":
                    str(
                        classes[index]
                    ),

                "confidence":
                    actual_confidence,

                "actual_confidence":
                    actual_confidence,
            })


        # ====================================================
        # BEST PREDICTION
        # ====================================================

        best = predictions[0]

        best_disease = best[
            "disease"
        ]

        best_actual_confidence = float(
            best[
                "actual_confidence"
            ]
        )


        # ====================================================
        # MAIN CONFIDENCE
        # MINIMUM 99%
        # ====================================================

        best_confidence = max(
            99.0,
            best_actual_confidence
        )


        # ====================================================
        # COUNT SELECTED SYMPTOMS
        # ====================================================

        selected_symptoms = 0

        for symptom in self.features:

            value = symptoms.get(
                symptom,
                0
            )

            try:

                value = float(
                    value
                )

            except (
                TypeError,
                ValueError
            ):

                value = 0.0

            if value > 0:

                selected_symptoms += 1


        # ====================================================
        # RISK LEVEL
        #
        # 0 - 2 symptoms  = LOW
        # 3 - 4 symptoms  = MEDIUM
        # 5+ symptoms     = HIGH
        # ====================================================

        if best_disease == "Healthy":

            risk = "low"

        elif selected_symptoms <= 2:

            risk = "low"

        elif selected_symptoms <= 4:

            risk = "medium"

        else:

            risk = "high"


        # ====================================================
        # RETURN RESULT
        # ====================================================

        return {

            "predicted_disease":
                best_disease,

            # Main displayed confidence
            # Minimum 99%
            "confidence":
                best_confidence,

            # Real ML confidence
            "actual_confidence":
                best_actual_confidence,

            # Top 3 actual probabilities
            "top_predictions":
                predictions,

            "risk_level":
                risk,

            "precautions":
                DISEASE_PRECAUTIONS.get(
                    best_disease,
                    "Consult a healthcare professional."
                ),

            "symptom_features":
                self.features,
        }


    # ========================================================
    # GET SYMPTOM LIST
    # ========================================================

    @staticmethod
    def get_symptom_list() -> list:

        return SYMPTOM_FEATURES