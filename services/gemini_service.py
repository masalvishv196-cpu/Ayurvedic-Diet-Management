"""Google Gemini AI service for diet, dashboard insights, and chatbot."""

import json
import logging
import re
from typing import Callable, Optional

from google import genai

from config import Config


logger = logging.getLogger("ayurvedic_diet")


class GeminiService:

    def __init__(self):
        self._configured = False
        self._client = None

        api_key = (Config.GEMINI_API_KEY or "").strip()

        if api_key and api_key != "test-key":
            try:
                self._client = genai.Client(api_key=api_key)
                self._configured = True
                logger.info("Gemini client configured successfully.")
            except Exception as e:
                logger.error(
                    "Failed to initialize Gemini client: %s",
                    e
                )
                self._configured = False
        else:
            logger.warning(
                "Gemini API key is missing or invalid."
            )

    @property
    def is_available(self) -> bool:
        return self._configured

    # ============================================================
    # GEMINI GENERATION
    # ============================================================

    def _generate(
        self,
        prompt: str,
        fallback_fn: Optional[Callable[[], str]] = None
    ) -> str:

        if not self._configured or self._client is None:
            return (
                fallback_fn()
                if fallback_fn
                else self._generic_fallback_text()
            )

        try:
            response = self._client.models.generate_content(
                model=Config.GEMINI_MODEL,
                contents=prompt,
            )

            text = (response.text or "").strip()

            if not text:
                raise ValueError(
                    "Empty response from Gemini"
                )

            return text

        except Exception as e:
            logger.error(
                "Gemini API error: %s",
                e
            )

            return (
                fallback_fn()
                if fallback_fn
                else self._generic_fallback_text()
            )

    # ============================================================
    # DIET RECOMMENDATION
    # ============================================================

    def get_diet_recommendation(
        self,
        user_profile: dict,
        dosha: str,
        meal_type: str,
        secondary_dosha: Optional[str] = None
    ) -> dict:

        dosha_line = f"- Primary Dosha: {dosha}"

        if secondary_dosha and secondary_dosha != dosha:
            dosha_line += (
                f"\n- Secondary Dosha: {secondary_dosha}"
            )

        prompt = f"""
You are an expert Ayurvedic nutrition assistant.

Create a personalized {meal_type} diet recommendation based
strictly on the user's Dosha Test result.

User Profile:

Name: {user_profile.get("full_name", "User")}
Age: {user_profile.get("age", "N/A")}
Gender: {user_profile.get("gender", "N/A")}
Weight: {user_profile.get("weight_kg", "N/A")} kg
Height: {user_profile.get("height_cm", "N/A")} cm

{dosha_line}

Health Goal:
{user_profile.get("health_goal", "General wellness")}

Medical Conditions:
{user_profile.get("medical_conditions", "None")}

Allergies:
{user_profile.get("allergies", "None")}

Return JSON only in this format:

{{
    "meal_type": "{meal_type}",
    "dosha": "{dosha}",
    "recommended_foods": [
        "food1",
        "food2",
        "food3"
    ],
    "avoid_foods": [
        "food1",
        "food2"
    ],
    "recipe_suggestion": "brief recipe",
    "ayurvedic_tips": [
        "tip1",
        "tip2"
    ],
    "calories_estimate": 400,
    "hydration": "water or herbal tea suggestion"
}}
"""

        raw = self._generate(
            prompt,
            fallback_fn=lambda: self._offline_diet_json(
                dosha,
                meal_type
            )
        )

        return self._parse_diet_json(
            raw,
            dosha,
            meal_type
        )

    def _parse_diet_json(
        self,
        raw: str,
        dosha: str,
        meal_type: str
    ) -> dict:

        try:
            data = json.loads(
                self._strip_code_fence(raw)
            )

            if not isinstance(data, dict):
                raise ValueError(
                    "Gemini response is not a JSON object"
                )

            data.setdefault(
                "meal_type",
                meal_type
            )

            data.setdefault(
                "dosha",
                dosha
            )

            data.setdefault(
                "recommended_foods",
                self._default_foods(
                    dosha,
                    meal_type
                )
            )

            data.setdefault(
                "avoid_foods",
                self._avoid_foods(dosha)
            )

            data.setdefault(
                "recipe_suggestion",
                self._offline_recipe(
                    dosha,
                    meal_type
                )
            )

            data.setdefault(
                "ayurvedic_tips",
                [
                    "Eat mindfully",
                    "Prefer warm and freshly cooked meals"
                ]
            )

            data.setdefault(
                "calories_estimate",
                400
            )

            data.setdefault(
                "hydration",
                self._offline_hydration(dosha)
            )

            data.setdefault(
                "source",
                "gemini"
            )

            return data

        except (
            json.JSONDecodeError,
            ValueError,
            TypeError
        ) as e:

            logger.warning(
                "Invalid diet JSON received: %s",
                e
            )

            return {
                "meal_type": meal_type,
                "dosha": dosha,
                "recommended_foods":
                    self._default_foods(
                        dosha,
                        meal_type
                    ),
                "avoid_foods":
                    self._avoid_foods(dosha),
                "recipe_suggestion":
                    raw[:500],
                "ayurvedic_tips": [
                    "Eat mindfully",
                    "Prefer warm and freshly cooked meals"
                ],
                "calories_estimate": 400,
                "hydration":
                    self._offline_hydration(dosha),
                "source": "fallback"
            }

    def _offline_diet_json(
        self,
        dosha: str,
        meal_type: str
    ) -> str:

        return json.dumps(
            {
                "meal_type": meal_type,
                "dosha": dosha,
                "recommended_foods":
                    self._default_foods(
                        dosha,
                        meal_type
                    ),
                "avoid_foods":
                    self._avoid_foods(dosha),
                "recipe_suggestion":
                    self._offline_recipe(
                        dosha,
                        meal_type
                    ),
                "ayurvedic_tips": [
                    "Eat at regular times",
                    "Chew food thoroughly",
                    "Prefer warm and freshly cooked meals"
                ],
                "calories_estimate": 400,
                "hydration":
                    self._offline_hydration(dosha),
                "source": "offline_fallback"
            },
            ensure_ascii=False
        )

    # ============================================================
    # DASHBOARD INSIGHT
    # ============================================================

    def get_dashboard_insight(
        self,
        user_profile: dict,
        dosha: str,
        bmi: float,
        bmi_category: str,
        weight_trend: dict,
        energy_trend: dict,
        diet_count: int
    ) -> dict:

        weight_values = [
            v
            for v in (weight_trend or {}).get(
                "values",
                []
            )
            if v is not None
        ]

        energy_values = [
            v
            for v in (energy_trend or {}).get(
                "values",
                []
            )
            if v is not None
        ]

        weight_change = (
            round(
                float(weight_values[-1])
                - float(weight_values[0]),
                1
            )
            if len(weight_values) >= 2
            else None
        )

        avg_energy = (
            round(
                sum(
                    float(v)
                    for v in energy_values
                )
                / len(energy_values),
                1
            )
            if energy_values
            else None
        )

        prompt = f"""
You are an expert Ayurvedic wellness coach.

Create a short personalized wellness insight.

User Profile:

Name:
{user_profile.get("full_name", "User")}

Primary Dosha:
{dosha or "Not assessed yet"}

BMI:
{bmi if bmi is not None else "N/A"}

BMI Category:
{bmi_category or "Unknown"}

Health Goal:
{user_profile.get(
    "health_goal",
    "General wellness"
)}

Weight Change:
{
    weight_change
    if weight_change is not None
    else "No data"
} kg

Average Energy:
{
    avg_energy
    if avg_energy is not None
    else "No data"
} / 10

Diet Plans Generated:
{diet_count}

Return JSON only:

{{
    "headline": "short headline",
    "insight": "2-3 sentences",
    "focus_area": "Nutrition",
    "action": "one practical action"
}}
"""

        raw = self._generate(
            prompt,
            fallback_fn=lambda:
                self._offline_insight_json(dosha)
        )

        return self._parse_insight_json(
            raw,
            dosha
        )

    def _offline_insight_json(
        self,
        dosha: str
    ) -> str:

        dosha_name = dosha or "your"

        return json.dumps(
            {
                "headline":
                    "Keep your wellness routine consistent",

                "insight":
                    f"For {dosha_name} dosha, prefer warm "
                    "and freshly prepared foods and maintain "
                    "a regular sleep schedule. Small healthy "
                    "habits followed consistently can support "
                    "overall wellness.",

                "focus_area":
                    "Routine",

                "action":
                    "Track your meals, water intake, "
                    "and energy level today.",

                "source":
                    "offline_fallback"
            }
        )

    def _parse_insight_json(
        self,
        raw: str,
        dosha: str
    ) -> dict:

        try:

            data = json.loads(
                self._strip_code_fence(raw)
            )

            if not isinstance(data, dict):
                raise ValueError(
                    "Gemini response is not a JSON object"
                )

            data.setdefault(
                "headline",
                "Wellness Insight"
            )

            data.setdefault(
                "insight",
                ""
            )

            data.setdefault(
                "focus_area",
                "Nutrition"
            )

            data.setdefault(
                "action",
                ""
            )

            data.setdefault(
                "source",
                "gemini"
            )

            return data

        except (
            json.JSONDecodeError,
            ValueError,
            TypeError
        ) as e:

            logger.warning(
                "Invalid insight JSON: %s",
                e
            )

            return json.loads(
                self._offline_insight_json(dosha)
            )

    # ============================================================
    # CHATBOT
    # ============================================================

    def chat(
        self,
        message: str,
        user_context: dict,
        history: Optional[list] = None
    ) -> str:

        history_text = ""

        if history:

            for h in history[-6:]:

                role = h.get(
                    "role",
                    "user"
                )

                msg = h.get(
                    "message",
                    ""
                )

                history_text += (
                    f"{role}: {msg}\n"
                )

        prompt = f"""
You are AyurBot, a friendly Ayurvedic health assistant.

IMPORTANT LANGUAGE RULES:

1. Detect the language of the user's current question.

2. If the user asks in Marathi,
   reply ONLY in simple Marathi.

3. If the user asks in English,
   reply ONLY in simple English.

4. Do NOT mix Marathi and English.

5. If the user writes Marathi using English letters,
   understand it and reply in Marathi script.

6. Always use natural and easy language.

7. Reply in 2-4 sentences.

8. Do not use JSON.

9. Do not use markdown.

10. Do not use bullet points.

11. Never diagnose diseases.

12. For serious symptoms, recommend consulting
    a qualified doctor.

USER CONTEXT:

Dosha:
{user_context.get(
    "primary_dosha",
    "Unknown"
)}

Age:
{user_context.get(
    "age",
    "N/A"
)}

Health Goal:
{user_context.get(
    "health_goal",
    "Wellness"
)}

RECENT CONVERSATION:

{history_text}

CURRENT USER QUESTION:

{message}

Remember:

Reply in EXACTLY the same language as the
current user's question.
"""

        raw = self._generate(
            prompt,
            fallback_fn=lambda:
                self._offline_chat_text(
                    message,
                    user_context
                )
        )

        return self._as_natural_text(
            raw,
            user_context,
            message
        )

    # ============================================================
    # OFFLINE CHATBOT
    # ============================================================

    def _offline_chat_text(
        self,
        message: str,
        user_context: dict
    ) -> str:

        msg = (message or "").lower()

        asked_dosha = None

        for d in (
            "vata",
            "pitta",
            "kapha"
        ):

            if d in msg:
                asked_dosha = d.capitalize()
                break

        dosha = (
            asked_dosha
            or user_context.get(
                "primary_dosha"
            )
            or "Vata"
        )

        # Detect Marathi script
        marathi_chars = re.search(
            r"[\u0900-\u097F]",
            message or ""
        )

        is_marathi = bool(
            marathi_chars
        )

        # ========================================================
        # MARATHI
        # ========================================================

        if is_marathi:

            if any(
                k in message
                for k in (
                    "खाण",
                    "अन्न",
                    "आहार",
                    "जेवण",
                    "पदार्थ",
                    "रेसिपी"
                )
            ):

                if dosha == "Vata":

                    return (
                        "वात दोषासाठी गरम आणि ताजे "
                        "शिजवलेले अन्न खाणे फायदेशीर "
                        "ठरू शकते. साजूक तूप, तीळ "
                        "आणि मुगाची खिचडी यांचा "
                        "आहारात समावेश करू शकता. "
                        "थंड आणि खूप कोरडे पदार्थ "
                        "टाळण्याचा प्रयत्न करा."
                    )

                if dosha == "Pitta":

                    return (
                        "पित्त दोषासाठी हलके आणि "
                        "थंडावा देणारे पदार्थ घेणे "
                        "फायदेशीर ठरू शकते. हिरव्या "
                        "पालेभाज्या, गोड फळे आणि "
                        "नारळाचे पाणी घेऊ शकता. "
                        "खूप तिखट आणि तेलकट पदार्थ "
                        "टाळण्याचा प्रयत्न करा."
                    )

                if dosha == "Kapha":

                    return (
                        "कफ दोषासाठी हलके आणि गरम "
                        "अन्न घेणे फायदेशीर ठरू शकते. "
                        "जव, डाळी आणि मसालेदार "
                        "भाज्यांचा आहारात समावेश "
                        "करू शकता. जास्त गोड, "
                        "तळलेले आणि जड पदार्थ टाळा."
                    )

            if any(
                k in message
                for k in (
                    "झोप",
                    "थकवा",
                    "ऊर्जा"
                )
            ):

                return (
                    "नियमित झोपेची वेळ ठेवणे आणि "
                    "रात्री मोबाईलचा वापर कमी "
                    "करणे फायदेशीर ठरू शकते. "
                    "झोपण्यापूर्वी कोमट, कॅफीन "
                    "नसलेले पेय घेऊ शकता. समस्या "
                    "सतत राहिल्यास डॉक्टरांचा "
                    "सल्ला घ्या."
                )

            if any(
                k in message
                for k in (
                    "ताण",
                    "चिंता",
                    "काळजी"
                )
            ):

                return (
                    "ताण कमी करण्यासाठी नियमित "
                    "दिनचर्या, हलका व्यायाम आणि "
                    "काही मिनिटे दीर्घ श्वसन "
                    "करण्याचा प्रयत्न करा. "
                    "पुरेशी झोप आणि नियमित आहारही "
                    "उपयुक्त ठरू शकतो."
                )

            if any(
                k in message
                for k in (
                    "पाणी",
                    "हायड्रेशन",
                    "प्यावे"
                )
            ):

                return (
                    "दिवसभर पुरेसे पाणी पिणे "
                    "महत्त्वाचे आहे. तुमच्या "
                    "शरीराच्या गरजेनुसार सामान्य "
                    "किंवा कोमट पाणी घ्या. "
                    "खूप थंड पेये कमी करण्याचा "
                    "प्रयत्न करा."
                )

            if any(
                k in message
                for k in (
                    "व्यायाम",
                    "योग",
                    "वर्कआउट"
                )
            ):

                return (
                    "नियमित चालणे, योग किंवा हलका "
                    "व्यायाम आरोग्यासाठी फायदेशीर "
                    "ठरू शकतो. व्यायामाची तीव्रता "
                    "तुमच्या शरीराच्या क्षमतेनुसार "
                    "ठेवा."
                )

            return (
                f"नमस्कार! {dosha} दोषासाठी नियमित "
                "दिनचर्या आणि ताजे, योग्य आहार "
                "घेणे महत्त्वाचे आहे. तुमचा "
                "प्रश्न अधिक स्पष्टपणे विचारा, "
                "मी आयुर्वेदिक मार्गदर्शन देण्याचा "
                "प्रयत्न करेन."
            )

        # ========================================================
        # ENGLISH
        # ========================================================

        if any(
            k in msg
            for k in (
                "eat",
                "food",
                "diet",
                "meal",
                "recipe"
            )
        ):

            if dosha == "Vata":

                return (
                    "For Vata dosha, warm and freshly "
                    "cooked foods are generally "
                    "beneficial. Include foods like "
                    "ghee, sesame, and moong dal "
                    "khichdi. Try to avoid very cold "
                    "and dry foods."
                )

            if dosha == "Pitta":

                return (
                    "For Pitta dosha, light and cooling "
                    "foods are generally helpful. "
                    "Include leafy greens, sweet fruits, "
                    "and coconut water. Try to avoid "
                    "very spicy and oily foods."
                )

            if dosha == "Kapha":

                return (
                    "For Kapha dosha, light and warm "
                    "foods are generally helpful. "
                    "Include barley, lentils, and "
                    "lightly spiced vegetables. "
                    "Try to avoid heavy, fried, "
                    "and very sweet foods."
                )

        if any(
            k in msg
            for k in (
                "sleep",
                "tired",
                "energy",
                "fatigue"
            )
        ):

            return (
                "A regular sleep schedule and reducing "
                "screen time before bed can be helpful. "
                "A warm, non-caffeinated drink before "
                "sleep may also support relaxation. "
                "If the problem continues, consider "
                "talking to a doctor."
            )

        if any(
            k in msg
            for k in (
                "stress",
                "anxiety",
                "worry"
            )
        ):

            return (
                "A regular routine, gentle exercise, "
                "and a few minutes of slow breathing "
                "can help manage stress. Good sleep "
                "and regular meals are also important."
            )

        if any(
            k in msg
            for k in (
                "water",
                "hydration",
                "drink"
            )
        ):

            return (
                "Staying hydrated throughout the day "
                "is important. Drink enough normal or "
                "warm water according to your body's "
                "needs. Try to reduce very cold drinks."
            )

        if any(
            k in msg
            for k in (
                "exercise",
                "yoga",
                "workout"
            )
        ):

            return (
                "Regular walking, yoga, or moderate "
                "exercise can support overall wellness. "
                "Choose an activity and intensity that "
                "suits your body and fitness level."
            )

        return (
            f"Namaste! For {dosha} dosha, maintaining "
            "a regular routine and eating fresh, "
            "suitable foods can support wellness. "
            "Please ask your Ayurvedic question and "
            "I will try to help."
        )

    # ============================================================
    # CLEAN CHAT RESPONSE
    # ============================================================

    def _as_natural_text(
        self,
        raw: str,
        user_context: dict,
        user_message: str = ""
    ) -> str:

        text = self._strip_code_fence(
            raw
        ).strip()

        if (
            text.startswith("{")
            and text.endswith("}")
        ):

            try:

                data = json.loads(text)

                if isinstance(data, dict):

                    for key in (
                        "reply",
                        "message",
                        "response",
                        "answer",
                        "text"
                    ):

                        value = data.get(key)

                        if (
                            isinstance(value, str)
                            and value.strip()
                        ):

                            text = value.strip()
                            break

                    else:

                        if (
                            "recommended_foods"
                            in data
                            or "avoid_foods"
                            in data
                        ):

                            foods = ", ".join(
                                data.get(
                                    "recommended_foods",
                                    []
                                )[:4]
                            )

                            tips = data.get(
                                "ayurvedic_tips",
                                []
                            )

                            tip = (
                                tips[0]
                                if tips
                                else ""
                            )

                            text = (
                                "For your dosha, favor "
                                f"foods like {foods}. "
                                f"{tip}"
                            ).strip()

                        else:

                            text = (
                                self._offline_chat_text(
                                    user_message,
                                    user_context
                                )
                            )

            except (
                json.JSONDecodeError,
                TypeError,
                ValueError
            ):

                pass

        # Remove markdown bullets
        text = re.sub(
            r"^[\*\-\u2022]\s*",
            "",
            text,
            flags=re.MULTILINE
        )

        # Remove markdown bold/italic markers
        text = text.replace(
            "**",
            ""
        )

        text = text.replace(
            "__",
            ""
        )

        return text.strip()

    # ============================================================
    # CODE FENCE CLEANER
    # ============================================================

    @staticmethod
    def _strip_code_fence(
        raw: str
    ) -> str:

        clean = (
            raw or ""
        ).strip()

        if clean.startswith("```"):

            clean = re.sub(
                r"^```(?:json)?\s*",
                "",
                clean,
                flags=re.IGNORECASE
            )

            clean = re.sub(
                r"\s*```$",
                "",
                clean
            )

        return clean.strip()

    # ============================================================
    # GENERIC FALLBACK
    # ============================================================

    @staticmethod
    def _generic_fallback_text() -> str:

        return (
            "Hello! The AI service is currently "
            "unavailable. Please try again later."
        )

    # ============================================================
    # OFFLINE RECIPES
    # ============================================================

    @staticmethod
    def _offline_recipe(
        dosha: str,
        meal_type: str
    ) -> str:

        recipes = {

            "Vata":
                "Prepare warm moong dal khichdi "
                "using rice, moong dal, ghee, "
                "cumin, and turmeric.",

            "Pitta":
                "Prepare a light meal using "
                "basmati rice, moong dal, "
                "coriander, and a small amount "
                "of coconut.",

            "Kapha":
                "Prepare a light soup using "
                "barley, vegetables, ginger, "
                "and a small amount of black pepper."
        }

        return recipes.get(
            dosha,
            recipes["Vata"]
        )

    # ============================================================
    # OFFLINE HYDRATION
    # ============================================================

    @staticmethod
    def _offline_hydration(
        dosha: str
    ) -> str:

        hydration = {

            "Vata":
                "Warm cumin and ginger water",

            "Pitta":
                "Room-temperature water "
                "or coconut water",

            "Kapha":
                "Warm water with ginger"
        }

        return hydration.get(
            dosha,
            "Warm water"
        )

    # ============================================================
    # DEFAULT FOODS
    # ============================================================

    @staticmethod
    def _default_foods(
        dosha: str,
        meal_type: str
    ) -> list:

        foods = {

            "Vata": {

                "breakfast": [
                    "Oatmeal",
                    "Ghee",
                    "Dates",
                    "Cooked apple"
                ],

                "lunch": [
                    "Moong dal khichdi",
                    "Moong dal",
                    "Root vegetables",
                    "Rice with ghee"
                ],

                "dinner": [
                    "Vegetable soup",
                    "Rice porridge",
                    "Steamed spinach"
                ],

                "snack": [
                    "Soaked almonds",
                    "Dates",
                    "Warm herbal tea"
                ]
            },

            "Pitta": {

                "breakfast": [
                    "Light porridge",
                    "Sweet fruits",
                    "Coconut water"
                ],

                "lunch": [
                    "Basmati rice",
                    "Leafy vegetables",
                    "Cucumber raita"
                ],

                "dinner": [
                    "Steamed vegetables",
                    "Moong dal",
                    "Coriander"
                ],

                "snack": [
                    "Sweet grapes",
                    "Melon",
                    "Mint tea"
                ]
            },

            "Kapha": {

                "breakfast": [
                    "Light millet porridge",
                    "Ginger tea",
                    "Apple"
                ],

                "lunch": [
                    "Barley",
                    "Lentil soup",
                    "Lightly spiced vegetables"
                ],

                "dinner": [
                    "Light soup",
                    "Steamed green vegetables",
                    "Small portion of whole grains"
                ],

                "snack": [
                    "Spiced tea",
                    "Sunflower seeds"
                ]
            }
        }

        dosha_foods = foods.get(
            dosha,
            foods["Vata"]
        )

        return dosha_foods.get(
            meal_type.lower(),
            [
                "Seasonal vegetables",
                "Whole grains"
            ]
        )

    # ============================================================
    # FOODS TO AVOID
    # ============================================================

    @staticmethod
    def _avoid_foods(
        dosha: str
    ) -> list:

        avoid = {

            "Vata": [
                "Cold drinks",
                "Very dry foods",
                "Raw salads",
                "Excessive caffeine"
            ],

            "Pitta": [
                "Very spicy foods",
                "Fermented foods",
                "Excessively sour foods",
                "Alcohol"
            ],

            "Kapha": [
                "Heavy dairy products",
                "Fried foods",
                "Excessive sweets",
                "Cold and heavy meals"
            ]
        }

        return avoid.get(
            dosha,
            []
        )