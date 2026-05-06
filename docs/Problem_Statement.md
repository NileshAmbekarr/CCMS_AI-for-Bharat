Theme 11
From Court Judgments to Verified Action Plans

The Centre for e-Governance has developed the Court Case Monitoring System (CCMS),a web-enabled digital application designed to track and manage court cases involvinggovernment departments, either as petitioners or respondents. The system is integrated withthe High Court’s Court Information System (CIS), enabling users to access case details,daily cause lists, orders, disposal status, and final judgment copies.

Through this integration, once a case is disposed of in the High Court, judgment copies areautomatically fetched into CCMS via API in PDF format. These judgments often containcritical directives that require timely administrative decisions, such as determining whether tocomply with the order, identifying the responsible authority for compliance, deciding whetherto file an appeal, and understanding the limitation period for such appeals.

However, the current system presents significant challenges. The judgment documents areavailable only in PDF format and typically consist of lengthy, complex legal text. Criticalactions and decisions are not explicitly highlighted, requiring officials to manually read andinterpret entire documents. This results in delays, inefficiencies, and the risk of missingimportant directives, ultimately impacting timely decision-making and compliance

 

Problem Statement

Build an AI system that can:Read court judgment PDFs, extract key information, generate a structured action plan,and ensure human-verified data is presented in a dashboard for government use.Core Problem Flow1. Extract (Understand the Judgment)From the PDF, extract:

Case details
Date of order
Key directions / orders
Parties involved
Relevant timelines (if mentioned)
2. Generate Action Plan (Key Differentiator)Based on extracted information, AI should help structure:

What is required:
Compliance
Consideration for appeal
Key timelines (explicit or inferred)
Responsible department(s)
Nature of action required
3. Verify (Human-in-the-Loop — Mandatory)Before any data is used:

Show extracted data with source highlights from PDF
Provide confidence levelsAllow human reviewer to:
Approve
Edit
Reject
Only verified records move forward

4. Dashboard (Trusted View Only)Display only approved action plans:

Department-wise view
Key actions required
Important dates
Clean, reliable information for decision-makers
 

Input

Court judgment PDFs (multi-page, unstructured, scanned or digital)
 

Output

Structured extracted data
AI-assisted action plan
Human-verified records
Simple dashboard
 

Evaluation Criteria

Accuracy of extraction
Quality of action plan generation
Effectiveness of human verification
Clarity and usability of dashboard
 

Constraints

Must handle complex, inconsistent legal PDFs
Outputs must be explainable and verifiable
Focus on decision support, not full automation