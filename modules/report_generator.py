
from io import BytesIO
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)


def generate_pdf_report(results):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=22,
        leading=28,
        textColor=colors.HexColor("#12304A"),
        alignment=TA_CENTER,
        spaceAfter=8
    )

    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#64748B"),
        alignment=TA_CENTER,
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#12304A"),
        spaceBefore=12,
        spaceAfter=8
    )

    normal_style = styles["BodyText"]

    story = []

    # ----------------------------------
    # REPORT HEADER
    # ----------------------------------

    story.append(
        Paragraph("RETAIL VISION AI", title_style)
    )

    story.append(
        Paragraph(
            "SMART RETAIL INTELLIGENCE REPORT",
            subtitle_style
        )
    )

    story.append(HRFlowable(
        width="100%",
        color=colors.HexColor("#2563EB"),
        thickness=2
    ))

    story.append(Spacer(1, 12))

    generated_at = datetime.now().strftime(
        "%d %B %Y | %I:%M %p"
    )

    story.append(
        Paragraph(
            f"<b>Report Generated:</b> {generated_at}",
            normal_style
        )
    )

    story.append(Spacer(1, 15))

    # ----------------------------------
    # OVERALL SUMMARY
    # ----------------------------------

    story.append(
        Paragraph("1. Overall Performance", heading_style)
    )

    zones = results.get("zones", {})

    total_footfall = results.get("total_footfall", 0)

    dwell_values = [
        data.get("average_dwell_seconds", 0)
        for data in zones.values()
        if data.get("unique_visitors", 0) > 0
    ]

    average_dwell = (
        sum(dwell_values) / len(dwell_values)
        if dwell_values else 0
    )

    summary_data = [
        ["Metric", "Result"],
        ["Total Footfall", str(total_footfall)],
        ["Zones Analyzed", str(len(zones))],
        ["Average Zone Dwell Time", f"{average_dwell:.2f} seconds"]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[85 * mm, 75 * mm]
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#12304A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F1F5F9")),
        ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor("#1E293B")),
        ("PADDING", (0, 0), (-1, -1), 9),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))

    story.append(summary_table)

    story.append(Spacer(1, 18))

    # ----------------------------------
    # ZONE PERFORMANCE
    # ----------------------------------

    story.append(
        Paragraph("2. Zone-wise Performance", heading_style)
    )

    zone_data = [
        [
            "Zone Name",
            "Unique Visitors",
            "Avg. Dwell (sec)",
            "Total Dwell (sec)"
        ]
    ]

    for name, data in zones.items():

        zone_data.append([
            str(name),
            str(data.get("unique_visitors", 0)),
            f"{data.get('average_dwell_seconds', 0):.2f}",
            f"{data.get('total_dwell_seconds', 0):.2f}"
        ])

    zone_table = Table(
        zone_data,
        colWidths=[42 * mm, 36 * mm, 42 * mm, 42 * mm],
        repeatRows=1
    )

    zone_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#12304A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F8FAFC")),
        ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor("#1E293B")),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))

    story.append(zone_table)

    story.append(Spacer(1, 18))

    # ----------------------------------
    # METHODOLOGY
    # ----------------------------------

    story.append(
        Paragraph("3. Methodology and Notes", heading_style)
    )

    notes = [
        "Person detection is performed using YOLOv8.",
        "ByteTrack assigns tracking IDs to detected persons.",
        "Footfall is estimated using unique tracking IDs.",
        "Zone visitor counts represent unique tracking IDs observed inside each zone.",
        "Dwell time is estimated from the number of observed frames inside each zone divided by the video FPS."
    ]

    for note in notes:
        story.append(
            Paragraph(f"&bull; {note}", normal_style)
        )
        story.append(Spacer(1, 5))

    story.append(Spacer(1, 12))

    story.append(
        Paragraph(
            "<b>Important:</b> Results are computer-vision estimates. "
            "Tracking interruptions, occlusion and ID changes may affect "
            "visitor counts and dwell-time accuracy. Unique tracking IDs "
            "should not be treated as verified individual customer identities.",
            normal_style
        )
    )

    story.append(Spacer(1, 20))

    story.append(HRFlowable(
        width="100%",
        color=colors.HexColor("#CBD5E1"),
        thickness=1
    ))

    story.append(Spacer(1, 8))

    story.append(
        Paragraph(
            "Generated by Retail Vision AI | Smart Retail Intelligence System",
            subtitle_style
        )
    )

    document.build(story)

    pdf_data = buffer.getvalue()
    buffer.close()

    return pdf_data
