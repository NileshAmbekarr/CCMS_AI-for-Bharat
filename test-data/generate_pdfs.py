"""
JudgeAI CCMS — Synthetic Judgment PDF Generator
Creates realistic Indian High Court judgment PDFs using ReportLab.
These serve as demo data for the end-to-end pipeline test.
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch, cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)
from reportlab.lib import colors
import os

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "pdfs")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ─── Styles ────────────────────────────────────────────────────
styles = getSampleStyleSheet()

court_header_style = ParagraphStyle(
    "CourtHeader",
    parent=styles["Heading1"],
    fontSize=14,
    alignment=TA_CENTER,
    spaceAfter=6,
    fontName="Helvetica-Bold",
)

case_title_style = ParagraphStyle(
    "CaseTitle",
    parent=styles["Heading2"],
    fontSize=12,
    alignment=TA_CENTER,
    spaceAfter=12,
    fontName="Helvetica-Bold",
)

body_style = ParagraphStyle(
    "JudgmentBody",
    parent=styles["Normal"],
    fontSize=11,
    leading=16,
    alignment=TA_JUSTIFY,
    spaceAfter=8,
    fontName="Helvetica",
)

direction_style = ParagraphStyle(
    "Direction",
    parent=styles["Normal"],
    fontSize=11,
    leading=16,
    alignment=TA_JUSTIFY,
    spaceAfter=6,
    leftIndent=36,
    fontName="Helvetica",
)

bold_style = ParagraphStyle(
    "BoldLabel",
    parent=styles["Normal"],
    fontSize=11,
    fontName="Helvetica-Bold",
    spaceAfter=4,
)

date_style = ParagraphStyle(
    "DateStyle",
    parent=styles["Normal"],
    fontSize=10,
    alignment=TA_LEFT,
    spaceAfter=12,
    fontName="Helvetica",
)

# ─── Judgment 1: Urgent Environmental Compliance ────────────────
def generate_judgment_1():
    filepath = os.path.join(OUTPUT_DIR, "HC_WP_2024_12345_Environmental.pdf")
    doc = SimpleDocTemplate(filepath, pagesize=A4,
                            leftMargin=1.2*inch, rightMargin=1.2*inch,
                            topMargin=1*inch, bottomMargin=1*inch)
    story = []

    story.append(Paragraph("IN THE HIGH COURT OF BOMBAY", court_header_style))
    story.append(Paragraph("CIVIL APPELLATE JURISDICTION", court_header_style))
    story.append(Spacer(1, 12))
    story.append(Paragraph("Writ Petition No. 2024/12345", case_title_style))
    story.append(Spacer(1, 6))
    story.append(Paragraph("Date of Order: 15th April, 2026", date_style))
    story.append(Spacer(1, 12))

    # Parties
    story.append(Paragraph("<b>BETWEEN:</b>", bold_style))
    story.append(Spacer(1, 4))

    parties_data = [
        ["Maharashtra Pollution Control Board", "... Petitioner"],
        ["v/s", ""],
        ["Greenfield Industrial Estate Pvt. Ltd.\n& Ors.", "... Respondent(s)"],
    ]
    parties_table = Table(parties_data, colWidths=[4*inch, 1.5*inch])
    parties_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 11),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(parties_table)
    story.append(Spacer(1, 16))

    story.append(Paragraph("<b>CORAM: HON'BLE MR. JUSTICE A.K. DESHMUKH</b>", bold_style))
    story.append(Spacer(1, 12))

    # Body
    story.append(Paragraph(
        "This Writ Petition has been filed by the Maharashtra Pollution Control Board (hereinafter "
        "referred to as 'MPCB') seeking directions against the Respondent company for flagrant violations "
        "of environmental norms and discharge of untreated industrial effluents into the Ulhas River, "
        "causing severe water contamination in the downstream areas of Thane District.", body_style))

    story.append(Paragraph(
        "The Court has carefully examined the inspection reports dated 12th January 2026, 28th February "
        "2026, and 5th March 2026, submitted by the MPCB. The reports conclusively establish that the "
        "Respondent has been operating its chemical processing unit without a valid Consent to Operate "
        "(CTO) since December 2025. Further, the effluent treatment plant (ETP) installed at the premises "
        "has been found to be non-functional during all three inspections.", body_style))

    story.append(Paragraph(
        "The Respondent's counsel submitted that the company has already initiated steps to upgrade the "
        "ETP facility and has placed an order for a new membrane bioreactor system. However, this Court "
        "notes that the Respondent has failed to comply with the previous notices issued by MPCB on three "
        "separate occasions and has shown a pattern of deliberate non-compliance.", body_style))

    story.append(Spacer(1, 12))
    story.append(Paragraph("<b>ORDER AND DIRECTIONS:</b>", bold_style))
    story.append(Spacer(1, 6))

    story.append(Paragraph(
        "After hearing both parties and considering the material on record, this Court is of the considered "
        "opinion that immediate action is warranted to prevent further environmental damage. Accordingly, "
        "the following directions are issued:", body_style))

    story.append(Spacer(1, 6))

    directions = [
        ("i)", "The Respondent company shall immediately cease all manufacturing operations at the "
               "Greenfield Industrial Estate, Thane, until a valid Consent to Operate is obtained from "
               "MPCB. This direction shall take effect within <b>72 hours</b> of the pronouncement of this order."),
        ("ii)", "The Department of Environment, Government of Maharashtra, shall depute a team of "
                "environmental engineers to inspect the Respondent's ETP facility within <b>15 days</b> and submit "
                "a comprehensive technical report to this Court."),
        ("iii)", "The Respondent shall deposit a sum of Rs. 50,00,000/- (Rupees Fifty Lakhs) as an interim "
                 "environmental compensation with the MPCB within <b>30 days</b> from the date of this order, "
                 "failing which the District Collector, Thane, shall initiate recovery proceedings under the "
                 "Revenue Recovery Act."),
        ("iv)", "The Central Pollution Control Board (CPCB) is directed to conduct an independent assessment "
                "of the water quality of Ulhas River in the stretch between Badlapur and Dombivli and file "
                "a status report before this Court within <b>45 days</b>."),
    ]

    for num, text in directions:
        story.append(Paragraph(f"<b>{num}</b> {text}", direction_style))
        story.append(Spacer(1, 4))

    story.append(Spacer(1, 12))
    story.append(Paragraph(
        "The matter is listed for further hearing on 1st June, 2026. All parties are directed to file "
        "compliance affidavits before the next date of hearing.", body_style))

    story.append(Spacer(1, 24))
    story.append(Paragraph("Sd/-", date_style))
    story.append(Paragraph("<b>(Justice A.K. Deshmukh)</b>", bold_style))
    story.append(Paragraph("Judge, High Court of Bombay", date_style))

    doc.build(story)
    print(f"[OK] Generated: {filepath}")
    return filepath


# ─── Judgment 2: Watch - RTI Compliance ────────────────────────
def generate_judgment_2():
    filepath = os.path.join(OUTPUT_DIR, "HC_WP_2025_6789_RTI_Compliance.pdf")
    doc = SimpleDocTemplate(filepath, pagesize=A4,
                            leftMargin=1.2*inch, rightMargin=1.2*inch,
                            topMargin=1*inch, bottomMargin=1*inch)
    story = []

    story.append(Paragraph("IN THE HIGH COURT OF DELHI", court_header_style))
    story.append(Paragraph("AT NEW DELHI", court_header_style))
    story.append(Spacer(1, 12))
    story.append(Paragraph("Writ Petition (Civil) No. 6789/2025", case_title_style))
    story.append(Spacer(1, 6))
    story.append(Paragraph("Date of Order: 22nd April, 2026", date_style))
    story.append(Spacer(1, 12))

    story.append(Paragraph("<b>BETWEEN:</b>", bold_style))
    story.append(Spacer(1, 4))

    parties_data = [
        ["Rajesh Kumar Gupta", "... Petitioner"],
        ["v/s", ""],
        ["Department of Urban Development,\nGovt. of NCT of Delhi & Anr.", "... Respondent(s)"],
    ]
    parties_table = Table(parties_data, colWidths=[4*inch, 1.5*inch])
    parties_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 11),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(parties_table)
    story.append(Spacer(1, 16))

    story.append(Paragraph("<b>CORAM: HON'BLE MS. JUSTICE PRIYA SINGH</b>", bold_style))
    story.append(Spacer(1, 12))

    story.append(Paragraph(
        "The Petitioner, a senior citizen and resident of Dwarka Sector 12, New Delhi, has approached "
        "this Court seeking enforcement of his right to information under the Right to Information Act, "
        "2005. The Petitioner filed an RTI application dated 15th November 2025 with the Department of "
        "Urban Development seeking information regarding the Master Plan of Delhi 2041 and the proposed "
        "land use changes affecting residential zones in Dwarka.", body_style))

    story.append(Paragraph(
        "Despite the statutory requirement under Section 7(1) of the RTI Act to furnish information "
        "within 30 days, the Public Information Officer (PIO) of the Department failed to respond. "
        "The First Appellate Authority also did not dispose of the appeal filed on 20th December 2025 "
        "within the prescribed time limit.", body_style))

    story.append(Paragraph(
        "The Respondent Department's counsel submitted that the delay was due to the voluminous nature "
        "of the documents requested and the ongoing restructuring of the Department. This Court finds "
        "this explanation unsatisfactory. The RTI Act mandates time-bound disclosure, and administrative "
        "convenience cannot override the citizen's fundamental right to information.", body_style))

    story.append(Spacer(1, 12))
    story.append(Paragraph("<b>ORDER AND DIRECTIONS:</b>", bold_style))
    story.append(Spacer(1, 6))

    directions = [
        ("1.", "The Department of Urban Development, Govt. of NCT of Delhi, is directed to provide "
               "complete information as sought in the RTI application dated 15th November 2025 within "
               "<b>21 days</b> from the date of this order."),
        ("2.", "The Central Information Commission shall examine whether the delay constitutes a "
               "pattern of non-compliance by the Department and consider appropriate action against the "
               "defaulting PIO under Section 20 of the RTI Act."),
        ("3.", "The Department shall pay a compensation of Rs. 25,000/- to the Petitioner for the "
               "unreasonable delay and mental agony caused, within <b>30 days</b>."),
        ("4.", "The Chief Secretary, GNCTD, shall issue a circular within <b>60 days</b> directing "
               "all departments to strictly comply with the timelines prescribed under the RTI Act and "
               "to appoint dedicated PIOs who are adequately trained."),
    ]

    for num, text in directions:
        story.append(Paragraph(f"<b>{num}</b> {text}", direction_style))
        story.append(Spacer(1, 4))

    story.append(Spacer(1, 12))
    story.append(Paragraph(
        "The petition is disposed of with the above directions. Liberty is granted to the Petitioner "
        "to approach this Court in case of continued non-compliance.", body_style))

    story.append(Spacer(1, 24))
    story.append(Paragraph("Sd/-", date_style))
    story.append(Paragraph("<b>(Justice Priya Singh)</b>", bold_style))
    story.append(Paragraph("Judge, High Court of Delhi", date_style))

    doc.build(story)
    print(f"[OK] Generated: {filepath}")
    return filepath


# ─── Judgment 3: Normal - Service Matter ───────────────────────
def generate_judgment_3():
    filepath = os.path.join(OUTPUT_DIR, "HC_WA_2026_345_Service_Matter.pdf")
    doc = SimpleDocTemplate(filepath, pagesize=A4,
                            leftMargin=1.2*inch, rightMargin=1.2*inch,
                            topMargin=1*inch, bottomMargin=1*inch)
    story = []

    story.append(Paragraph("IN THE HIGH COURT OF KARNATAKA", court_header_style))
    story.append(Paragraph("AT BENGALURU", court_header_style))
    story.append(Spacer(1, 12))
    story.append(Paragraph("Writ Appeal No. 345/2026", case_title_style))
    story.append(Spacer(1, 6))
    story.append(Paragraph("Date of Order: 28th April, 2026", date_style))
    story.append(Spacer(1, 12))

    story.append(Paragraph("<b>BETWEEN:</b>", bold_style))
    story.append(Spacer(1, 4))

    parties_data = [
        ["State of Karnataka,\nDepartment of Education", "... Appellant"],
        ["v/s", ""],
        ["Dr. Sunita Reddy", "... Respondent"],
    ]
    parties_table = Table(parties_data, colWidths=[4*inch, 1.5*inch])
    parties_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 11),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(parties_table)
    story.append(Spacer(1, 16))

    story.append(Paragraph(
        "<b>CORAM: HON'BLE MR. JUSTICE N. RAGHAVENDRA RAO</b><br/>"
        "<b>AND HON'BLE MS. JUSTICE LAKSHMI NARAYANAMMA</b>", bold_style))
    story.append(Spacer(1, 12))

    story.append(Paragraph(
        "This Writ Appeal has been filed by the State of Karnataka, Department of Education, challenging "
        "the order dated 10th January 2026 passed by the learned Single Judge in Writ Petition No. "
        "8901/2024, whereby the learned Single Judge directed the State to reinstate Dr. Sunita Reddy "
        "to the post of Associate Professor in the Department of Microbiology, Government Medical "
        "College, Mysuru, with full back wages.", body_style))

    story.append(Paragraph(
        "The Respondent was terminated from service on 15th March 2023 on grounds of alleged misconduct. "
        "The learned Single Judge found that the departmental inquiry was vitiated by procedural "
        "irregularities, including the denial of opportunity to cross-examine the key witnesses and the "
        "non-supply of relied upon documents. The Inquiry Officer was also found to have acted in a "
        "biased manner.", body_style))

    story.append(Paragraph(
        "This Court has carefully perused the records of the departmental inquiry and the findings of "
        "the learned Single Judge. We are in agreement with the learned Single Judge that the inquiry "
        "was conducted in violation of the principles of natural justice. The appeal is devoid of merit.", 
        body_style))

    story.append(Spacer(1, 12))
    story.append(Paragraph("<b>ORDER:</b>", bold_style))
    story.append(Spacer(1, 6))

    directions = [
        ("(a)", "The Writ Appeal is dismissed. The order of the learned Single Judge dated 10th January "
                "2026 is upheld in its entirety."),
        ("(b)", "The Department of Education, Government of Karnataka, shall reinstate Dr. Sunita Reddy "
                "to the post of Associate Professor within <b>30 days</b> from the date of this order."),
        ("(c)", "The Respondent shall be entitled to full back wages from the date of termination (15th "
                "March 2023) to the date of reinstatement, to be calculated and disbursed within <b>90 days</b>."),
        ("(d)", "The Department of Personnel and Administrative Reforms shall review the conduct of the "
                "Inquiry Officer and take appropriate disciplinary action if warranted, within <b>120 days</b>."),
    ]

    for num, text in directions:
        story.append(Paragraph(f"<b>{num}</b> {text}", direction_style))
        story.append(Spacer(1, 4))

    story.append(Spacer(1, 12))
    story.append(Paragraph(
        "No order as to costs. All pending applications, if any, stand disposed of.", body_style))

    story.append(Spacer(1, 24))
    story.append(Paragraph("Sd/-&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
                           "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Sd/-", date_style))
    story.append(Paragraph(
        "<b>(Justice N. Raghavendra Rao)&nbsp;&nbsp;&nbsp;&nbsp;(Justice Lakshmi Narayanamma)</b>",
        bold_style))
    story.append(Paragraph("Division Bench, High Court of Karnataka", date_style))

    doc.build(story)
    print(f"[OK] Generated: {filepath}")
    return filepath


if __name__ == "__main__":
    print("=" * 60)
    print("  JudgeAI CCMS - Generating Synthetic Judgment PDFs")
    print("=" * 60)
    generate_judgment_1()  # Urgent - Environmental
    generate_judgment_2()  # Watch - RTI
    generate_judgment_3()  # Normal - Service Matter
    print("=" * 60)
    print(f"  All PDFs saved to: {OUTPUT_DIR}")
    print("=" * 60)
