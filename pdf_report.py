"""Build a compact, printable class performance report."""

from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Flowable,
    LongTable,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


BLUE = colors.HexColor("#2563EB")
NAVY = colors.HexColor("#172554")
RED = colors.HexColor("#DC2626")
PALE_BLUE = colors.HexColor("#EFF6FF")
PALE_RED = colors.HexColor("#FEF2F2")
GRAY = colors.HexColor("#64748B")


class SubjectBarChart(Flowable):
    def __init__(self, values, width=170 * mm, height=62 * mm):
        super().__init__()
        self.values = values
        self.width = width
        self.height = height

    def draw(self):
        canvas = self.canv
        left, right = 32 * mm, self.width - 5 * mm
        top, bottom = self.height - 5 * mm, 8 * mm
        plot_width = right - left
        for tick in (0, 25, 50, 75, 100):
            x = left + plot_width * tick / 100
            canvas.setStrokeColor(colors.HexColor("#E2E8F0"))
            canvas.line(x, bottom, x, top)
            canvas.setFillColor(GRAY)
            canvas.setFont("Helvetica", 7)
            canvas.drawCentredString(x, bottom - 4 * mm, str(tick))
        row_height = (top - bottom) / max(len(self.values), 1)
        for index, (label, score) in enumerate(self.values):
            y = top - (index + 1) * row_height + row_height * 0.28
            canvas.setFillColor(NAVY)
            canvas.setFont("Helvetica", 8)
            canvas.drawRightString(left - 3 * mm, y + 1.5 * mm, str(label)[:19])
            canvas.setFillColor(BLUE if float(score) >= 40 else RED)
            canvas.roundRect(left, y, plot_width * max(0, min(float(score), 100)) / 100,
                             row_height * 0.48, 1.5 * mm, stroke=0, fill=1)
            canvas.setFillColor(NAVY)
            canvas.setFont("Helvetica-Bold", 8)
            canvas.drawString(left + plot_width * max(0, min(float(score), 100)) / 100 + 2 * mm,
                              y + 1.5 * mm, f"{float(score):.1f}")


class TrendLineChart(Flowable):
    def __init__(self, points, width=170 * mm, height=52 * mm):
        super().__init__()
        self.points = points
        self.width = width
        self.height = height

    def draw(self):
        canvas = self.canv
        left, right = 14 * mm, self.width - 8 * mm
        top, bottom = self.height - 5 * mm, 12 * mm
        values = [float(value) for _, value in self.points]
        low, high = min(0, min(values)), max(100, max(values))
        if high <= low:
            high = low + 1
        for tick in (0, 25, 50, 75, 100):
            if low <= tick <= high:
                y = bottom + (top - bottom) * (tick - low) / (high - low)
                canvas.setStrokeColor(colors.HexColor("#E2E8F0"))
                canvas.line(left, y, right, y)
                canvas.setFillColor(GRAY)
                canvas.setFont("Helvetica", 7)
                canvas.drawRightString(left - 2 * mm, y - 2, str(tick))
        coords = []
        for index, (label, value) in enumerate(self.points):
            x = left + (right - left) * index / max(len(self.points) - 1, 1)
            y = bottom + (top - bottom) * (float(value) - low) / (high - low)
            coords.append((x, y))
            canvas.setFillColor(NAVY)
            canvas.setFont("Helvetica", 7)
            canvas.drawCentredString(x, 2 * mm, str(label)[:16])
        canvas.setStrokeColor(BLUE)
        canvas.setLineWidth(2)
        for first, second in zip(coords, coords[1:]):
            canvas.line(first[0], first[1], second[0], second[1])
        canvas.setFillColor(RED)
        for x, y in coords:
            canvas.circle(x, y, 1.4 * mm, stroke=0, fill=1)


def build_pdf_report(summary, metrics, subject_stats, risk_rows, risk_rules, trend_points=None):
    """Return the finished PDF as bytes. Data is passed in by the dashboard."""
    output = BytesIO()
    page_width, _ = A4
    doc = SimpleDocTemplate(
        output, pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm,
        topMargin=20 * mm, bottomMargin=18 * mm, title="Student Performance Report",
        author="Student Performance Analyzer",
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="ReportTitle", parent=styles["Title"], textColor=NAVY,
                              fontName="Helvetica-Bold", fontSize=22, leading=27, alignment=TA_LEFT,
                              spaceAfter=5 * mm))
    styles.add(ParagraphStyle(name="Section", parent=styles["Heading2"], textColor=NAVY,
                              fontSize=13, leading=16, spaceBefore=5 * mm, spaceAfter=2 * mm))
    styles.add(ParagraphStyle(name="Body", parent=styles["BodyText"], textColor=NAVY,
                              fontSize=9, leading=13))
    styles.add(ParagraphStyle(name="Small", parent=styles["BodyText"], textColor=GRAY,
                              fontSize=8, leading=10))
    story = [
        Paragraph("Student Performance Report", styles["ReportTitle"]),
        Paragraph("Academic results, attendance and students who may need support", styles["Small"]),
        Spacer(1, 5 * mm),
        Paragraph("Class summary", styles["Section"]),
        Paragraph(escape(summary), styles["Body"]),
        Spacer(1, 4 * mm),
    ]
    metric_cells = [[Paragraph(f"<b>{label}</b><br/><font color='#2563EB' size='16'>{value}</font>", styles["Body"])
                     for label, value in metrics]]
    metric_table = Table(metric_cells, colWidths=[(page_width - 36 * mm) / max(len(metrics), 1)] * len(metrics))
    metric_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PALE_BLUE), ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#DBEAFE")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.white), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ]))
    story.extend([metric_table, Paragraph("Subject performance", styles["Section"]), SubjectBarChart([(name, mean) for name, mean, _ in subject_stats])])
    stats_table = [["Subject", "Mean mark", "Variance"]] + [[name, f"{mean:.2f}", f"{variance:.2f}"] for name, mean, variance in subject_stats]
    stat_table = Table(stats_table, colWidths=[65 * mm, 45 * mm, 45 * mm], repeatRows=1)
    stat_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLUE), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE_BLUE]),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#DBEAFE")), ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.extend([stat_table])
    if trend_points and len(trend_points) >= 2:
        story.extend([Paragraph("Class trend", styles["Section"]), TrendLineChart(trend_points)])
    story.extend([
        PageBreak(),
        Paragraph("At-risk rules", styles["Section"]),
        Paragraph(risk_rules, styles["Small"]),
        Paragraph("Students flagged for support", styles["Section"]),
    ])
    if risk_rows:
        risk_table_data = [["Student", "USN", "Average", "Attendance", "Reason"]]
        risk_table_data.extend([[Paragraph(escape(str(value)), styles["Small"]) for value in row] for row in risk_rows])
        risk_table = LongTable(risk_table_data, colWidths=[38 * mm, 27 * mm, 25 * mm, 27 * mm, 55 * mm], repeatRows=1)
        risk_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), RED), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [PALE_RED, colors.white]),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#FECACA")), ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("VALIGN", (0, 0), (-1, -1), "TOP"), ("PADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(risk_table)
    else:
        story.append(Paragraph("No students meet the configured at-risk rules.", styles["Body"]))

    def page_footer(canvas, _doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#DBEAFE"))
        canvas.line(18 * mm, 13 * mm, page_width - 18 * mm, 13 * mm)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(GRAY)
        canvas.drawString(18 * mm, 8 * mm, "Student Performance Analyzer")
        canvas.drawRightString(page_width - 18 * mm, 8 * mm, f"Page {_doc.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=page_footer, onLaterPages=page_footer)
    return output.getvalue()
