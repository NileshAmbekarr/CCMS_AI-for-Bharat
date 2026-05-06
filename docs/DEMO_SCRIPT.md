# JudgeAI CCMS — Demo Video Script & Flow

> **Target duration**: 3–5 minutes
> **Format**: Screen recording with voiceover narration

---

## Pre-Demo Setup

Before recording:
1. Backend running on `localhost:8000`
2. Frontend running on `localhost:3000`
3. At least 3 cases in the review queue (including the scanned PDF)
4. No cases verified yet (fresh dashboard)
5. Browser at 100% zoom, 1920×1080 resolution
6. Close unnecessary tabs/notifications

---

## Script

### Scene 1: Introduction (0:00 — 0:30)

**[Screen: Login Page]**

> *"This is JudgeAI CCMS — a Court Case Monitoring System built for Theme 11 of the AI for Bharat initiative.*
>
> *The problem: Government departments receive hundreds of High Court judgments each year. Each judgment contains critical directives — compliance deadlines, appeal considerations, and specific actions assigned to departments. Manually extracting and tracking these from 30-50 page legal PDFs is slow, error-prone, and leads to missed deadlines.*
>
> *Our solution: An AI-assisted pipeline that extracts structured action plans from judgment PDFs, with mandatory human verification before any data reaches decision-makers."*

**Action**: Point out the four feature cards:
- AI Extraction: Amazon Nova Pro
- Confidence: Dual-Run Scoring
- Verification: Split-Screen UI
- Trust Model: Human-in-Loop

---

### Scene 2: Role-Based Access (0:30 — 1:00)

**[Screen: Login Page → Demo Credentials]**

> *"The system enforces three distinct roles. An Uploader can only upload PDFs. A Reviewer verifies AI extractions. A Viewer sees only verified, approved data on the dashboard.*
>
> *Let's start as an Uploader."*

**Action**:
1. Click `uploader1` demo credential → Sign In
2. Show the Upload page
3. Point out that nav only shows **Upload** (no Review Queue, limited Dashboard)

---

### Scene 3: PDF Upload & AI Processing (1:00 — 1:45)

**[Screen: Upload Page]**

> *"We support both digital and scanned PDFs. The system auto-detects the type — digital PDFs use PyMuPDF for text extraction, while scanned PDFs are processed through Tesseract OCR at 300 DPI."*

**Action**:
1. Drag-and-drop a test PDF (use the Land Acquisition 5-page PDF)
2. Show the upload progress
3. Wait for processing to complete (status: queued → extracting_text → ai_processing → extracted)

> *"Behind the scenes, the PDF text is sent to Amazon Nova Pro via AWS Bedrock. We run the AI extraction twice and compare outputs — this dual-run approach gives us per-field confidence scores. If both runs agree, confidence is boosted. If they disagree, the field is flagged for careful human review."*

---

### Scene 4: Switch to Reviewer & Review Queue (1:45 — 2:15)

**Action**:
1. Logout → Login as `reviewer1`
2. Navigate to **Review Queue**

**[Screen: Review Queue]**

> *"As a Reviewer, I can see all cases awaiting human verification. Each case shows the case number, urgency flag, confidence score, and appeal deadline — all extracted by AI.*
>
> *Notice the urgency indicators: green for Normal, amber for Watch, and red for Urgent. These are auto-calculated based on the appeal deadline — the standard 90-day limitation period from the date of order."*

**Action**: Point out the three cases, highlighting:
- The scanned PDF case (Criminal Appeal — Bombay HC)
- The multi-page case (Land Acquisition — Delhi HC)

---

### Scene 5: Split-Screen Verification (2:15 — 3:30) ⭐ KEY DEMO MOMENT

**Action**: Click on the **Land Acquisition** case

**[Screen: Verification Page — Split View]**

> *"This is the heart of the system — the split-screen verification interface.*
>
> *On the left: the original PDF, rendered in the browser. On the right: every field extracted by AI, with its confidence score.*
>
> *Watch what happens when I click a field..."*

**Action**:
1. Click on **Case Number** field → show the gold highlight + PDF page indicator
2. Click on **Date of Order** → show it navigates to the correct page
3. Click on a **Key Direction** → show it maps to a later page

> *"Each field shows the AI's confidence as a percentage. The source text quote shows exactly what the AI read from the judgment. This is explainable AI — the reviewer can verify every extraction against the original document."*

**Action**:
4. Click **Edit** on one field (e.g., Case Title)
5. Modify the value slightly
6. Click **Save** → show the field turns to "edited" state

> *"The reviewer can approve, edit, or reject each field individually. Edits are tracked in the audit log — we record both the AI's original value and the human's correction."*

**Action**:
7. Approve remaining fields quickly (click approve on 3-4 fields)
8. Click **Submit Verified Data**

> *"Only after the reviewer submits does this data cross the trust boundary — from the drafts schema to the verified records schema. No unverified AI output ever reaches the dashboard."*

---

### Scene 6: Compliance Dashboard (3:30 — 4:15)

**Action**: Navigate to **Dashboard**

**[Screen: Compliance Dashboard]**

> *"The compliance dashboard shows only verified, human-approved records. Decision-makers see aggregated data — how many cases are urgent, how many are due this week, and the department-wise breakdown."*

**Action**:
1. Show the summary cards (Total Verified, Urgent, Due This Week, Pending Review)
2. Use the **Department filter** dropdown
3. Use the **Urgency filter** to show only urgent cases
4. Click on a case to open the detail drawer
5. Show the Key Directions with action types and deadlines

> *"Each case shows the responsible department, the action type — Compliance, Appeal, or Information — and the exact deadlines. This gives department heads a clear, actionable view of what's needed and when."*

---

### Scene 7: Scanned PDF Demo (4:15 — 4:45)

**Action**: Go back to Review Queue → Click the **Scanned Corruption Case**

**[Screen: Verification Page — Scanned PDF]**

> *"Finally, let me show the OCR pipeline. This PDF was completely image-based — zero extractable text. Our system auto-detected it as scanned, ran Tesseract OCR, and the AI still extracted accurate case details: State of Maharashtra vs Shri Prakash Damodar Patil, High Court of Bombay, Criminal Appeal 891/2025.*
>
> *This means our system handles both digital and scanned judgments — covering the full range of real-world court documents."*

---

### Scene 8: Closing (4:45 — 5:00)

**[Screen: Login Page or Architecture Diagram]**

> *"To summarize: JudgeAI CCMS provides a complete pipeline from raw judgment PDFs to verified action plans. AI does the heavy lifting, humans provide the trust. The architecture is production-grade — FastAPI, PostgreSQL, model-agnostic AI, role-based access, and a dual-schema trust boundary that ensures no unverified data reaches decision-makers.*
>
> *Thank you."*

---

## Recording Tips

1. **Use a screen recorder** like OBS Studio (free) or Loom
2. **Record at 1920×1080** for clarity
3. **Slow down mouse movements** — viewers need time to see what you're clicking
4. **Pause for 2-3 seconds** after each action so the viewer can absorb
5. **Highlight cursor** — use a yellow/red cursor highlight tool
6. **Keep voiceover calm and steady** — don't rush
7. **Practice the flow 2-3 times** before recording
8. **If you make a mistake**, just keep going — you can edit later

---

## Key Moments to Emphasize

| Timestamp | Moment | Why It Matters |
|-----------|--------|----------------|
| 1:30 | Dual-run extraction explanation | Unique differentiator |
| 2:30 | Field click → PDF page navigation | Source traceability |
| 2:45 | Confidence score display | Explainable AI |
| 3:00 | Inline edit with audit trail | Human-in-the-loop |
| 3:15 | Submit → trust boundary | Data integrity |
| 3:45 | Department filter on dashboard | Decision support |
| 4:30 | Scanned PDF OCR extraction | Full input coverage |
