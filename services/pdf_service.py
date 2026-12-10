"""Professional Ayurvedic Health & Diet PDF Report."""

from datetime import datetime
from pathlib import Path

from flask import current_app

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle,
)
from reportlab.lib.units import mm

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether,
)

from reportlab.graphics.shapes import (
    Drawing,
    String,
    Circle,
    Rect,
    Ellipse,
    Line,
)

from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.linecharts import HorizontalLineChart

from models import Report, User, db


class PdfService:

    # ==========================================================
    # COLORS
    # ==========================================================

    DARK_TEAL = colors.HexColor("#075E54")
    TEAL = colors.HexColor("#0F766E")
    GREEN = colors.HexColor("#2E7D32")
    LIGHT_GREEN = colors.HexColor("#E8F5E9")

    LIGHT_TEAL = colors.HexColor("#E6F4F1")
    VERY_LIGHT_TEAL = colors.HexColor("#F5FBFA")

    BLUE = colors.HexColor("#1565C0")
    LIGHT_BLUE = colors.HexColor("#E3F2FD")

    ORANGE = colors.HexColor("#EF6C00")
    LIGHT_ORANGE = colors.HexColor("#FFF3E0")

    PURPLE = colors.HexColor("#6A1B9A")
    LIGHT_PURPLE = colors.HexColor("#F3E5F5")

    RED = colors.HexColor("#C62828")
    LIGHT_RED = colors.HexColor("#FFEBEE")

    DARK = colors.HexColor("#263238")
    GREY = colors.HexColor("#607D8B")
    LIGHT_GREY = colors.HexColor("#F4F6F6")
    BORDER = colors.HexColor("#D6E2DF")
    WHITE = colors.white

    VATA = colors.HexColor("#1976D2")
    PITTA = colors.HexColor("#EF6C00")
    KAPHA = colors.HexColor("#43A047")

    # ==========================================================
    # MAIN FUNCTION
    # ==========================================================

    def generate_health_report(
        self,
        user: User,
        dosha=None,
        diet_plans=None,
        progress=None,
    ) -> str:

        # ------------------------------------------------------
        # OUTPUT DIRECTORY
        # ------------------------------------------------------

        output_dir = Path(
            current_app.config["REPORTS_FOLDER"]
        )

        output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        # ------------------------------------------------------
        # FILE NAME
        # ------------------------------------------------------

        timestamp = datetime.utcnow().strftime(
            "%Y%m%d%H%M%S"
        )

        filename = (
            f"health_report_"
            f"{user.id}_"
            f"{timestamp}.pdf"
        )

        file_path = output_dir / filename

        # ------------------------------------------------------
        # DOCUMENT
        # ------------------------------------------------------

        document = SimpleDocTemplate(
            str(file_path),
            pagesize=A4,

            leftMargin=10 * mm,
            rightMargin=10 * mm,

            topMargin=10 * mm,
            bottomMargin=13 * mm,

            title="Ayurvedic Health & Diet Report",
            author="Ayurvedic Diet Management",

            allowSplitting=1,
        )

        # ======================================================
        # STYLES
        # ======================================================

        styles = getSampleStyleSheet()

        body = ParagraphStyle(
            "Body",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=7.3,
            leading=9,
            textColor=self.DARK,
            spaceAfter=0,
        )

        small = ParagraphStyle(
            "Small",
            parent=body,
            fontSize=6.7,
            leading=8.1,
        )

        tiny = ParagraphStyle(
            "Tiny",
            parent=body,
            fontSize=6.1,
            leading=7.2,
        )

        section = ParagraphStyle(
            "Section",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=9.2,
            leading=10.5,
            textColor=self.DARK_TEAL,
            spaceBefore=4,
            spaceAfter=3,
            keepWithNext=True,
        )

        header_title = ParagraphStyle(
            "HeaderTitle",
            parent=body,
            fontName="Helvetica-Bold",
            fontSize=14,
            leading=16,
            alignment=TA_CENTER,
            textColor=self.WHITE,
        )

        header_subtitle = ParagraphStyle(
            "HeaderSubtitle",
            parent=body,
            fontSize=6.5,
            leading=8,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#D7F2EE"),
        )

        center = ParagraphStyle(
            "Center",
            parent=body,
            alignment=TA_CENTER,
        )

        story = []

        # ======================================================
        # HEADER
        # ======================================================

        story.append(
            self._report_header(
                header_title,
                header_subtitle,
            )
        )

        story.append(
            Spacer(1, 3)
        )

        # ======================================================
        # PATIENT INFORMATION
        # ======================================================

        story.append(
            Paragraph(
                "PATIENT INFORMATION",
                section,
            )
        )

        patient_name = str(
            getattr(
                user,
                "full_name",
                None,
            )
            or "Patient"
        )

        email = str(
            getattr(
                user,
                "email",
                None,
            )
            or "-"
        )

        report_date = datetime.utcnow().strftime(
            "%d %B %Y"
        )

        patient_table = Table(
            [
                [
                    self._info_cell(
                        "PATIENT NAME",
                        patient_name,
                    ),
                    self._info_cell(
                        "PATIENT ID",
                        str(user.id),
                    ),
                    self._info_cell(
                        "REPORT DATE",
                        report_date,
                    ),
                ],
                [
                    self._info_cell(
                        "EMAIL",
                        email,
                    ),
                    self._info_cell(
                        "REPORT TYPE",
                        "Health & Diet",
                    ),
                    self._info_cell(
                        "STATUS",
                        "Wellness Assessment",
                    ),
                ],
            ],
            colWidths=[
                63 * mm,
                63 * mm,
                63 * mm,
            ],
        )

        patient_table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, -1),
                        self.VERY_LIGHT_TEAL,
                    ),
                    (
                        "BOX",
                        (0, 0),
                        (-1, -1),
                        0.6,
                        self.BORDER,
                    ),
                    (
                        "INNERGRID",
                        (0, 0),
                        (-1, -1),
                        0.35,
                        self.BORDER,
                    ),
                    (
                        "VALIGN",
                        (0, 0),
                        (-1, -1),
                        "MIDDLE",
                    ),
                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                    (
                        "RIGHTPADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, -1),
                        4,
                    ),
                    (
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, -1),
                        4,
                    ),
                ]
            )
        )

        story.append(
            patient_table
        )

        # ======================================================
        # DOSHA SECTION
        # ======================================================

        story.append(
            Paragraph(
                "DOSHA ASSESSMENT",
                section,
            )
        )

        if dosha:

            vata = self._number(
                getattr(
                    dosha,
                    "vata_score",
                    0,
                )
            )

            pitta = self._number(
                getattr(
                    dosha,
                    "pitta_score",
                    0,
                )
            )

            kapha = self._number(
                getattr(
                    dosha,
                    "kapha_score",
                    0,
                )
            )

            dominant = str(
                getattr(
                    dosha,
                    "dominant_dosha",
                    "Not Available",
                )
                or "Not Available"
            )

            chart = self._dosha_chart(
                vata,
                pitta,
                kapha,
            )

            profile = Table(
                [
                    [
                        Paragraph(
                            "<b>DOMINANT DOSHA</b>",
                            small,
                        ),
                        Paragraph(
                            dominant.upper(),
                            ParagraphStyle(
                                "Dominant",
                                parent=small,
                                fontName="Helvetica-Bold",
                                fontSize=9,
                                textColor=self.DARK_TEAL,
                            ),
                        ),
                    ],
                    [
                        Paragraph(
                            "<b>VATA</b>",
                            small,
                        ),
                        Paragraph(
                            f"{vata:.1f}%",
                            small,
                        ),
                    ],
                    [
                        Paragraph(
                            "<b>PITTA</b>",
                            small,
                        ),
                        Paragraph(
                            f"{pitta:.1f}%",
                            small,
                        ),
                    ],
                    [
                        Paragraph(
                            "<b>KAPHA</b>",
                            small,
                        ),
                        Paragraph(
                            f"{kapha:.1f}%",
                            small,
                        ),
                    ],
                ],
                colWidths=[
                    36 * mm,
                    34 * mm,
                ],
            )

            profile.setStyle(
                TableStyle(
                    [
                        (
                            "BACKGROUND",
                            (0, 0),
                            (-1, 0),
                            self.LIGHT_GREEN,
                        ),
                        (
                            "BOX",
                            (0, 0),
                            (-1, -1),
                            0.5,
                            self.BORDER,
                        ),
                        (
                            "INNERGRID",
                            (0, 0),
                            (-1, -1),
                            0.3,
                            self.BORDER,
                        ),
                        (
                            "VALIGN",
                            (0, 0),
                            (-1, -1),
                            "MIDDLE",
                        ),
                        (
                            "LEFTPADDING",
                            (0, 0),
                            (-1, -1),
                            5,
                        ),
                        (
                            "RIGHTPADDING",
                            (0, 0),
                            (-1, -1),
                            5,
                        ),
                        (
                            "TOPPADDING",
                            (0, 0),
                            (-1, -1),
                            3.5,
                        ),
                        (
                            "BOTTOMPADDING",
                            (0, 0),
                            (-1, -1),
                            3.5,
                        ),
                    ]
                )
            )

            dosha_layout = Table(
                [
                    [
                        chart,
                        profile,
                    ]
                ],
                colWidths=[
                    115 * mm,
                    70 * mm,
                ],
            )

            dosha_layout.setStyle(
                TableStyle(
                    [
                        (
                            "VALIGN",
                            (0, 0),
                            (-1, -1),
                            "MIDDLE",
                        ),
                        (
                            "LEFTPADDING",
                            (0, 0),
                            (-1, -1),
                            0,
                        ),
                        (
                            "RIGHTPADDING",
                            (0, 0),
                            (-1, -1),
                            0,
                        ),
                    ]
                )
            )

            story.append(
                dosha_layout
            )

            # --------------------------------------------------
            # RECOMMENDATION
            # --------------------------------------------------

            recommendation = str(
                getattr(
                    dosha,
                    "recommendations",
                    "",
                )
                or ""
            ).strip()

            if recommendation:

                recommendation = (
                    recommendation
                    .replace("\n", "<br/>")
                )

                recommendation_table = Table(
                    [
                        [
                            Paragraph(
                                "<b>AYURVEDIC GUIDANCE</b><br/>"
                                + recommendation[:1100],
                                small,
                            )
                        ]
                    ],
                    colWidths=[
                        185 * mm
                    ],
                )

                recommendation_table.setStyle(
                    TableStyle(
                        [
                            (
                                "BACKGROUND",
                                (0, 0),
                                (-1, -1),
                                self.LIGHT_TEAL,
                            ),
                            (
                                "BOX",
                                (0, 0),
                                (-1, -1),
                                0.5,
                                self.BORDER,
                            ),
                            (
                                "LEFTPADDING",
                                (0, 0),
                                (-1, -1),
                                6,
                            ),
                            (
                                "RIGHTPADDING",
                                (0, 0),
                                (-1, -1),
                                6,
                            ),
                            (
                                "TOPPADDING",
                                (0, 0),
                                (-1, -1),
                                5,
                            ),
                            (
                                "BOTTOMPADDING",
                                (0, 0),
                                (-1, -1),
                                5,
                            ),
                        ]
                    )
                )

                story.append(
                    recommendation_table
                )

        else:

            story.append(
                self._message_box(
                    "Dosha assessment data is not available."
                )
            )

        # ======================================================
        # HEALTH SUMMARY
        # ======================================================

        story.append(
            Paragraph(
                "HEALTH SUMMARY",
                section,
            )
        )

        latest = None

        if progress:

            try:
                latest = progress[0]
            except Exception:
                latest = None

        weight = "-"
        bmi = "-"
        energy = "-"
        sleep = "-"

        if latest:

            weight_value = self._number(
                getattr(
                    latest,
                    "weight_kg",
                    None,
                )
            )

            bmi_value = self._number(
                getattr(
                    latest,
                    "bmi",
                    None,
                )
            )

            energy_value = getattr(
                latest,
                "energy_level",
                None,
            )

            sleep_value = self._number(
                getattr(
                    latest,
                    "sleep_hours",
                    None,
                )
            )

            if weight_value is not None:
                weight = (
                    f"{weight_value:.1f} kg"
                )

            if bmi_value is not None:
                bmi = (
                    f"{bmi_value:.2f}"
                )

            if energy_value is not None:
                energy = str(
                    energy_value
                )

            if sleep_value is not None:
                sleep = (
                    f"{sleep_value:.1f} hrs"
                )

        metric_table = Table(
            [
                [
                    self._metric(
                        "WEIGHT",
                        weight,
                        self.GREEN,
                    ),
                    self._metric(
                        "BMI",
                        bmi,
                        self.BLUE,
                    ),
                    self._metric(
                        "ENERGY",
                        energy,
                        self.ORANGE,
                    ),
                    self._metric(
                        "SLEEP",
                        sleep,
                        self.PURPLE,
                    ),
                ]
            ],
            colWidths=[
                46.25 * mm,
                46.25 * mm,
                46.25 * mm,
                46.25 * mm,
            ],
        )

        metric_table.setStyle(
            TableStyle(
                [
                    (
                        "VALIGN",
                        (0, 0),
                        (-1, -1),
                        "MIDDLE",
                    ),
                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        2,
                    ),
                    (
                        "RIGHTPADDING",
                        (0, 0),
                        (-1, -1),
                        2,
                    ),
                ]
            )
        )

        story.append(
            metric_table
        )

        # ======================================================
        # PROGRESS SECTION
        # ======================================================

        story.append(
            Paragraph(
                "PROGRESS SUMMARY",
                section,
            )
        )

        progress_data = [
            [
                "DATE",
                "WEIGHT",
                "BMI",
                "ENERGY",
                "SLEEP",
            ]
        ]

        weight_values = []
        weight_labels = []

        bmi_values = []
        bmi_labels = []

        if progress:

            for item in progress[:8]:

                date_text = "-"

                logged_date = getattr(
                    item,
                    "logged_date",
                    None,
                )

                if logged_date:

                    try:
                        date_text = (
                            logged_date.strftime(
                                "%d-%m-%Y"
                            )
                        )
                    except Exception:
                        date_text = str(
                            logged_date
                        )

                weight_value = self._number(
                    getattr(
                        item,
                        "weight_kg",
                        None,
                    )
                )

                bmi_value = self._number(
                    getattr(
                        item,
                        "bmi",
                        None,
                    )
                )

                energy_value = getattr(
                    item,
                    "energy_level",
                    None,
                )

                sleep_value = self._number(
                    getattr(
                        item,
                        "sleep_hours",
                        None,
                    )
                )

                progress_data.append(
                    [
                        date_text,
                        (
                            f"{weight_value:.1f}"
                            if weight_value is not None
                            else "-"
                        ),
                        (
                            f"{bmi_value:.2f}"
                            if bmi_value is not None
                            else "-"
                        ),
                        (
                            str(energy_value)
                            if energy_value is not None
                            else "-"
                        ),
                        (
                            f"{sleep_value:.1f}"
                            if sleep_value is not None
                            else "-"
                        ),
                    ]
                )

                if weight_value is not None:

                    weight_values.append(
                        weight_value
                    )

                    weight_labels.append(
                        date_text
                    )

                if bmi_value is not None:

                    bmi_values.append(
                        bmi_value
                    )

                    bmi_labels.append(
                        date_text
                    )

        if len(progress_data) == 1:

            progress_data.append(
                [
                    "No data",
                    "-",
                    "-",
                    "-",
                    "-",
                ]
            )

        progress_table = Table(
            progress_data,
            colWidths=[
                42 * mm,
                35 * mm,
                34 * mm,
                36 * mm,
                38 * mm,
            ],
            repeatRows=1,
        )

        progress_table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        self.DARK_TEAL,
                    ),
                    (
                        "TEXTCOLOR",
                        (0, 0),
                        (-1, 0),
                        self.WHITE,
                    ),
                    (
                        "FONTNAME",
                        (0, 0),
                        (-1, 0),
                        "Helvetica-Bold",
                    ),
                    (
                        "FONTSIZE",
                        (0, 0),
                        (-1, 0),
                        6.4,
                    ),
                    (
                        "ALIGN",
                        (0, 0),
                        (-1, -1),
                        "CENTER",
                    ),
                    (
                        "VALIGN",
                        (0, 0),
                        (-1, -1),
                        "MIDDLE",
                    ),
                    (
                        "GRID",
                        (0, 0),
                        (-1, -1),
                        0.4,
                        self.BORDER,
                    ),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [
                            self.WHITE,
                            self.VERY_LIGHT_TEAL,
                        ],
                    ),
                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, -1),
                        3,
                    ),
                    (
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, -1),
                        3,
                    ),
                ]
            )
        )

        story.append(
            progress_table
        )

        # ======================================================
        # GRAPHS
        # ======================================================

        if len(weight_values) >= 2:

            story.append(
                Paragraph(
                    "WEIGHT TREND",
                    section,
                )
            )

            story.append(
                self._line_chart(
                    weight_values,
                    weight_labels,
                    "Weight (kg)",
                    self.GREEN,
                )
            )

        if len(bmi_values) >= 2:

            story.append(
                Paragraph(
                    "BMI TREND",
                    section,
                )
            )

            story.append(
                self._line_chart(
                    bmi_values,
                    bmi_labels,
                    "BMI",
                    self.BLUE,
                )
            )

        # ======================================================
        # DIET PLAN
        # ======================================================

        story.append(
            Paragraph(
                "RECOMMENDED DIET PLAN",
                section,
            )
        )

        diet_data = [
            [
                "MEAL",
                "FOODS",
                "DOSHA",
                "CALORIES",
            ]
        ]

        unique_diets = set()

        if diet_plans:

            for plan in diet_plans:

                meal = str(
                    getattr(
                        plan,
                        "meal_type",
                        "-",
                    )
                    or "-"
                ).strip()

                plan_dosha = str(
                    getattr(
                        plan,
                        "dosha",
                        "-",
                    )
                    or "-"
                ).strip()

                food_data = getattr(
                    plan,
                    "foods_json",
                    None,
                )

                if isinstance(
                    food_data,
                    list,
                ):

                    foods = ", ".join(
                        str(x).strip()
                        for x in food_data[:6]
                        if str(x).strip()
                    )

                else:

                    foods = str(
                        food_data or "-"
                    ).strip()

                calories = getattr(
                    plan,
                    "calories_estimate",
                    None,
                )

                calories = (
                    str(calories)
                    if calories is not None
                    else "-"
                )

                key = (
                    meal.lower(),
                    foods.lower(),
                    plan_dosha.lower(),
                    calories,
                )

                if key in unique_diets:
                    continue

                unique_diets.add(key)

                diet_data.append(
                    [
                        Paragraph(
                            meal.title(),
                            tiny,
                        ),
                        Paragraph(
                            foods[:220],
                            tiny,
                        ),
                        Paragraph(
                            plan_dosha,
                            tiny,
                        ),
                        Paragraph(
                            calories,
                            tiny,
                        ),
                    ]
                )

                if len(diet_data) >= 8:
                    break

        if len(diet_data) == 1:

            diet_data.append(
                [
                    "No data",
                    "Diet plan is not available.",
                    "-",
                    "-",
                ]
            )

        diet_table = Table(
            diet_data,
            colWidths=[
                29 * mm,
                106 * mm,
                26 * mm,
                24 * mm,
            ],
            repeatRows=1,
        )

        diet_table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        self.DARK_TEAL,
                    ),
                    (
                        "TEXTCOLOR",
                        (0, 0),
                        (-1, 0),
                        self.WHITE,
                    ),
                    (
                        "FONTNAME",
                        (0, 0),
                        (-1, 0),
                        "Helvetica-Bold",
                    ),
                    (
                        "FONTSIZE",
                        (0, 0),
                        (-1, 0),
                        6.3,
                    ),
                    (
                        "GRID",
                        (0, 0),
                        (-1, -1),
                        0.4,
                        self.BORDER,
                    ),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [
                            self.WHITE,
                            self.LIGHT_TEAL,
                        ],
                    ),
                    (
                        "VALIGN",
                        (0, 0),
                        (-1, -1),
                        "MIDDLE",
                    ),
                    (
                        "ALIGN",
                        (0, 0),
                        (-1, -1),
                        "LEFT",
                    ),
                    (
                        "ALIGN",
                        (2, 1),
                        (-1, -1),
                        "CENTER",
                    ),
                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        4,
                    ),
                    (
                        "RIGHTPADDING",
                        (0, 0),
                        (-1, -1),
                        4,
                    ),
                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, -1),
                        3,
                    ),
                    (
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, -1),
                        3,
                    ),
                ]
            )
        )

        story.append(
            diet_table
        )

        # ======================================================
        # FOOD GUIDANCE
        # ======================================================

        story.append(
            Paragraph(
                "AYURVEDIC FOOD GUIDANCE",
                section,
            )
        )

        dominant_dosha = ""

        if dosha:

            dominant_dosha = str(
                getattr(
                    dosha,
                    "dominant_dosha",
                    "",
                )
                or ""
            ).lower()

        if "kapha" in dominant_dosha:

            include_foods = [
                "Barley",
                "Millets",
                "Green vegetables",
                "Light soups",
                "Ginger",
                "Warm herbal drinks",
            ]

            avoid_foods = [
                "Heavy oily foods",
                "Excess sweets",
                "Cold foods",
                "Large late meals",
            ]

        elif "pitta" in dominant_dosha:

            include_foods = [
                "Fresh vegetables",
                "Sweet fruits",
                "Coconut",
                "Rice",
                "Cooling foods",
                "Adequate water",
            ]

            avoid_foods = [
                "Very spicy foods",
                "Excess fried foods",
                "Very sour foods",
                "Excess caffeine",
            ]

        elif "vata" in dominant_dosha:

            include_foods = [
                "Warm cooked foods",
                "Rice",
                "Soups",
                "Healthy oils",
                "Soft cooked vegetables",
                "Warm meals",
            ]

            avoid_foods = [
                "Very cold foods",
                "Dry foods",
                "Irregular meals",
                "Excess raw foods",
            ]

        else:

            include_foods = [
                "Fresh vegetables",
                "Whole grains",
                "Seasonal fruits",
                "Light soups",
                "Adequate water",
                "Balanced meals",
            ]

            avoid_foods = [
                "Processed foods",
                "Excess sugar",
                "Very oily foods",
                "Irregular meals",
            ]

        include_text = "<br/>".join(
            "• " + x
            for x in include_foods
        )

        avoid_text = "<br/>".join(
            "• " + x
            for x in avoid_foods
        )

        food_table = Table(
            [
                [
                    Paragraph(
                        "<b>RECOMMENDED</b><br/>"
                        + include_text,
                        small,
                    ),
                    Paragraph(
                        "<b>LIMIT / AVOID</b><br/>"
                        + avoid_text,
                        small,
                    ),
                ]
            ],
            colWidths=[
                92.5 * mm,
                92.5 * mm,
            ],
        )

        food_table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (0, 0),
                        self.LIGHT_GREEN,
                    ),
                    (
                        "BACKGROUND",
                        (1, 0),
                        (1, 0),
                        self.LIGHT_ORANGE,
                    ),
                    (
                        "BOX",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        self.BORDER,
                    ),
                    (
                        "INNERGRID",
                        (0, 0),
                        (-1, -1),
                        0.4,
                        self.BORDER,
                    ),
                    (
                        "VALIGN",
                        (0, 0),
                        (-1, -1),
                        "TOP",
                    ),
                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                    (
                        "RIGHTPADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, -1),
                        5,
                    ),
                    (
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, -1),
                        5,
                    ),
                ]
            )
        )

        story.append(
            food_table
        )

        # ======================================================
        # LIFESTYLE
        # ======================================================

        story.append(
            Paragraph(
                "LIFESTYLE RECOMMENDATIONS",
                section,
            )
        )

        lifestyle = [
            "Maintain regular meal and sleep timings.",
            "Drink adequate water throughout the day.",
            "Include suitable daily physical activity.",
            "Practice yoga, breathing or relaxation exercises.",
            "Avoid excessive stress and irregular routines.",
            "Prefer fresh and balanced meals.",
        ]

        lifestyle_rows = []

        for item in lifestyle:

            lifestyle_rows.append(
                [
                    Paragraph(
                        "●",
                        ParagraphStyle(
                            "Bullet",
                            parent=small,
                            fontName="Helvetica-Bold",
                            fontSize=8,
                            textColor=self.TEAL,
                            alignment=TA_CENTER,
                        ),
                    ),
                    Paragraph(
                        item,
                        small,
                    ),
                ]
            )

        lifestyle_table = Table(
            lifestyle_rows,
            colWidths=[
                8 * mm,
                177 * mm,
            ],
        )

        lifestyle_table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, -1),
                        self.VERY_LIGHT_TEAL,
                    ),
                    (
                        "BOX",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        self.BORDER,
                    ),
                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        5,
                    ),
                    (
                        "RIGHTPADDING",
                        (0, 0),
                        (-1, -1),
                        5,
                    ),
                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, -1),
                        2.5,
                    ),
                    (
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, -1),
                        2.5,
                    ),
                ]
            )
        )

        story.append(
            lifestyle_table
        )

        # ======================================================
        # NOTES
        # ======================================================

        story.append(
            Paragraph(
                "PRACTITIONER / FOLLOW-UP NOTES",
                section,
            )
        )

        notes_table = Table(
            [
                [
                    Paragraph(
                        "<b>Observations / Notes</b>",
                        small,
                    )
                ],
                [""],
                [""],
            ],
            colWidths=[
                185 * mm
            ],
            rowHeights=[
                6 * mm,
                8 * mm,
                8 * mm,
            ],
        )

        notes_table.setStyle(
            TableStyle(
                [
                    (
                        "BOX",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        self.BORDER,
                    ),
                    (
                        "LINEBELOW",
                        (0, 0),
                        (-1, 0),
                        0.4,
                        self.BORDER,
                    ),
                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                    (
                        "RIGHTPADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                ]
            )
        )

        story.append(
            notes_table
        )

        # ======================================================
        # WELLNESS MESSAGE
        # ======================================================

        story.append(
            Spacer(1, 3)
        )

        wellness = Table(
            [
                [
                    Paragraph(
                        "<b>WELLNESS FOCUS</b><br/>"
                        "Maintain a balanced routine, "
                        "choose suitable foods and "
                        "monitor your progress regularly.",
                        small,
                    )
                ]
            ],
            colWidths=[
                185 * mm
            ],
        )

        wellness.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, -1),
                        self.LIGHT_TEAL,
                    ),
                    (
                        "BOX",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        self.BORDER,
                    ),
                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        7,
                    ),
                    (
                        "RIGHTPADDING",
                        (0, 0),
                        (-1, -1),
                        7,
                    ),
                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, -1),
                        5,
                    ),
                    (
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, -1),
                        5,
                    ),
                ]
            )
        )

        story.append(
            wellness
        )

        # ======================================================
        # DISCLAIMER
        # ======================================================

        story.append(
            Paragraph(
                "IMPORTANT DISCLAIMER",
                section,
            )
        )

        disclaimer = Table(
            [
                [
                    Paragraph(
                        "<b>Disclaimer:</b> This report is "
                        "for educational and wellness purposes "
                        "only. It is not a substitute for "
                        "professional medical diagnosis, "
                        "treatment or medical advice. "
                        "Consult a qualified Ayurvedic "
                        "practitioner or healthcare professional "
                        "when required.",
                        tiny,
                    )
                ]
            ],
            colWidths=[
                185 * mm
            ],
        )

        disclaimer.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, -1),
                        self.LIGHT_GREY,
                    ),
                    (
                        "BOX",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        self.BORDER,
                    ),
                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                    (
                        "RIGHTPADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, -1),
                        4,
                    ),
                    (
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, -1),
                        4,
                    ),
                ]
            )
        )

        story.append(
            disclaimer
        )

        # ======================================================
        # BUILD
        # ======================================================

        document.build(
            story,
            onFirstPage=self._page_frame,
            onLaterPages=self._page_frame,
        )

        # ======================================================
        # DATABASE
        # ======================================================

        report = Report(
            user_id=user.id,
            report_type="health",
            file_path=str(file_path),
            generated_by=user.id,
        )

        db.session.add(report)
        db.session.commit()

        return str(file_path)

    # ==========================================================
    # REPORT HEADER
    # ==========================================================

    def _report_header(
        self,
        title_style,
        subtitle_style,
    ):

        table = Table(
            [
                [
                    Paragraph(
                        "AYURVEDIC HEALTH & DIET REPORT",
                        title_style,
                    )
                ],
                [
                    Paragraph(
                        "Personalized Wellness Assessment",
                        subtitle_style,
                    )
                ],
            ],
            colWidths=[
                185 * mm
            ],
        )

        table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, -1),
                        self.DARK_TEAL,
                    ),
                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, 0),
                        7,
                    ),
                    (
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, 0),
                        2,
                    ),
                    (
                        "TOPPADDING",
                        (0, 1),
                        (-1, 1),
                        1,
                    ),
                    (
                        "BOTTOMPADDING",
                        (0, 1),
                        (-1, 1),
                        6,
                    ),
                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        5,
                    ),
                    (
                        "RIGHTPADDING",
                        (0, 0),
                        (-1, -1),
                        5,
                    ),
                ]
            )
        )

        return table

    # ==========================================================
    # INFO CELL
    # ==========================================================

    def _info_cell(
        self,
        label,
        value,
    ):

        style = ParagraphStyle(
            "InfoCell",
            fontName="Helvetica",
            fontSize=6.7,
            leading=8,
            textColor=self.DARK,
        )

        return Paragraph(
            f"<b>{label}</b><br/>{value}",
            style,
        )

    # ==========================================================
    # METRIC CARD
    # ==========================================================

    def _metric(
        self,
        label,
        value,
        color,
    ):

        label_style = ParagraphStyle(
            f"MetricLabel{label}",
            fontName="Helvetica-Bold",
            fontSize=6,
            leading=7,
            alignment=TA_CENTER,
            textColor=self.GREY,
        )

        value_style = ParagraphStyle(
            f"MetricValue{label}",
            fontName="Helvetica-Bold",
            fontSize=9.5,
            leading=11,
            alignment=TA_CENTER,
            textColor=color,
        )

        table = Table(
            [
                [
                    Paragraph(
                        label,
                        label_style,
                    )
                ],
                [
                    Paragraph(
                        str(value),
                        value_style,
                    )
                ],
            ],
            colWidths=[
                43 * mm
            ],
        )

        table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, -1),
                        self.WHITE,
                    ),
                    (
                        "BOX",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        self.BORDER,
                    ),
                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, 0),
                        4,
                    ),
                    (
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, 0),
                        1,
                    ),
                    (
                        "TOPPADDING",
                        (0, 1),
                        (-1, 1),
                        1,
                    ),
                    (
                        "BOTTOMPADDING",
                        (0, 1),
                        (-1, 1),
                        4,
                    ),
                ]
            )
        )

        return table

    # ==========================================================
    # DOSHA CHART
    # ==========================================================

    def _dosha_chart(
        self,
        vata,
        pitta,
        kapha,
    ):

        drawing = Drawing(
            115 * mm,
            47 * mm,
        )

        pie = Pie()

        pie.x = 6
        pie.y = -5

        pie.width = 100
        pie.height = 100

        values = [
            max(vata, 0),
            max(pitta, 0),
            max(kapha, 0),
        ]

        if sum(values) <= 0:

            values = [
                1,
                1,
                1,
            ]

        pie.data = values

        pie.labels = [
            "",
            "",
            "",
        ]

        pie.slices.strokeWidth = 2
        pie.slices.strokeColor = self.WHITE

        pie.slices[0].fillColor = self.VATA
        pie.slices[1].fillColor = self.PITTA
        pie.slices[2].fillColor = self.KAPHA

        drawing.add(pie)

        # Center circle

        drawing.add(
            Circle(
                56,
                45,
                21,
                fillColor=self.WHITE,
                strokeColor=self.WHITE,
            )
        )

        drawing.add(
            String(
                56,
                48,
                "DOSHA",
                fontName="Helvetica-Bold",
                fontSize=7,
                fillColor=self.DARK_TEAL,
                textAnchor="middle",
            )
        )

        drawing.add(
            String(
                56,
                39,
                "PROFILE",
                fontName="Helvetica",
                fontSize=5.5,
                fillColor=self.GREY,
                textAnchor="middle",
            )
        )

        # Legend

        legend = [
            (
                "Vata",
                vata,
                self.VATA,
            ),
            (
                "Pitta",
                pitta,
                self.PITTA,
            ),
            (
                "Kapha",
                kapha,
                self.KAPHA,
            ),
        ]

        y = 66

        for name, value, color in legend:

            drawing.add(
                Circle(
                    122,
                    y,
                    3.5,
                    fillColor=color,
                    strokeColor=color,
                )
            )

            drawing.add(
                String(
                    130,
                    y - 2,
                    f"{name}: {value:.1f}%",
                    fontName="Helvetica-Bold",
                    fontSize=6.3,
                    fillColor=self.DARK,
                )
            )

            y -= 18

        return drawing

    # ==========================================================
    # LINE CHART
    # ==========================================================

    def _line_chart(
        self,
        values,
        labels,
        unit,
        line_color,
    ):

        drawing = Drawing(
            185 * mm,
            42 * mm,
        )

        chart = HorizontalLineChart()

        chart.x = 35
        chart.y = 18

        chart.width = 480
        chart.height = 88

        chart.data = [
            values
        ]

        # ------------------------------------------------------
        # CATEGORY AXIS
        # ------------------------------------------------------

        chart.categoryAxis.categoryNames = (
            labels
        )

        chart.categoryAxis.labels.fontName = (
            "Helvetica"
        )

        chart.categoryAxis.labels.fontSize = 5

        chart.categoryAxis.labels.angle = 25

        chart.categoryAxis.labels.dy = -4

        chart.categoryAxis.strokeColor = (
            self.BORDER
        )

        # IMPORTANT:
        # Do NOT use tickColor here.
        # ReportLab XCategoryAxis does not support it.

        # ------------------------------------------------------
        # VALUE AXIS
        # ------------------------------------------------------

        minimum = min(values)
        maximum = max(values)

        if minimum == maximum:

            minimum -= 1
            maximum += 1

        else:

            padding = (
                maximum - minimum
            ) * 0.18

            minimum -= padding
            maximum += padding

        chart.valueAxis.valueMin = minimum
        chart.valueAxis.valueMax = maximum

        chart.valueAxis.labels.fontName = (
            "Helvetica"
        )

        chart.valueAxis.labels.fontSize = 5

        chart.valueAxis.strokeColor = (
            self.BORDER
        )

        chart.valueAxis.gridStrokeColor = (
            colors.HexColor("#E1E8E6")
        )

        chart.valueAxis.gridStrokeWidth = 0.5

        # ------------------------------------------------------
        # LINE
        # ------------------------------------------------------

        chart.lines[0].strokeColor = (
            line_color
        )

        chart.lines[0].strokeWidth = 2.2

        try:

            chart.lines[0].symbol = "Circle"

            chart.lines[0].symbolSize = 4.5

        except Exception:

            pass

        drawing.add(
            chart
        )

        # ------------------------------------------------------
        # CHART TITLE
        # ------------------------------------------------------

        drawing.add(
            String(
                35,
                116,
                unit,
                fontName="Helvetica-Bold",
                fontSize=6.5,
                fillColor=self.GREY,
            )
        )

        # ------------------------------------------------------
        # VALUES
        # ------------------------------------------------------

        if len(values) > 1:

            step = (
                480
                / (
                    len(values) - 1
                )
            )

        else:

            step = 0

        value_range = (
            maximum - minimum
        )

        for index, value in enumerate(
            values
        ):

            x = (
                35
                + index * step
            )

            if value_range == 0:

                y = 62

            else:

                y = (
                    18
                    + (
                        (
                            value
                            - minimum
                        )
                        / value_range
                    )
                    * 88
                )

            if unit == "Weight (kg)":

                text = f"{value:.1f}"

            else:

                text = f"{value:.2f}"

            drawing.add(
                String(
                    x,
                    y + 5,
                    text,
                    fontName="Helvetica-Bold",
                    fontSize=5.5,
                    fillColor=line_color,
                    textAnchor="middle",
                )
            )

        return drawing

    # ==========================================================
    # MESSAGE BOX
    # ==========================================================

    def _message_box(
        self,
        message,
    ):

        style = ParagraphStyle(
            "Message",
            fontName="Helvetica",
            fontSize=7,
            leading=8,
            textColor=self.GREY,
        )

        table = Table(
            [
                [
                    Paragraph(
                        message,
                        style,
                    )
                ]
            ],
            colWidths=[
                185 * mm
            ],
        )

        table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, -1),
                        self.LIGHT_GREY,
                    ),
                    (
                        "BOX",
                        (0, 0),
                        (-1, -1),
                        0.5,
                        self.BORDER,
                    ),
                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                    (
                        "RIGHTPADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, -1),
                        5,
                    ),
                    (
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, -1),
                        5,
                    ),
                ]
            )
        )

        return table

    # ==========================================================
    # PAGE FRAME
    # ==========================================================

    def _page_frame(
        self,
        canvas,
        document,
    ):

        canvas.saveState()

        width, height = A4

        # ------------------------------------------------------
        # TOP LINE
        # ------------------------------------------------------

        canvas.setFillColor(
            self.DARK_TEAL
        )

        canvas.rect(
            0,
            height - 2.5 * mm,
            width,
            2.5 * mm,
            fill=1,
            stroke=0,
        )

        # ------------------------------------------------------
        # FOOTER LINE
        # ------------------------------------------------------

        canvas.setStrokeColor(
            self.BORDER
        )

        canvas.setLineWidth(
            0.5
        )

        canvas.line(
            10 * mm,
            9 * mm,
            width - 10 * mm,
            9 * mm,
        )

        # ------------------------------------------------------
        # FOOTER LEFT
        # ------------------------------------------------------

        canvas.setFillColor(
            self.GREY
        )

        canvas.setFont(
            "Helvetica",
            6,
        )

        canvas.drawString(
            10 * mm,
            4.5 * mm,
            "Ayurvedic Diet & Health Management",
        )

        # ------------------------------------------------------
        # FOOTER RIGHT
        # ------------------------------------------------------

        canvas.drawRightString(
            width - 10 * mm,
            4.5 * mm,
            f"Page {document.page}",
        )

        canvas.restoreState()

    # ==========================================================
    # NUMBER CONVERTER
    # ==========================================================

    @staticmethod
    def _number(value):

        if value is None:
            return None

        try:

            return float(value)

        except (
            ValueError,
            TypeError,
        ):

            return None