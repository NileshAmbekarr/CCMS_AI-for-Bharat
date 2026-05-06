<p align="center">
  <img src="https://img.shields.io/badge/Theme-11-gold?style=for-the-badge" alt="Theme 11" />
  <img src="https://img.shields.io/badge/AI_for_Bharat-Hackathon-blue?style=for-the-badge" alt="AI for Bharat" />
  <img src="https://img.shields.io/badge/Status-Prototype_Complete-brightgreen?style=for-the-badge" alt="Status" />
</p>

# ⚖️ JudgeAI CCMS — Court Case Monitoring System

> **Theme 11: From Court Judgments to Verified Action Plans**

An AI-assisted system that extracts structured action plans from High Court judgment PDFs, enforces mandatory human verification, and surfaces approved data to a department-wise compliance dashboard.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    FRONTEND (Next.js 16)                │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌───────────┐  │
│  │  Login   │ │  Upload  │ │  Verify  │ │ Dashboard │  │
│  │  (RBAC)  │ │  (PDFs)  │ │  (HITL)  │ │ (Dept.)   │  │
│  └──────────┘ └──────────┘ └──────────┘ └───────────┘  │
└────────────────────────┬────────────────────────────────┘
                         │ REST API
┌────────────────────────▼────────────────────────────────┐
│                 BACKEND (FastAPI + Uvicorn)              │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌───────────┐  │
│  │   Auth   │ │  Intake  │ │ Extract  │ │  Verify   │  │
│  │  (JWT)   │ │  (PDF)   │ │  (AI)    │ │  (HITL)   │  │
│  └──────────┘ └────┬─────┘ └────┬─────┘ └───────────┘  │
│                    │            │                        │
│              ┌─────▼─────┐ ┌───▼──────────┐             │
│              │  PyMuPDF  │ │ AWS Bedrock   │             │
│              │ Tesseract │ │ (Nova Pro)    │             │
│              └───────────┘ └──────────────┘             │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│              DATABASE (Supabase PostgreSQL)              │
│  ┌────────────┐  ┌──────────────┐  ┌─────────────────┐  │
│  │   public   │  │    drafts     │  │     records     │  │
│  │  (users,   │  │  (cases,      │  │  (verified      │  │
│  │   audit)   │  │  extractions) │  │   cases only)   │  │
│  └────────────┘  └──────────────┘  └─────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start (Local Development)

### Prerequisites

| Tool | Version | Purpose |
|------|---------|---------|
| **Python** | 3.10+ | Backend runtime |
| **Node.js** | 18+ | Frontend runtime |
| **Tesseract OCR** | 5.x | Scanned PDF processing |
| **AWS CLI** | 2.x | Bedrock model access (configured with credentials) |
| **PostgreSQL** | Any (via Supabase) | Database |

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/JudgeAICCMS-AI_for_Bharat.git
cd JudgeAICCMS-AI_for_Bharat
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
.\venv\Scripts\activate
# Activate (macOS/Linux)
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create `backend/.env`:

```env
# Database - Supabase PostgreSQL
DATABASE_URL=postgresql+asyncpg://<user>:<password>@<host>:5432/postgres
DATABASE_URL_SYNC=postgresql://<user>:<password>@<host>:5432/postgres

# JWT Authentication
JWT_SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRY_HOURS=8

# AWS Bedrock
AWS_REGION=ap-south-1
AWS_ACCESS_KEY_ID=your-aws-access-key
AWS_SECRET_ACCESS_KEY=your-aws-secret-key
BEDROCK_MODEL_ID=apac.amazon.nova-pro-v1:0

# App Settings
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE_MB=50
CORS_ORIGINS=http://localhost:3000

# Tesseract OCR Path
# Windows:
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
# macOS (Homebrew):
# TESSERACT_CMD=/usr/local/bin/tesseract
# Linux:
# TESSERACT_CMD=/usr/bin/tesseract

# Extraction Prompt Version
EXTRACTION_PROMPT_VERSION=v1.0.0
```

### 4. Initialize the Database

The database schema must be created on your Supabase project. Run the SQL migrations from `backend/app/models.py` or use the Supabase dashboard to create the required schemas (`drafts`, `records`) and tables.

```bash
# Seed demo users
python -m app.seed
```

This creates three demo accounts:

| Role | Username | Password |
|------|----------|----------|
| **UPLOADER** | `uploader1` | `upload123` |
| **REVIEWER** | `reviewer1` | `review123` |
| **VIEWER** | `viewer1` | `view123` |

### 5. Start the Backend

```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000` with docs at `http://localhost:8000/docs`.

### 6. Frontend Setup

Open a **new terminal**:

```bash
cd frontend

# Install dependencies
npm install
```

Create `frontend/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 7. Start the Frontend

```bash
npm run dev
```

The app will be available at `http://localhost:3000`.

### 8. Generate & Upload Test Data (Optional)

```bash
cd backend

# Generate synthetic judgment PDFs
python ../test-data/generate_pdfs.py
python ../test-data/generate_long_pdf.py

# Upload test PDFs to the system
python ../test-data/upload_new_pdfs.py
```

---

## 🔑 Demo Credentials

| Role | Username | Password | Permissions |
|------|----------|----------|-------------|
| **Uploader** | `uploader1` | `upload123` | Upload judgment PDFs |
| **Reviewer** | `reviewer1` | `review123` | Verify AI extractions (approve/edit/reject) |
| **Viewer** | `viewer1` | `view123` | View compliance dashboard (read-only) |

---

## 📁 Project Structure

```
JudgeAICCMS-AI_for_Bharat/
├── backend/
│   ├── app/
│   │   ├── auth/           # JWT authentication & RBAC
│   │   ├── intake/         # PDF upload, text extraction, OCR
│   │   ├── extraction/     # AI extraction via AWS Bedrock
│   │   ├── verification/   # Human-in-the-loop review
│   │   ├── dashboard/      # Verified data & dept-wise view
│   │   ├── mock_cis/       # Mock Court Information System API
│   │   ├── config.py       # Environment configuration
│   │   ├── database.py     # Async SQLAlchemy setup
│   │   ├── models.py       # ORM models (dual-schema)
│   │   ├── seed.py         # Demo user seeding
│   │   └── main.py         # FastAPI app entry point
│   ├── requirements.txt
│   └── .env                # Environment variables (not committed)
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── login/      # Authentication page
│   │   │   ├── upload/     # PDF upload interface
│   │   │   ├── review/     # Review queue listing
│   │   │   ├── verify/     # Split-screen verification UI
│   │   │   └── dashboard/  # Compliance dashboard
│   │   ├── components/     # Shared UI components
│   │   └── lib/            # API client, auth context, types
│   ├── package.json
│   └── .env.local          # Frontend environment (not committed)
├── test-data/              # Test PDF generators & upload scripts
├── docs/                   # Documentation
└── README.md
```

---

## ⚙️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Frontend** | Next.js 16, React 19, Tailwind CSS 4, Lucide Icons |
| **Backend** | FastAPI 0.115, Uvicorn, SQLAlchemy 2.0 (async), Pydantic |
| **AI Model** | Amazon Nova Pro via AWS Bedrock (Converse API) |
| **Database** | Supabase PostgreSQL (dual-schema trust boundary) |
| **PDF Processing** | PyMuPDF (digital), Tesseract OCR 5.5 (scanned) |
| **Authentication** | JWT (python-jose), bcrypt, 3-role RBAC |

---

## 🏆 Key Differentiators

| Feature | Typical Approach | Our Approach |
|---------|-----------------|--------------|
| Confidence Scoring | Single AI run | **Dual-run comparison** with per-field scores |
| Source Traceability | "Here's what AI said" | **Verbatim quotes + PDF page mapping** |
| Urgency System | Static deadlines | **Traffic light system** (urgent/watch/normal) |
| Access Control | Single user | **3-role RBAC** (Uploader/Reviewer/Viewer) |
| Architecture | Streamlit prototype | **Production-grade** FastAPI + PostgreSQL + JWT |
| Model Lock-in | Hardcoded to one LLM | **Model-agnostic** (swap via `.env`) |
| Scanned PDFs | Not supported | **Tesseract OCR** with auto-detection |
| Long PDFs | Truncated | **Chunked extraction** with overlap & merge |

---

## 📄 License

This project was built for the **AI for Bharat Hackathon 2026** under Theme 11.
