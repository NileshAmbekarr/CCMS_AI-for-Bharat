# JudgeAI — Prototype Requirements & Build Plan
**Confidential — Hackathon Use Only**

---

> **JudgeAI** Prototype Requirements & Build Plan
> **AI-Assisted Court Judgment Processing System**
> Version 1.0 │ Prototype Phase │ 3-5 Day Build

---

# 1. Project Overview

JudgeAI is a government-grade AI system that reads High Court judgment PDFs, extracts structured action plans with confidence scores, enforces mandatory human verification, and surfaces only approved data to a department-wise compliance dashboard. The system is designed to integrate with the existing Court Case Monitoring System (CCMS) and High Court CIS infrastructure.

> **Prototype Goal:** Deliver a working end-to-end flow: PDF upload → AI extraction → human verification UI → verified dashboard — demonstrating production-grade trust architecture within 3–5 days.

## 1.1 Team & Roles

| Role | Primary Ownership | Modules |
| --- | --- | --- |
| **Backend Dev** | API, Database, PDF Pipeline | Intake service, PostgreSQL schema, Celery queue, Auth middleware |
| **ML / AI Engineer** | AI Extraction Service | Claude API integration, prompt design, confidence scoring, deadline calculator |
| **Full-stack Dev** | Frontend + Integration | Verification UI (split-screen), Dashboard, Mock CIS API, end-to-end wiring |

---

# 2. Scope Definition

Critical decisions upfront. What is and is not being built in this prototype determines how each day of the build is spent. No scope creep.

| **IN SCOPE — Prototype** | **OUT OF SCOPE — Production Roadmap** |
| --- | --- |
| ✓ PDF upload via UI (manual) | → Real CCMS/CIS API integration |
| ✓ Digital PDF text extraction (PyMuPDF) | → Multi-language / regional script OCR |
| ✓ Basic OCR for scanned PDFs (Tesseract) | → SMS / email deadline alert notifications |
| ✓ AI extraction via Claude API (structured JSON) | → Model feedback loop / retraining pipeline |
| ✓ Confidence scoring per extracted field | → Advanced analytics / reporting module |
| ✓ Appeal deadline auto-calculation | → Mobile application |
| ✓ Split-screen verification UI with source highlighting | → Production-grade deployment (CI/CD, infra) |
| ✓ Field-level Approve / Edit / Reject | → Integration with state court systems |
| ✓ Audit log of AI output vs human edits | → Bulk PDF import from CCMS |
| ✓ Verified-only dashboard with urgency flags | |
| ✓ Department-wise filtering | |
| ✓ Mock CIS API endpoint (realistic simulation) | |
| ✓ Role-based auth: Uploader, Reviewer, Viewer | |

---

# 3. Day-by-Day Build Plan

Each day has a clear owner, deliverable, and unblock condition. Work streams are designed to run in parallel after Day 1. The full-stack dev acts as the integration layer throughout.

## Day 1 — Foundation & Setup

| Owner | Task |
| --- | --- |
| **Backend Dev** | Set up FastAPI project structure, PostgreSQL with dual schema (drafts / records), Redis + Celery. Create all DB tables. Write PDF upload endpoint (/api/intake/upload). |
| **ML/AI Eng** | Set up extraction service skeleton. Write 3 synthetic court judgment PDFs (test data). Test PyMuPDF text extraction + bounding box output on sample PDFs. |
| **Full-stack Dev** | Scaffold React app with routing (Login, Review Queue, Verify, Dashboard). Set up Tailwind. Build Login page and role-based route guards. Integrate PDF.js library. |
| **EOD Target** | Repo set up, all services running locally, database schema in place, synthetic PDFs ready, PDF.js rendering a test document. |

## Day 2 — AI Extraction Service

| Owner | Task |
| --- | --- |
| **Backend Dev** | Build Celery task for async PDF processing. Integrate PyMuPDF + Tesseract OCR. Store extracted text with page/bounding-box coordinates in DB. Write /api/extraction/status endpoint. |
| **ML/AI Eng** | Design and finalize Claude API extraction prompt with strict JSON schema. Implement confidence scoring. Build appeal deadline calculator. Write unit tests for extraction with all 3 synthetic PDFs. |
| **Full-stack Dev** | Build Review Queue page (list of cases awaiting verification with status badges). Build Mock CIS API endpoint that returns realistic case metadata JSON. |
| **EOD Target** | End-to-end: upload PDF → queue → extract → structured JSON stored in drafts schema. All 3 synthetic PDFs extracting correctly. |

## Day 3 — Verification UI

| Owner | Task |
| --- | --- |
| **Backend Dev** | Write PATCH /api/verify/:caseId endpoint (field-level approve/edit/reject). Write POST /api/verify/:caseId/submit (moves approved record to verified schema). Audit log table + write logic. |
| **ML/AI Eng** | Implement source-highlighting: map each extracted field's source_text back to bounding box coordinates in the PDF. Return highlight data as overlay coordinates in the API response. |
| **Full-stack Dev** | Build the core Verification UI: split-screen layout, PDF.js left pane with highlight overlay, extracted fields right pane. Wire field-click → highlight jump. Connect to backend PATCH/POST endpoints. |
| **EOD Target** | Reviewer can open a case, see PDF + extracted fields side by side, click a field to highlight its source in the PDF, and approve/edit/reject individual fields. Submission writes to verified schema. |

## Day 4 — Dashboard + Integration

| Owner | Task |
| --- | --- |
| **Backend Dev** | Write GET /api/dashboard/cases endpoint (verified records only, filterable by department/urgency). Write GET /api/dashboard/summary (counts, upcoming deadlines). Performance: index on deadline_date, department. |
| **ML/AI Eng** | Implement reviewer disagreement analytics (AI vs human edit diff stored in audit log). Add urgency escalation logic: flag cases where appeal_deadline is within 15 days. |
| **Full-stack Dev** | Build Dashboard: department filter, urgency traffic-light (red/amber/green), deadline calendar view, case detail drawer. Wire all pages together. Test full end-to-end flow. |
| **EOD Target** | Full end-to-end working: upload → extract → verify → dashboard. Dashboard shows only verified records. Urgency flagging working. |

## Day 5 — Test Data, Polish & Demo Prep

| Owner | Task |
| --- | --- |
| **Backend Dev** | Load testing with 5+ PDFs simultaneously. Fix any queue bottlenecks. Add /health endpoint. Docker-compose file for single-command startup. |
| **ML/AI Eng** | Edge case testing: scanned PDF, very long judgment (40+ pages), missing party names. Tune extraction prompt based on failures. Document known limitations. |
| **Full-stack Dev** | UI polish, loading states, error boundaries. Prepare demo script (3 synthetic PDFs, 2 roles: reviewer + viewer). Record backup demo video in case of live demo issues. |
| **EOD Target** | Demo-ready system. docker-compose up brings everything online. 3 realistic synthetic PDFs tested end-to-end. Backup video recorded. |

---

# 4. Functional Requirements

Each requirement has an ID for traceability during review and testing. Priority: P1 = must-have for demo, P2 = should-have, P3 = nice-to-have.

## 4.1 PDF Intake Module

| ID | Requirement | Priority / Notes |
| --- | --- | --- |
| **INT-01** | System accepts PDF file uploads up to 50MB via drag-and-drop or file picker | P1 |
| **INT-02** | System detects whether PDF is digital (text-selectable) or scanned (image-based) | P1 |
| **INT-03** | Digital PDFs are processed using PyMuPDF to extract text with page number and bounding box coordinates (x0, y0, x1, y1) | P1 |
| **INT-04** | Scanned PDFs are processed via Tesseract OCR. Bounding box coordinates are captured for each word/line | P1 |
| **INT-05** | PDF processing is async — upload returns immediately with a job_id; client polls /status endpoint | P1 |
| **INT-06** | Extracted text is stored chunked by page in the drafts schema with coordinates intact | P1 |
| **INT-07** | Upload endpoint validates file type (must be PDF) and returns 400 for non-PDF uploads | P1 |
| **INT-08** | Mock CIS API endpoint accepts case_number and returns case metadata (title, court, filing date) | P2 |
| **INT-09** | System supports batch upload of up to 5 PDFs simultaneously | P2 |

## 4.2 AI Extraction Module

| ID | Requirement | Priority / Notes |
| --- | --- | --- |
| **EXT-01** | Extraction service sends full PDF text to Claude API with a structured slot-filling prompt | P1 |
| **EXT-02** | Claude returns a strict JSON object matching the defined extraction schema (see Section 6.2) | P1 |
| **EXT-03** | Each extracted field includes a source_text value — the verbatim quote from the judgment that justifies it | P1 |
| **EXT-04** | Each extracted field includes a confidence score (0.0–1.0) calculated via dual-run agreement | P1 |
| **EXT-05** | System auto-calculates appeal_deadline as date_of_order + 90 days (Indian HC standard) | P1 |
| **EXT-06** | Cases where appeal_deadline is within 15 days are flagged as URGENT in the extracted data | P1 |
| **EXT-07** | If extraction fails or returns malformed JSON, the job is marked EXTRACTION_FAILED and retried once | P1 |
| **EXT-08** | Extraction result is stored in drafts.extractions table with status PENDING_REVIEW | P1 |
| **EXT-09** | key_directions array supports multiple directives per judgment (e.g., 3 separate orders) | P1 |
| **EXT-10** | Responsible department is extracted or inferred from judgment text with confidence score | P2 |
| **EXT-11** | Extraction prompt is versioned — version string stored with each extraction record | P2 |

## 4.3 Human Verification Module

| ID | Requirement | Priority / Notes |
| --- | --- | --- |
| **VER-01** | Verification UI shows the original PDF in the left pane using PDF.js (full render, scrollable) | P1 |
| **VER-02** | Extracted fields are displayed in the right pane, grouped by section (Case Details, Directions, Deadlines) | P1 |
| **VER-03** | Clicking any extracted field scrolls the PDF left pane to the corresponding page and highlights the source_text using a bounding box overlay | P1 |
| **VER-04** | Each field has three actions: Approve (green), Edit (opens inline text input), Reject (removes field) | P1 |
| **VER-05** | Edited values are tracked — original AI value and human-edited value both stored in audit log | P1 |
| **VER-06** | Reviewer cannot submit the record unless all fields have been actioned (approved/edited/rejected) | P1 |
| **VER-07** | On submission, record moves from drafts schema to records schema with status VERIFIED | P1 |
| **VER-08** | Confidence scores are displayed next to each field — color coded: green >0.85, amber 0.6–0.85, red <0.6 | P1 |
| **VER-09** | Reviewer can add a free-text note at submission (e.g., 'Sent to Law Department for review') | P2 |
| **VER-10** | Review queue shows pending cases sorted by appeal_deadline (most urgent first) | P1 |
| **VER-11** | System records reviewer identity, timestamp, and time-to-review for each case in audit log | P2 |

## 4.4 Dashboard Module

| ID | Requirement | Priority / Notes |
| --- | --- | --- |
| **DASH-01** | Dashboard reads exclusively from the verified records schema — zero access to drafts | P1 |
| **DASH-02** | Cases are displayed with urgency traffic light: RED (≤15 days), AMBER (16–30 days), GREEN (>30 days to appeal deadline) | P1 |
| **DASH-03** | Department filter allows filtering by responsible_department value | P1 |
| **DASH-04** | Each case card shows: case number, title, date of order, key direction summary, deadline, department, action type | P1 |
| **DASH-05** | Dashboard viewers (VIEWER role) cannot access the verification UI or review queue | P1 |
| **DASH-06** | Summary banner shows: total verified cases, cases due this week, cases flagged URGENT | P1 |
| **DASH-07** | Clicking a case opens a detail drawer showing full verified action plan | P2 |
| **DASH-08** | Cases marked URGENT have a persistent visual indicator that cannot be missed (not just color) | P2 |
| **DASH-09** | Dashboard has a Last Updated timestamp so viewers know data freshness | P2 |

## 4.5 Authentication & Access Control

| ID | Requirement | Priority / Notes |
| --- | --- | --- |
| **AUTH-01** | System has three roles: UPLOADER (can upload PDFs), REVIEWER (can verify cases), VIEWER (dashboard read-only) | P1 |
| **AUTH-02** | JWT-based authentication. Tokens expire after 8 hours | P1 |
| **AUTH-03** | VIEWER role cannot access /verify, /review-queue, or any drafts API endpoints | P1 |
| **AUTH-04** | All API endpoints require a valid JWT — unauthenticated requests return 401 | P1 |
| **AUTH-05** | For prototype: seed 3 hardcoded users (one per role) to enable demo without registration UI | P1 |

---

# 5. Technical Architecture & Stack

## 5.1 Stack Decisions

| Layer | Technology | Reason |
| --- | --- | --- |
| **PDF Parsing** | PyMuPDF (fitz) | Returns text + bounding box coords needed for source highlighting. Fastest for digital PDFs. |
| **OCR** | Tesseract via pytesseract | Open source, no per-page cost, returns word-level bounding boxes. |
| **AI Extraction** | Claude API (claude-sonnet-4-20250514) | Best structured legal extraction. Reliable JSON output with system prompts. |
| **Task Queue** | Celery + Redis | Async PDF processing. Never block the HTTP request on a 30-second AI call. |
| **Backend** | FastAPI (Python) | Async, fast to build, auto-generates OpenAPI docs. Team already knows Python. |
| **Database** | PostgreSQL | Dual schema (drafts / records) enforces trust boundary at the data layer. |
| **Frontend** | React + TailwindCSS | PDF.js for PDF rendering. Fast to build, no designer needed with Tailwind. |
| **PDF Render (UI)** | PDF.js (Mozilla) | In-browser PDF rendering with programmatic page/scroll control for source highlighting. |
| **Auth** | python-jose (JWT) | Lightweight, no external auth service needed for prototype. |
| **Containerisation** | Docker + docker-compose | Single command to start all services. Critical for demo reliability. |

## 5.2 System Architecture — Component Map

```
INTAKE LAYER
  PDF Upload API → Celery Queue → PDF Parser (PyMuPDF / Tesseract) → Text + BBox Store

AI PROCESSING LAYER
  Extraction Worker → Claude API → JSON Extractor → Confidence Scorer → Deadline Calculator

DATA LAYER
  drafts.pdfs | drafts.extractions ‖ records.cases | records.audit_log  (PostgreSQL)

API LAYER
  FastAPI: /intake  /extraction  /verify  /dashboard  /mock-cis  /auth

FRONTEND LAYER
  React: Login → Upload → Review Queue → Verify (split-screen) → Dashboard

USER LAYER
  UPLOADER role | REVIEWER role | VIEWER role (dashboard only)
```

---

# 6. Database Schema

> **Trust Boundary Rule:** The dashboard API layer MUST only query the records schema. The drafts schema is invisible to VIEWER-role users at the API level, not just the UI level. This is enforced by separate read permissions on the PostgreSQL schemas.

## 6.1 Drafts Schema (Unverified AI Output)

**Table: drafts.cases**

| Field | Description |
| --- | --- |
| id `UUID PRIMARY KEY` | Auto-generated case ID |
| pdf_path `TEXT NOT NULL` | S3 / local path to original PDF |
| pdf_type `ENUM(digital, scanned)` | Detected PDF type |
| raw_text_json `JSONB` | Array of {page, text, bbox} objects |
| upload_by `UUID FK → users.id` | Who uploaded the PDF |
| uploaded_at `TIMESTAMPTZ` | Upload timestamp |
| processing_status `ENUM(queued, processing, extracted, failed)` | Current pipeline state |
| mock_cis_data `JSONB NULLABLE` | Response from mock CIS API |

**Table: drafts.extractions**

| Field | Description |
| --- | --- |
| id `UUID PRIMARY KEY` | |
| case_id `UUID FK → drafts.cases` | Parent case |
| extracted_json `JSONB NOT NULL` | Full Claude API response — all fields with source_text and confidence |
| prompt_version `TEXT` | Version tag of extraction prompt used |
| extraction_run_1 `JSONB` | First extraction run (for confidence comparison) |
| extraction_run_2 `JSONB` | Second extraction run (for confidence comparison) |
| review_status `ENUM(pending_review, in_review, verified, rejected)` | Current review state |
| reviewer_id `UUID FK NULLABLE` | Assigned reviewer |
| extracted_at `TIMESTAMPTZ` | When extraction completed |

## 6.2 Records Schema (Verified Only)

**Table: records.cases**

| Field | Description |
| --- | --- |
| id `UUID PRIMARY KEY` | Same as drafts.cases.id |
| case_number `TEXT NOT NULL` | Official court case number |
| case_title `TEXT NOT NULL` | Petitioner vs Respondent |
| court `TEXT` | High Court name |
| date_of_order `DATE NOT NULL` | |
| parties_petitioner `TEXT` | |
| parties_respondent `TEXT` | |
| key_directions `JSONB NOT NULL` | Array of {direction, action_type, department, deadline, source_text} |
| action_type `ENUM(compliance, appeal, information)` | Primary action classification |
| responsible_department `TEXT` | |
| appeal_deadline `DATE` | Auto-calculated: date_of_order + 90 days |
| urgency_flag `ENUM(urgent, watch, normal)` | Based on days to appeal_deadline |
| verified_by `UUID FK → users.id` | |
| verified_at `TIMESTAMPTZ` | |
| reviewer_notes `TEXT NULLABLE` | Free-text note from reviewer |
| draft_case_id `UUID FK → drafts.cases` | Traceability back to source |

---

# 7. API Contracts

All endpoints return `Content-Type: application/json`. All authenticated endpoints require `Authorization: Bearer <token>` header.

## 7.1 Auth

**POST** `/api/auth/login` — Exchange credentials for JWT

- **Request body:** `{ "username": "reviewer1", "password": "..." }`
- **Response:** `{ "access_token": "eyJ...", "role": "REVIEWER", "expires_in": 28800 }`

## 7.2 Intake

**POST** `/api/intake/upload` — Upload PDF for processing

- **Request body:** `multipart/form-data: file (PDF), case_number (optional)`
- **Response:** `{ "job_id": "uuid", "status": "queued", "estimated_seconds": 30 }`

**GET** `/api/intake/status/:jobId` — Poll processing status

- **Response:** `{ "job_id": "uuid", "status": "extracted|processing|failed", "case_id": "uuid" }`

## 7.3 Verification

**GET** `/api/verify/queue` — List cases awaiting review (REVIEWER only)

- **Response:** `{ "cases": [{ "case_id": "uuid", "case_number": "WP/1234/2024", "urgency": "urgent", "uploaded_at": "...", "appeal_deadline": "2025-06-01" }] }`

**GET** `/api/verify/:caseId` — Get full extraction data for review

- **Response:** `{ "case_id": "...", "pdf_url": "...", "extracted": { "case_number": {"value":"...", "confidence": 0.97, "source_text":"...", "bbox": {"page":1,"x0":120,"y0":340,"x1":480,"y1":360}}, ... } }`

**PATCH** `/api/verify/:caseId/fields` — Update individual field decisions (REVIEWER only)

- **Request body:** `{ "fields": [{ "field_name": "responsible_department", "action": "edit", "value": "Law Department" }] }`
- **Response:** `{ "updated": 1, "pending_fields": 4 }`

**POST** `/api/verify/:caseId/submit` — Finalise verification, write to records schema

- **Request body:** `{ "reviewer_notes": "Sent to Law Dept for review" }`
- **Response:** `{ "record_id": "uuid", "verified_at": "...", "status": "verified" }`

## 7.4 Dashboard

**GET** `/api/dashboard/cases` — List verified cases (VIEWER + REVIEWER)

- **Response:** `{ "cases": [{ "record_id":"uuid", "case_number":"...", "urgency":"urgent", "department":"Law", "action_type":"compliance", "appeal_deadline":"2025-06-01", "days_remaining": 8 }], "total": 24 }`

**GET** `/api/dashboard/summary` — Summary counts for banner

- **Response:** `{ "total_verified": 24, "urgent": 3, "due_this_week": 5, "pending_review": 7 }`

## 7.5 Mock CIS API

**GET** `/api/mock-cis/case/:caseNumber` — Simulates CIS case metadata lookup

- **Response:** `{ "case_number": "WP/1234/2024", "court": "Karnataka High Court", "filed_date": "2024-01-15", "petitioner": "State of Karnataka", "respondent": "M/s ABC Constructions Pvt Ltd", "case_type": "Writ Petition" }`

---

# 8. AI Extraction Schema

This is the exact JSON structure Claude must return. The ML/AI engineer owns the prompt that produces this. The structure is the contract between the extraction service and the verification UI.

```json
{
  "case_number":    { "value": "WP/1234/2024", "confidence": 0.99,
                      "source_text": "W.P. No.1234 of 2024",
                      "bbox": { "page": 1, "x0": 120, "y0": 80, "x1": 400, "y1": 100 } },
  "case_title":     { "value": "...", "confidence": 0.97, "source_text": "...", "bbox": {...} },
  "court":          { "value": "Karnataka High Court", "..." : "..." },
  "date_of_order":  { "value": "2025-03-10", "confidence": 0.99, "...": "..." },
  "parties": {
    "petitioner":   { "value": "State of Karnataka", "...": "..." },
    "respondent":   { "value": "M/s ABC Constructions", "...": "..." }
  },
  "key_directions": [
    {
      "direction":          "Respondent directed to restore road within 60 days",
      "action_type":        "COMPLIANCE",
      "responsible_dept":   "Public Works Department",
      "explicit_deadline":  "2025-05-10",
      "confidence":         0.91,
      "source_text":        "...(verbatim quote)...",
      "bbox":               { "page": 4, "x0": 80, "y0": 440, "x1": 520, "y1": 480 }
    }
  ],
  "appeal_limitation_days":  90,
  "appeal_deadline":         "2025-06-08",
  "urgency_flag":            "normal",
  "overall_confidence":      0.93
}
```

---

# 9. Synthetic Test PDF Specification

Since no real judgment PDFs are available, the ML/AI engineer creates 3 synthetic PDFs on Day 1. These must be realistic enough to test all code paths. Use a PDF generation library (e.g., `reportlab` in Python) to create them programmatically.

## PDF 1 — Standard Compliance Order (Happy Path)

| Field | Detail |
| --- | --- |
| **Type** | Digital PDF (text-selectable) |
| **Pages** | 8–12 pages |
| **Case** | Writ Petition — road restoration order against PWD |
| **Directions** | 2 clear directives with explicit deadlines |
| **Parties** | State government vs private petitioner |
| **Deadline** | 45 days from order date (safe, not urgent) |
| **Test covers** | Standard extraction, basic source highlighting, compliance action type |

## PDF 2 — Urgent Appeal Case (Edge Case 1)

| Field | Detail |
| --- | --- |
| **Type** | Digital PDF with complex legal language and citations |
| **Pages** | 20–25 pages |
| **Case** | Service matter — reinstatement of government employee |
| **Directions** | 3 directives, one with implied deadline (not stated explicitly) |
| **Parties** | Government department as respondent |
| **Deadline** | Date of order set 80 days ago — appeal deadline in 10 days (URGENT flag) |
| **Test covers** | Urgency flagging, inferred deadline handling, multiple directions, long document |

## PDF 3 — Scanned / Low Quality (Edge Case 2)

| Field | Detail |
| --- | --- |
| **Type** | Scanned PDF (generated from digital, then re-scanned at 150 DPI) |
| **Pages** | 6 pages |
| **Case** | Land acquisition dispute |
| **Directions** | 1 directive — ambiguous department responsibility |
| **Parties** | Multiple respondents from different departments |
| **Deadline** | No explicit deadline mentioned |
| **Test covers** | OCR pipeline, low confidence scores, missing fields, multi-department ambiguity |

---

# 10. Risk Register

| Risk | Severity | Mitigation | Owner |
| --- | --- | --- | --- |
| Claude API returns malformed JSON | **HIGH** | Add retry logic + response validation. Fallback to partial extraction if full parse fails. | ML/AI Eng |
| PDF.js source highlighting coordinates off by page offset | **HIGH** | Test bounding box overlay on Day 2 with a real PyMuPDF extraction. Fix coordinate mapping early. | Full-stack |
| Tesseract OCR too slow for demo (>60 sec per page) | **MEDIUM** | Pre-process scanned PDF offline before demo. Show it as 'already extracted' in the queue. | Backend Dev |
| Demo environment instability (laptop wifi, etc.) | **MEDIUM** | Docker-compose with all services local. No external dependencies during demo. Pre-record backup video. | Full-stack |
| Confidence scoring inconsistent across PDF types | **LOW** | Set conservative thresholds. Better to show amber/red than incorrectly green. Document known limits. | ML/AI Eng |
| Scope creep eating Day 4-5 | **MEDIUM** | Strictly follow scope in Section 2. Any new feature is deferred to production roadmap, logged but not built. | All |

---

> **Final Note:** The most important thing to get right before Day 3 is the bounding-box coordinate pipeline: PyMuPDF → stored in DB → returned in /verify API → rendered as PDF.js overlay. Everything else can be polished on Day 5. If that highlighting doesn't work, the core differentiator doesn't work.

---

*v1.0 — Prototype Phase*
