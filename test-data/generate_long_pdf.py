"""
JudgeAI CCMS — Long Judgment PDF Generator
Creates a realistic 8-10 page High Court judgment to test:
  - Chunked extraction for large PDFs
  - Multi-page PDF viewer navigation
  - Complex directive extraction spanning multiple pages
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
)
import os

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "pdfs")
os.makedirs(OUTPUT_DIR, exist_ok=True)

styles = getSampleStyleSheet()

header_style = ParagraphStyle(
    "CourtHeader", parent=styles["Heading1"],
    fontSize=14, alignment=TA_CENTER, spaceAfter=6, fontName="Helvetica-Bold",
)
sub_header = ParagraphStyle(
    "SubHeader", parent=styles["Heading2"],
    fontSize=12, alignment=TA_CENTER, spaceAfter=12, fontName="Helvetica-Bold",
)
body = ParagraphStyle(
    "Body", parent=styles["Normal"],
    fontSize=11, leading=16, alignment=TA_JUSTIFY, spaceAfter=8, fontName="Helvetica",
)
bold_body = ParagraphStyle(
    "BoldBody", parent=body, fontName="Helvetica-Bold",
)
direction_style = ParagraphStyle(
    "Direction", parent=body, leftIndent=36, spaceAfter=12,
)
section_heading = ParagraphStyle(
    "SectionHeading", parent=styles["Heading3"],
    fontSize=12, spaceAfter=8, spaceBefore=16, fontName="Helvetica-Bold",
)


def generate_long_judgment():
    """Generate a realistic 8-10 page Delhi HC land acquisition judgment."""
    filepath = os.path.join(OUTPUT_DIR, "HC_WP_2025_4521_Land_Acquisition.pdf")
    doc = SimpleDocTemplate(filepath, pagesize=A4,
                            leftMargin=1*inch, rightMargin=1*inch,
                            topMargin=0.8*inch, bottomMargin=0.8*inch)
    story = []

    # ── Page 1: Court Header ──
    story.append(Paragraph("IN THE HIGH COURT OF DELHI", header_style))
    story.append(Paragraph("AT NEW DELHI", header_style))
    story.append(Spacer(1, 16))
    story.append(Paragraph("Writ Petition (Civil) No. 4521/2025", sub_header))
    story.append(Spacer(1, 8))
    story.append(Paragraph("Date of Order: 15th March, 2026", body))
    story.append(Spacer(1, 16))

    story.append(Paragraph("BETWEEN:", bold_body))
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "Shri Ramesh Chandra Verma & Others &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;... Petitioner(s)",
        body
    ))
    story.append(Paragraph("v/s", ParagraphStyle("vs", parent=body, alignment=TA_CENTER)))
    story.append(Paragraph(
        "Union of India through Ministry of Housing & Urban Affairs, "
        "Delhi Development Authority, Land Acquisition Collector (North-West District) "
        "& Anr. &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;... Respondent(s)",
        body
    ))
    story.append(Spacer(1, 16))
    story.append(Paragraph("CORAM: HON'BLE MR. JUSTICE SURESH KUMAR KAIT", bold_body))
    story.append(Paragraph("HON'BLE MS. JUSTICE NEENA BANSAL KRISHNA", bold_body))
    story.append(Spacer(1, 16))

    # ── Pages 2-3: Facts of the Case ──
    story.append(Paragraph("JUDGMENT", section_heading))
    story.append(Paragraph(
        "1. The Petitioners, who are residents of Village Mundka, North-West Delhi, have "
        "approached this Court seeking enforcement of their fundamental rights under Articles "
        "14, 19(1)(g), and 21 of the Constitution of India. The petition challenges the land "
        "acquisition proceedings initiated by the Delhi Development Authority (hereinafter "
        "referred to as 'DDA') under the Right to Fair Compensation and Transparency in Land "
        "Acquisition, Rehabilitation and Resettlement Act, 2013 (hereinafter referred to as "
        "'LARR Act, 2013').", body
    ))
    story.append(Paragraph(
        "2. The factual matrix of the case is as follows: The Petitioners are the registered "
        "owners of agricultural land measuring approximately 12.5 acres situated in Khasra "
        "Nos. 234, 235, 237, and 241 of Village Mundka, Delhi. The said land has been in "
        "possession of the Petitioners' families for over four generations, and they have been "
        "cultivating the land and deriving their livelihood from agriculture and related "
        "activities.", body
    ))
    story.append(Paragraph(
        "3. On 15th June 2024, the DDA issued a preliminary notification under Section 11 of "
        "the LARR Act, 2013, proposing the acquisition of the Petitioners' land for the stated "
        "purpose of 'planned development of the Mundka Urban Extension Project Phase-III'. "
        "The notification was published in the Official Gazette on 20th June 2024 and in two "
        "daily newspapers, namely 'The Hindustan Times' and 'Navbharat Times', on 22nd June 2024.",
        body
    ))
    story.append(Paragraph(
        "4. The Petitioners submit that they were not given adequate opportunity to file "
        "objections as mandated under Section 15 of the LARR Act, 2013. The notice purportedly "
        "served upon the Petitioners was addressed to an incorrect address, and the Petitioners "
        "became aware of the acquisition proceedings only when representatives of the DDA "
        "arrived at their land for conducting a survey on 5th September 2024.", body
    ))
    story.append(Paragraph(
        "5. The Petitioners filed their objections on 10th September 2024, which were rejected "
        "by the Land Acquisition Collector on the ground that the objection period had expired. "
        "The Petitioners thereafter filed a representation to the Lieutenant Governor of Delhi "
        "on 25th September 2024, which also did not yield any positive result.", body
    ))
    story.append(Paragraph(
        "6. Aggrieved by the aforesaid actions, the Petitioners filed the present Writ Petition "
        "on 15th October 2025, seeking the following reliefs:", body
    ))
    story.append(Paragraph(
        "(a) A Writ of Certiorari quashing the notification dated 15th June 2024 issued under "
        "Section 11 of the LARR Act, 2013;", direction_style
    ))
    story.append(Paragraph(
        "(b) A Writ of Mandamus directing the Respondents to consider the Petitioners' "
        "objections on merits;", direction_style
    ))
    story.append(Paragraph(
        "(c) A direction to the Respondents to conduct a fresh Social Impact Assessment (SIA) "
        "as mandated under Section 4 of the LARR Act, 2013;", direction_style
    ))
    story.append(Paragraph(
        "(d) Any other relief that this Hon'ble Court deems fit and proper in the facts and "
        "circumstances of the case.", direction_style
    ))

    # ── Pages 3-5: Arguments ──
    story.append(Paragraph("SUBMISSIONS OF THE PETITIONERS", section_heading))
    story.append(Paragraph(
        "7. Learned Senior Counsel for the Petitioners, Shri Arvind Datar, submitted that the "
        "land acquisition proceedings are vitiated by fundamental procedural irregularities. He "
        "contended that the Social Impact Assessment (SIA) study, which is a mandatory "
        "precondition under Section 4 of the LARR Act, 2013, was conducted in a perfunctory "
        "manner and did not comply with the statutory requirements. The SIA report failed to "
        "assess the impact on the livelihood of the affected families and did not consider "
        "alternative sites as required under Section 4(4)(d) of the Act.", body
    ))
    story.append(Paragraph(
        "8. It was further submitted that the consent of the affected families was not obtained "
        "as mandated under Section 2(2) of the LARR Act, 2013, for acquisitions by private "
        "entities. The Petitioners argued that the DDA, while being a statutory body, was "
        "acquiring the land substantially for the benefit of private real estate developers "
        "who had been allotted portions of the project area.", body
    ))
    story.append(Paragraph(
        "9. Reliance was placed on the judgment of the Supreme Court in Indore Development "
        "Authority v. Manoharlal (2020) 8 SCC 129, wherein it was held that the provisions "
        "of the LARR Act, 2013 must be strictly complied with, and any deviation from the "
        "prescribed procedure would render the acquisition proceedings void ab initio.", body
    ))
    story.append(Paragraph(
        "10. The Petitioners also drew attention to the fact that the compensation offered "
        "at Rs. 2,400 per square yard was grossly inadequate, considering that the prevailing "
        "market rate in the area ranged from Rs. 15,000 to Rs. 22,000 per square yard as per "
        "the Ready Reckoner rates published by the Sub-Registrar's office.", body
    ))

    story.append(Paragraph("SUBMISSIONS OF THE RESPONDENTS", section_heading))
    story.append(Paragraph(
        "11. The learned Additional Solicitor General, appearing for Respondent No. 1, and "
        "the Standing Counsel for the DDA submitted that the acquisition proceedings were "
        "carried out in strict compliance with the provisions of the LARR Act, 2013. It was "
        "contended that the SIA study was conducted by a recognized independent agency and "
        "that all statutory requirements were duly fulfilled.", body
    ))
    story.append(Paragraph(
        "12. With regard to the notice, the Respondents submitted that the notice was served "
        "at the address as reflected in the revenue records, and it was the Petitioners' "
        "responsibility to update their address with the concerned authority. The Respondents "
        "further submitted that the objection period is statutory and cannot be extended at "
        "the discretion of the authorities.", body
    ))
    story.append(Paragraph(
        "13. The Respondents relied upon the judgment of the Supreme Court in State of "
        "Haryana v. Mukesh Kumar (2011) 10 SCC 404, to argue that the Court should not "
        "interfere with the policy decisions of the State regarding land acquisition for "
        "public purpose.", body
    ))
    story.append(Paragraph(
        "14. It was further submitted that the project in question, namely the Mundka Urban "
        "Extension Phase-III, is a matter of public interest aimed at providing affordable "
        "housing to nearly 50,000 families belonging to the economically weaker sections of "
        "society. The Respondents argued that the rights of the individual must yield to the "
        "larger public interest.", body
    ))

    # ── Pages 5-7: Court's Analysis ──
    story.append(Paragraph("ANALYSIS AND FINDINGS OF THE COURT", section_heading))
    story.append(Paragraph(
        "15. We have heard the learned counsel for the parties at length and have carefully "
        "perused the record. The following issues arise for our consideration:", body
    ))
    story.append(Paragraph(
        "(i) Whether the SIA study conducted under Section 4 of the LARR Act, 2013 suffers "
        "from any legal infirmity?", direction_style
    ))
    story.append(Paragraph(
        "(ii) Whether the notice of acquisition was properly served upon the Petitioners?",
        direction_style
    ))
    story.append(Paragraph(
        "(iii) Whether the compensation offered is fair and adequate?", direction_style
    ))
    story.append(Paragraph(
        "(iv) Whether the acquisition is for a genuine public purpose?", direction_style
    ))

    story.append(Paragraph(
        "16. Regarding Issue (i) — Social Impact Assessment: After a careful examination of "
        "the SIA report placed on record, we find that the report is deficient in several "
        "material respects. The report does not contain an assessment of the impact on the "
        "livelihoods of the 47 families who are dependent on the land for their sustenance. "
        "Section 4(4)(d) specifically requires that the SIA study must examine whether the "
        "extent of land proposed for acquisition is the absolute bare minimum needed for "
        "the project, and whether alternative sites have been explored. The SIA report is "
        "conspicuously silent on both these mandatory requirements.", body
    ))
    story.append(Paragraph(
        "17. The Supreme Court in Pune Municipal Corporation v. Harakchand Misirimal Solanki "
        "(2014) 3 SCC 183 has held that the SIA study is the foundation of the entire "
        "acquisition process, and any deficiency in the SIA study goes to the root of the "
        "matter and cannot be treated as a mere irregularity.", body
    ))
    story.append(Paragraph(
        "18. Regarding Issue (ii) — Service of Notice: The record reveals that the notice "
        "was sent to an address that the Petitioners had vacated more than three years prior "
        "to the notification. The revenue records clearly reflect the Petitioners' current "
        "address, and the failure of the authorities to verify the correct address before "
        "serving notice constitutes a violation of the principles of natural justice. The "
        "right to be heard is a fundamental tenet of our jurisprudence, and it cannot be "
        "defeated by clerical negligence.", body
    ))
    story.append(Paragraph(
        "19. Regarding Issue (iii) — Compensation: The compensation determined at Rs. 2,400 "
        "per square yard is manifestly unjust. The Collector is mandated under Section 26 of "
        "the LARR Act, 2013 to determine the market value of the land based on the higher of "
        "the minimum land value specified in the Indian Stamp Act or the average sale price "
        "of similar type of land in the nearest village or nearest vicinity. The record shows "
        "that multiple transactions in the vicinity have been registered at rates between "
        "Rs. 15,000 to Rs. 22,000 per square yard in the preceding three years, which were "
        "inexplicably not considered.", body
    ))
    story.append(Paragraph(
        "20. Regarding Issue (iv) — Public Purpose: While we acknowledge that providing "
        "affordable housing is indeed a public purpose within the meaning of Section 2(1) of "
        "the LARR Act, 2013, the allocation of 40% of the project area to private developers "
        "for commercial exploitation raises serious questions about the bona fides of the "
        "acquisition. A public purpose must not serve as a facade for what is essentially a "
        "commercially driven enterprise benefiting private interests.", body
    ))
    story.append(Paragraph(
        "21. The Hon'ble Supreme Court in the landmark decision of K.T. Plantation Pvt. Ltd. "
        "v. State of Karnataka (2011) 9 SCC 1, has categorically held that the power of "
        "eminent domain cannot be exercised in a manner that is arbitrary, unreasonable, or "
        "disproportionate to the stated public purpose. The Court must examine the real purpose "
        "behind the acquisition and not merely accept the Government's characterization at "
        "face value.", body
    ))

    # ── Pages 7-8: Directions ──
    story.append(Paragraph("ORDER AND DIRECTIONS", section_heading))
    story.append(Paragraph(
        "22. In view of the foregoing analysis and findings, this Court passes the following "
        "Order and Directions:", body
    ))
    story.append(Paragraph(
        "<b>Direction 1:</b> The notification dated 15th June 2024 issued under Section 11 "
        "of the LARR Act, 2013 for the acquisition of the Petitioners' land in Khasra Nos. "
        "234, 235, 237, and 241 of Village Mundka, Delhi, is hereby <b>quashed and set aside</b> "
        "on account of non-compliance with the mandatory provisions of the Act.",
        direction_style
    ))
    story.append(Paragraph(
        "<b>Direction 2:</b> The Delhi Development Authority is directed to conduct a <b>fresh "
        "Social Impact Assessment study</b> in strict compliance with Section 4 of the LARR "
        "Act, 2013, through an independent agency approved by the appropriate Government, "
        "within a period of <b>90 days</b> from the date of this order. The SIA study must "
        "specifically address the impact on livelihoods and explore alternative sites.",
        direction_style
    ))
    story.append(Paragraph(
        "<b>Direction 3:</b> The Land Acquisition Collector (North-West District) is directed "
        "to <b>redetermine the compensation</b> for the acquired land in accordance with "
        "Section 26 of the LARR Act, 2013, taking into account the prevailing market rates "
        "as reflected in the Sub-Registrar's records. The revised compensation shall be "
        "communicated to the Petitioners within <b>60 days</b> from the date of this order.",
        direction_style
    ))
    story.append(Paragraph(
        "<b>Direction 4:</b> The DDA shall ensure that <b>proper notice</b> is served upon all "
        "affected landowners at their correct addresses as reflected in the latest revenue "
        "records, and shall provide a minimum period of <b>60 days</b> for filing objections, "
        "in compliance with Section 15 of the LARR Act, 2013.", direction_style
    ))
    story.append(Paragraph(
        "<b>Direction 5:</b> The Ministry of Housing & Urban Affairs shall constitute a "
        "<b>Review Committee</b> comprising a retired High Court Judge, a representative of "
        "the affected landowners, and a senior official of the DDA to oversee the fresh "
        "acquisition proceedings and ensure compliance with this Court's directions. The "
        "Committee shall be constituted within <b>30 days</b> of this order and shall submit "
        "quarterly progress reports to this Court.", direction_style
    ))
    story.append(Paragraph(
        "<b>Direction 6:</b> The Respondents are directed to pay <b>interim compensation</b> "
        "of Rs. 10,000 per square yard (being the conservative estimate of the market value) "
        "to the Petitioners within <b>45 days</b> of this order, pending the final "
        "determination of compensation under Direction 3. The balance, if any, shall be paid "
        "with 9% per annum interest from the date of the initial notification.",
        direction_style
    ))
    story.append(Paragraph(
        "<b>Direction 7:</b> The DDA is further directed to file a <b>compliance affidavit</b> "
        "before this Court within <b>120 days</b> from today, detailing the steps taken to "
        "implement each of the directions contained in this order.", direction_style
    ))

    story.append(Spacer(1, 24))
    story.append(Paragraph(
        "23. The Writ Petition is disposed of in the above terms. All pending applications, "
        "if any, stand disposed of. No order as to costs.", body
    ))
    story.append(Spacer(1, 24))
    story.append(Paragraph(
        "24. A copy of this judgment shall be sent to the Chief Secretary, Government of NCT "
        "of Delhi, the Vice-Chairman, DDA, and the Land Acquisition Collector, North-West "
        "District, for necessary compliance.", body
    ))
    story.append(Spacer(1, 48))
    story.append(Paragraph(
        "(SURESH KUMAR KAIT) &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; (NEENA BANSAL KRISHNA)",
        bold_body
    ))
    story.append(Paragraph(
        "JUDGE &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "JUDGE",
        body
    ))
    story.append(Paragraph("15th March, 2026", body))

    doc.build(story)
    print(f"✅ Generated: {filepath}")
    return filepath


def generate_scanned_style_pdf():
    """
    Generate a PDF that simulates a 'scanned' document by using image-rendered text.
    This tests the OCR detection logic — PyMuPDF should detect low extractable text.
    
    NOTE: This creates a PDF with text rendered as images (rasterized pages),
    which forces the OCR pipeline to kick in.
    """
    import fitz  # PyMuPDF

    # First create a normal PDF
    normal_path = os.path.join(OUTPUT_DIR, "_temp_normal.pdf")
    doc = SimpleDocTemplate(normal_path, pagesize=A4,
                            leftMargin=1*inch, rightMargin=1*inch)
    story = []

    story.append(Paragraph("IN THE HIGH COURT OF BOMBAY", header_style))
    story.append(Paragraph("AT MUMBAI", header_style))
    story.append(Spacer(1, 16))
    story.append(Paragraph("Criminal Appeal No. 891/2025", sub_header))
    story.append(Paragraph("Date of Order: 28th February, 2026", body))
    story.append(Spacer(1, 16))
    story.append(Paragraph("BETWEEN:", bold_body))
    story.append(Paragraph(
        "State of Maharashtra through Anti-Corruption Bureau "
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;... Appellant", body
    ))
    story.append(Paragraph("v/s", ParagraphStyle("vs2", parent=body, alignment=TA_CENTER)))
    story.append(Paragraph(
        "Shri Prakash Damodar Patil, IAS (Retd.) "
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;... Respondent", body
    ))
    story.append(Spacer(1, 16))
    story.append(Paragraph("CORAM: HON'BLE MR. JUSTICE A.S. CHANDURKAR", bold_body))
    story.append(Spacer(1, 12))
    story.append(Paragraph("JUDGMENT", section_heading))
    story.append(Paragraph(
        "1. This criminal appeal is directed against the judgment and order of the Special "
        "Court (Prevention of Corruption Act), Mumbai, dated 10th November 2024, whereby the "
        "learned Special Judge acquitted the Respondent of all charges framed under Sections "
        "7, 13(1)(d) read with 13(2) of the Prevention of Corruption Act, 1988.", body
    ))
    story.append(Paragraph(
        "2. The prosecution case, in brief, is that the Respondent, while serving as the "
        "District Collector of Pune District during the period 2018-2020, accumulated assets "
        "disproportionate to his known sources of income to the tune of Rs. 4.72 Crore.", body
    ))
    story.append(Paragraph(
        "3. After hearing the submissions of both parties and examining the evidence on record, "
        "this Court finds merit in the appeal. The Special Court failed to properly appreciate "
        "the documentary evidence establishing the disproportionate assets.", body
    ))
    story.append(Paragraph("ORDER AND DIRECTIONS", section_heading))
    story.append(Paragraph(
        "1. The judgment of acquittal passed by the Special Court is hereby set aside.",
        direction_style
    ))
    story.append(Paragraph(
        "2. The matter is remanded to the Special Court for fresh trial on all charges within "
        "180 days from the date of this order.", direction_style
    ))
    story.append(Paragraph(
        "3. The Respondent shall surrender before the Special Court within 30 days and his "
        "bail application shall be considered afresh.", direction_style
    ))
    story.append(Paragraph(
        "4. The Anti-Corruption Bureau shall preserve all original documents and electronic "
        "evidence in sealed covers to be produced before the Special Court.", direction_style
    ))

    doc.build(story)

    # Now convert to image-based PDF (simulating scanned document)
    scanned_path = os.path.join(OUTPUT_DIR, "HC_CA_2025_891_Corruption_Scanned.pdf")
    normal_doc = fitz.open(normal_path)
    scanned_doc = fitz.open()

    for page in normal_doc:
        # Render page as image at 200 DPI (lower quality = more realistic scanned look)
        mat = fitz.Matrix(200 / 72, 200 / 72)
        pix = page.get_pixmap(matrix=mat)

        # Create a new page with the same size
        img_page = scanned_doc.new_page(width=page.rect.width, height=page.rect.height)

        # Insert the rasterized image (this removes all text layers)
        img_page.insert_image(img_page.rect, pixmap=pix)

    scanned_doc.save(scanned_path)
    scanned_doc.close()
    normal_doc.close()

    # Clean up temp file
    os.remove(normal_path)
    print(f"✅ Generated scanned PDF: {scanned_path}")
    return scanned_path


if __name__ == "__main__":
    print("Generating realistic test PDFs...")
    generate_long_judgment()
    generate_scanned_style_pdf()
    print("\nDone! PDFs are in test-data/pdfs/")
