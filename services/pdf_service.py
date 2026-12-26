
import json
from pathlib import Path
from datetime import datetime
from xml.sax.saxutils import escape

from flask import current_app

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    LongTable,
    Table,
    PageBreak,
    KeepTogether
)

from reportlab.graphics.shapes import (
    Drawing, String, Line, Circle, Rect, PolyLine
)
from reportlab.graphics.charts.piecharts import Pie


class PdfService:

    GREEN = colors.HexColor("#176B50")
    LIGHT_GREEN = colors.HexColor("#EAF4EE")
    GOLD = colors.HexColor("#D9A441")
    ORANGE = colors.HexColor("#D96B43")
    DARK = colors.HexColor("#26352D")
    GREY = colors.HexColor("#68736C")
    GRID = colors.HexColor("#D5E3DA")

    def __init__(self):

        self.styles = getSampleStyleSheet()

        self.styles.add(ParagraphStyle(
            name="ReportTitleCustom",
            parent=self.styles["Title"],
            fontSize=19,
            leading=24,
            alignment=TA_CENTER,
            textColor=self.GREEN,
            spaceAfter=8
        ))

        self.styles.add(ParagraphStyle(
            name="SectionCustom",
            parent=self.styles["Heading2"],
            fontSize=13,
            leading=17,
            textColor=self.GREEN,
            spaceBefore=12,
            spaceAfter=7
        ))

        self.styles.add(ParagraphStyle(
            name="BodyCustom",
            parent=self.styles["BodyText"],
            fontSize=9,
            leading=13,
            textColor=self.DARK
        ))

        self.styles.add(ParagraphStyle(
            name="CellCustom",
            fontSize=8,
            leading=11,
            textColor=self.DARK,
            wordWrap="CJK",
            splitLongWords=1
        ))

        self.styles.add(ParagraphStyle(
            name="HeaderCustom",
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=11,
            textColor=colors.white,
            wordWrap="CJK",
            splitLongWords=1
        ))

    def format_json(self, value):

        if value is None:
            return "-"

        if isinstance(value, list):
            return ", ".join(
                str(item) for item in value
                if item is not None
            )

        if isinstance(value, dict):
            return ", ".join(
                f"{key}: {val}"
                for key, val in value.items()
                if val is not None
            )

        if isinstance(value, str):
            try:
                parsed = json.loads(value)
                if isinstance(parsed, (list, dict)):
                    return self.format_json(parsed)
            except (ValueError, TypeError):
                pass

        return str(value)

    def clean(self, value):

        if value is None:
            return "-"

        return escape(
            self.format_json(value)
        ).replace("\n", "<br/>")

    def get_value(self, obj, field, default="-"):

        if obj is None:
            return default

        value = getattr(obj, field, default)

        return default if value is None else value

    def format_date(self, value):

        if value is None:
            return "-"

        if hasattr(value, "strftime"):
            return value.strftime("%d-%m-%Y")

        return str(value)

    def make_table(self, data, widths):

        rows = []

        for row_index, row in enumerate(data):

            style = (
                self.styles["HeaderCustom"]
                if row_index == 0
                else self.styles["CellCustom"]
            )

            rows.append([
                Paragraph(self.clean(value), style)
                for value in row
            ])

        table = LongTable(
            rows,
            colWidths=widths,
            repeatRows=1,
            splitByRow=1,
            hAlign="LEFT"
        )

        table.setStyle([
            ("BACKGROUND", (0, 0), (-1, 0), self.GREEN),
            ("GRID", (0, 0), (-1, -1), 0.5, self.GRID),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, self.LIGHT_GREEN])
        ])

        return table

    # DOSHA GRAPH

    def create_dosha_chart(self, dosha):

        drawing = Drawing(450, 220)

        if not dosha:
            drawing.add(String(
                100, 100,
                "Dosha data not available",
                fontSize=10
            ))
            return drawing

        values = []

        for field in (
            "vata_score",
            "pitta_score",
            "kapha_score"
        ):
            try:
                value = float(
                    self.get_value(dosha, field, 0) or 0
                )
            except (ValueError, TypeError):
                value = 0

            values.append(max(0, value))

        total = sum(values)

        if total <= 0:
            drawing.add(String(
                100, 100,
                "Dosha scores are not available",
                fontSize=10
            ))
            return drawing

        chart = Pie()
        chart.x = 15
        chart.y = 25
        chart.width = 165
        chart.height = 165
        chart.data = values
        chart.labels = ["", "", ""]
        chart.slices.strokeWidth = 1
        chart.slices.strokeColor = colors.white

        chart.slices[0].fillColor = self.GOLD
        chart.slices[1].fillColor = self.ORANGE
        chart.slices[2].fillColor = colors.HexColor("#4D9B78")

        drawing.add(chart)

        names = ["Vata", "Pitta", "Kapha"]
        palette = [
            self.GOLD,
            self.ORANGE,
            colors.HexColor("#4D9B78")
        ]

        y = 155

        for index, name in enumerate(names):

            score = values[index]
            percentage = score / total * 100

            drawing.add(Rect(
                220, y - 3,
                12, 12,
                fillColor=palette[index],
                strokeColor=palette[index]
            ))

            drawing.add(String(
                240, y,
                f"{name}: {score:g} ({percentage:.1f}%)",
                fontSize=9,
                fillColor=self.DARK
            ))

            y -= 30

        drawing.add(String(
            220, 45,
            f"Total Score: {total:g}",
            fontSize=9,
            fillColor=self.GREEN
        ))

        return drawing

    # WEIGHT PROGRESS GRAPH

    def create_progress_chart(self, progress_logs):

        drawing = Drawing(450, 235)

        points = []

        for log in reversed(progress_logs):

            value = self.get_value(
                log, "weight_kg", None
            )

            if value is None:
                continue

            try:
                weight = float(value)
            except (ValueError, TypeError):
                continue

            date_value = self.format_date(
                self.get_value(log, "logged_date", "-")
            )

            points.append((date_value, weight))

        if not points:
            drawing.add(String(
                100, 110,
                "Weight progress data not available",
                fontSize=10
            ))
            return drawing

        left = 55
        bottom = 45
        graph_width = 350
        graph_height = 125

        values = [point[1] for point in points]

        minimum = min(values)
        maximum = max(values)

        if minimum == maximum:
            minimum -= 2
            maximum += 2
        else:
            padding = max((maximum - minimum) * 0.15, 1)
            minimum -= padding
            maximum += padding

        drawing.add(String(
            150, 210,
            "Weight Progress (kg)",
            fontSize=11,
            fillColor=self.GREEN
        ))

        for i in range(5):

            y_value = minimum + (
                (maximum - minimum) * i / 4
            )

            y = bottom + graph_height * i / 4

            drawing.add(Line(
                left, y,
                left + graph_width, y,
                strokeColor=self.GRID
            ))

            drawing.add(String(
                8, y - 3,
                f"{y_value:.1f}",
                fontSize=7,
                fillColor=self.GREY
            ))

        drawing.add(Line(
            left, bottom,
            left + graph_width, bottom,
            strokeColor=self.DARK
        ))

        drawing.add(Line(
            left, bottom,
            left, bottom + graph_height,
            strokeColor=self.DARK
        ))

        coordinates = []

        for index, (date_value, weight) in enumerate(points):

            if len(points) == 1:
                x = left + graph_width / 2
            else:
                x = left + (
                    graph_width * index / (len(points) - 1)
                )

            y = bottom + (
                (weight - minimum) /
                (maximum - minimum) * graph_height
            )

            coordinates.append((x, y))

            drawing.add(Circle(
                x, y, 3.5,
                fillColor=self.ORANGE,
                strokeColor=self.ORANGE
            ))

            drawing.add(String(
                x - 12, y + 9,
                f"{weight:.1f}",
                fontSize=7,
                fillColor=self.GREEN
            ))

            drawing.add(String(
                x - 15, bottom - 16,
                date_value[:10],
                fontSize=6,
                fillColor=self.GREY
            ))

        if len(coordinates) > 1:

            line_points = []

            for x, y in coordinates:
                line_points.extend([x, y])

            drawing.add(PolyLine(
                line_points,
                strokeColor=self.GREEN,
                strokeWidth=2
            ))

        drawing.add(String(
            180, 5,
            "Recorded Progress",
            fontSize=8,
            fillColor=self.GREY
        ))

        return drawing

    # PAGE HEADER AND FOOTER

    def add_page_number(self, canvas, doc):

        canvas.saveState()

        width, height = A4

        canvas.setFillColor(self.GREEN)
        canvas.rect(
            0, height - 13 * mm,
            width, 13 * mm,
            fill=1, stroke=0
        )

        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica-Bold", 9)

        canvas.drawString(
            18 * mm,
            height - 9 * mm,
            "AYURVEDIC DIET MANAGEMENT SYSTEM"
        )

        canvas.setStrokeColor(self.GOLD)
        canvas.line(
            18 * mm, 15 * mm,
            width - 18 * mm, 15 * mm
        )

        canvas.setFillColor(self.GREY)
        canvas.setFont("Helvetica", 8)

        canvas.drawString(
            18 * mm, 10 * mm,
            "Personal Health Report"
        )

        canvas.drawRightString(
            width - 18 * mm,
            10 * mm,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    # SIGNATURE

    def create_signature_section(self):

        data = [
            ["Patient Signature", "Authorized Signature"],
            ["", ""],
            ["________________________",
             "________________________"],
            ["Patient Name",
             "Doctor / Authorized Person"],
            [
                f"Date: {datetime.now().strftime('%d-%m-%Y')}",
                "Date: __________________"
            ]
        ]

        table = Table(
            [
                [
                    Paragraph(
                        self.clean(cell),
                        self.styles["CellCustom"]
                    )
                    for cell in row
                ]
                for row in data
            ],
            colWidths=[87 * mm, 87 * mm],
            rowHeights=[22, 38, 20, 22, 22]
        )

        table.setStyle([
            ("BACKGROUND", (0, 0), (-1, 0), self.LIGHT_GREEN),
            ("TEXTCOLOR", (0, 0), (-1, 0), self.GREEN),
            ("GRID", (0, 0), (-1, -1), 0.5, self.GRID),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8)
        ])

        return table

    # GENERATE PDF

    def generate_health_report(
        self,
        user,
        dosha=None,
        diet_plans=None,
        disease_prediction=None,
        progress_logs=None
    ):

        diet_plans = diet_plans or []
        progress_logs = progress_logs or []

        folder = current_app.config.get("REPORTS_FOLDER")

        if folder:
            report_folder = Path(folder).resolve()
        else:
            report_folder = (
                Path(current_app.instance_path) / "reports"
            ).resolve()

        report_folder.mkdir(
            parents=True,
            exist_ok=True
        )

        filename = (
            f"health_report_{user.id}_"
            f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )

        file_path = report_folder / filename

        doc = SimpleDocTemplate(
            str(file_path),
            pagesize=A4,
            rightMargin=18 * mm,
            leftMargin=18 * mm,
            topMargin=22 * mm,
            bottomMargin=22 * mm,
            title="Ayurvedic Health Report"
        )

        story = []

        story.append(Spacer(1, 5))

        story.append(Paragraph(
            "AYURVEDIC HEALTH REPORT",
            self.styles["ReportTitleCustom"]
        ))

        story.append(Paragraph(
            "Personal Health and Diet Analysis",
            self.styles["BodyCustom"]
        ))

        story.append(Spacer(1, 15))

        # 1 PATIENT DETAILS

        story.append(Paragraph(
            "1. Patient Details",
            self.styles["SectionCustom"]
        ))

        patient_data = [
            ["Field", "Details"],
            ["Full Name", self.get_value(user, "full_name")],
            ["Email", self.get_value(user, "email")],
            ["Age", self.get_value(user, "age")],
            ["Gender", self.get_value(user, "gender")],
            ["Height (cm)", self.get_value(user, "height_cm")],
            ["Weight (kg)", self.get_value(user, "weight_kg")],
            ["Blood Group", self.get_value(user, "blood_group")],
            ["Health Goal", self.get_value(user, "health_goal")]
        ]

        story.append(self.make_table(
            patient_data,
            [48 * mm, 126 * mm]
        ))

        story.append(Spacer(1, 12))

        # 2 DOSHA ANALYSIS

        story.append(Paragraph(
            "2. Dosha Analysis",
            self.styles["SectionCustom"]
        ))

        if dosha:

            dosha_data = [
                ["Field", "Details"],
                ["Vata Score", self.get_value(dosha, "vata_score", 0)],
                ["Pitta Score", self.get_value(dosha, "pitta_score", 0)],
                ["Kapha Score", self.get_value(dosha, "kapha_score", 0)],
                ["Dominant Dosha", self.get_value(dosha, "dominant_dosha")],
                ["Secondary Dosha", self.get_value(dosha, "secondary_dosha")]
            ]

            story.append(self.make_table(
                dosha_data,
                [60 * mm, 114 * mm]
            ))

            story.append(Spacer(1, 8))

            story.append(Paragraph(
                "Dosha Score and Percentage Graph",
                self.styles["BodyCustom"]
            ))

            story.append(self.create_dosha_chart(dosha))

        else:

            story.append(Paragraph(
                "Dosha assessment data is not available.",
                self.styles["BodyCustom"]
            ))

        story.append(Spacer(1, 12))

        # 3 DIET PLAN

        story.append(Paragraph(
            "3. Recommended Diet Plans",
            self.styles["SectionCustom"]
        ))

        if diet_plans:

            diet_data = [[
                "Meal Type",
                "Dosha",
                "Recommended Food Items",
                "Calories"
            ]]

            for plan in diet_plans:

                diet_data.append([
                    self.get_value(plan, "meal_type"),
                    self.get_value(plan, "dosha"),
                    self.format_json(
                        self.get_value(plan, "foods_json", "-")
                    ),
                    self.get_value(plan, "calories_estimate")
                ])

            story.append(self.make_table(
                diet_data,
                [30 * mm, 30 * mm, 88 * mm, 26 * mm]
            ))

            story.append(Spacer(1, 8))

            for index, plan in enumerate(diet_plans, 1):

                avoid_foods = self.get_value(
                    plan, "avoid_foods", None
                )

                if avoid_foods:

                    story.append(Paragraph(
                        f"Foods to Avoid - Plan {index}: "
                        f"{self.clean(avoid_foods)}",
                        self.styles["BodyCustom"]
                    ))

                    story.append(Spacer(1, 5))

        else:

            story.append(Paragraph(
                "Diet plan data is not available.",
                self.styles["BodyCustom"]
            ))

        story.append(Spacer(1, 12))

        # 4 DISEASE PREDICTION

        story.append(Paragraph(
            "4. Disease Risk Prediction",
            self.styles["SectionCustom"]
        ))

        if disease_prediction:

            prediction_data = [
                ["Field", "Details"],
                [
                    "Predicted Disease",
                    self.get_value(disease_prediction, "predicted_disease")
                ],
                [
                    "Confidence",
                    self.get_value(disease_prediction, "confidence")
                ],
                [
                    "Risk Level",
                    self.get_value(disease_prediction, "risk_level")
                ],
                [
                    "Precautions",
                    self.get_value(disease_prediction, "precautions")
                ]
            ]

            story.append(self.make_table(
                prediction_data,
                [48 * mm, 126 * mm]
            ))

        else:

            story.append(Paragraph(
                "Disease prediction data is not available.",
                self.styles["BodyCustom"]
            ))

        story.append(Spacer(1, 12))

        # 5 PROGRESS HISTORY

        story.append(Paragraph(
            "5. Progress History",
            self.styles["SectionCustom"]
        ))

        if progress_logs:

            progress_data = [[
                "Date", "Weight", "BMI",
                "Energy", "Sleep", "Water"
            ]]

            for log in reversed(progress_logs):

                progress_data.append([
                    self.format_date(
                        self.get_value(log, "logged_date")
                    ),
                    self.get_value(log, "weight_kg"),
                    self.get_value(log, "bmi"),
                    self.get_value(log, "energy_level"),
                    self.get_value(log, "sleep_hours"),
                    self.get_value(log, "water_intake_ml")
                ])

            story.append(self.make_table(
                progress_data,
                [34 * mm, 25 * mm, 23 * mm,
                 27 * mm, 25 * mm, 30 * mm]
            ))

            story.append(Spacer(1, 10))

            story.append(Paragraph(
                "Weight Progress Graph (kg)",
                self.styles["BodyCustom"]
            ))

            story.append(self.create_progress_chart(
                progress_logs
            ))

        else:

            story.append(Paragraph(
                "Progress history is not available.",
                self.styles["BodyCustom"]
            ))

        # 6 DISCLAIMER

        story.append(Spacer(1, 12))

        story.append(Paragraph(
            "6. Medical Disclaimer",
            self.styles["SectionCustom"]
        ))

        story.append(Paragraph(
            "This report is generated for informational purposes "
            "only. It is not a medical diagnosis or a replacement "
            "for advice from a qualified healthcare professional.",
            self.styles["BodyCustom"]
        ))

        # 7 SIGNATURE PAGE

        story.append(PageBreak())

        story.append(Paragraph(
            "REPORT AUTHORIZATION",
            self.styles["ReportTitleCustom"]
        ))

        story.append(Spacer(1, 15))

        story.append(Paragraph(
            "Please sign below to acknowledge this report.",
            self.styles["BodyCustom"]
        ))

        story.append(Spacer(1, 35))

        story.append(KeepTogether([
            self.create_signature_section()
        ]))

        story.append(Spacer(1, 30))

        story.append(Paragraph(
            "Generated by Ayurvedic Diet Management System",
            self.styles["BodyCustom"]
        ))

        doc.build(
            story,
            onFirstPage=self.add_page_number,
            onLaterPages=self.add_page_number
        )

        if not file_path.exists() or file_path.stat().st_size == 0:
            raise RuntimeError(
                "PDF file was not generated correctly."
            )

        return {
            "file_path": str(file_path),
            "filename": filename
        }
