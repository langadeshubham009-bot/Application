"""
Notice PDF generation.

Kept in its own file, separate from co/services.py, because PDF layout
code (fonts, spacing, drawing coordinates) is a completely different
concern from batch/business logic — mixing them makes both harder to
read and test.
"""

import os
from datetime import datetime

from django.conf import settings
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.units import inch


def generate_notice_pdf(application, eligibility_detail) -> str:
    """
    Builds a simple notice PDF for one (Application, EligibilityDetail) pair
    and saves it under MEDIA_ROOT/notices/. Returns the relative URL
    (MEDIA_URL + path) to store in Notice.co_pdf_url.
    """
    notices_dir = os.path.join(settings.MEDIA_ROOT, "notices")
    os.makedirs(notices_dir, exist_ok=True)

    filename = f"{application.case_num}_{eligibility_detail.plan_name}_{eligibility_detail.ed_trace_id}.pdf"
    filepath = os.path.join(notices_dir, filename)

    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("Rhode Island Department of Health Services", styles["Title"]))
    story.append(Paragraph("Integrated Eligibility System — Notice", styles["Heading2"]))
    story.append(Spacer(1, 0.3 * inch))

    story.append(Paragraph(f"Date: {datetime.now().strftime('%B %d, %Y')}", styles["Normal"]))
    story.append(Paragraph(f"Case Number: {application.case_num}", styles["Normal"]))
    story.append(Paragraph(f"Citizen Name: {application.name}", styles["Normal"]))
    story.append(Spacer(1, 0.3 * inch))

    is_approved = eligibility_detail.plan_status == "APPROVED"
    heading = "Application Approved" if is_approved else "Application Denied"
    story.append(Paragraph(heading, styles["Heading2"]))
    story.append(Spacer(1, 0.15 * inch))

    rows = [["Plan", eligibility_detail.plan_name], ["Status", eligibility_detail.plan_status]]
    if is_approved:
        rows.append(["Benefit Amount", f"${eligibility_detail.benefit_amt}"])
        rows.append(["Eligibility Start", str(eligibility_detail.elig_start_date)])
        rows.append(["Eligibility End", str(eligibility_detail.elig_end_date)])
    else:
        rows.append(["Reason", eligibility_detail.denial_reason or "Did not meet plan criteria."])

    table = Table(rows, colWidths=[2 * inch, 3.5 * inch])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.whitesmoke),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(table)
    story.append(Spacer(1, 0.4 * inch))
    story.append(
        Paragraph(
            "If you have questions about this notice, please contact your nearest DHS office.",
            styles["Normal"],
        )
    )

    doc = SimpleDocTemplate(filepath, pagesize=letter)
    doc.build(story)

    return f"{settings.MEDIA_URL}notices/{filename}"