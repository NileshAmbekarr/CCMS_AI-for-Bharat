# JudgeAI CCMS — Deployment Guide

> This guide covers deploying the JudgeAI CCMS to production using common cloud platforms.

---

## Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [Database Setup (Supabase)](#2-database-setup-supabase)
3. [Backend Deployment](#3-backend-deployment)
4. [Frontend Deployment](#4-frontend-deployment)
5. [Environment Variables Reference](#5-environment-variables-reference)
6. [Post-Deployment Checklist](#6-post-deployment-checklist)

---

## 1. Prerequisites

Before deploying, ensure you have:

- [ ] A **Supabase** project (free tier works for prototype)
- [ ] An **AWS account** with Bedrock access enabled in `ap-south-1`
- [ ] **Tesseract OCR** installed on the backend server (for scanned PDFs)
- [ ] A hosting platform for the backend (Render, Railway, EC2, etc.)
- [ ] A hosting platform for the frontend (Vercel, Netlify, etc.)

---

## 2. Database Setup (Supabase)

### 2.1 Create Supabase Project

1. Go to [supabase.com](https://supabase.com) → Create a new project
2. Note down your project's:
   - **Host**: `db.<project-ref>.supabase.co`
   - **Password**: Set during project creation
   - **Connection string**: Found in Settings → Database → Connection string

### 2.2 Create Schemas & Tables

Run the following SQL in the Supabase SQL Editor:

```sql
-- Create schemas
CREATE SCHEMA IF NOT EXISTS drafts;
CREATE SCHEMA IF NOT EXISTS records;

-- Public schema: Users
CREATE TABLE IF NOT EXISTS public.users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('UPLOADER', 'REVIEWER', 'VIEWER')),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Public schema: Audit Log
CREATE TABLE IF NOT EXISTS public.audit_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    case_id UUID NOT NULL,
    extraction_id UUID NOT NULL,
    reviewer_id UUID REFERENCES public.users(id),
    action VARCHAR(30) NOT NULL,
    field_name VARCHAR(100),
    ai_original_value TEXT,
    human_edited_value TEXT,
    timestamp TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_audit_case ON public.audit_log(case_id);

-- Drafts schema: Cases (uploaded PDFs)
CREATE TABLE IF NOT EXISTS drafts.cases (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    pdf_filename TEXT NOT NULL,
    pdf_storage_path TEXT NOT NULL,
    pdf_type VARCHAR(20) CHECK (pdf_type IN ('digital', 'scanned')),
    raw_text_json JSONB,
    total_pages INTEGER,
    uploaded_by UUID REFERENCES public.users(id),
    uploaded_at TIMESTAMPTZ DEFAULT NOW(),
    processing_status VARCHAR(30) DEFAULT 'queued'
        CHECK (processing_status IN (
            'queued', 'extracting_text', 'text_extracted',
            'ai_processing', 'extracted', 'extraction_failed'
        )),
    error_message TEXT,
    mock_cis_data JSONB
);

-- Drafts schema: AI Extractions
CREATE TABLE IF NOT EXISTS drafts.extractions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    case_id UUID UNIQUE REFERENCES drafts.cases(id) ON DELETE CASCADE,
    extracted_json JSONB NOT NULL,
    prompt_version TEXT NOT NULL,
    extraction_run_1 JSONB,
    extraction_run_2 JSONB,
    overall_confidence FLOAT,
    review_status VARCHAR(30) DEFAULT 'pending_review'
        CHECK (review_status IN ('pending_review', 'in_review', 'verified', 'rejected')),
    reviewer_id UUID REFERENCES public.users(id),
    field_decisions JSONB DEFAULT '{}',
    extracted_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_extractions_review_status
    ON drafts.extractions(review_status);

-- Records schema: Verified Cases (dashboard reads ONLY from here)
CREATE TABLE IF NOT EXISTS records.cases (
    id UUID PRIMARY KEY,
    case_number TEXT NOT NULL,
    case_title TEXT NOT NULL,
    court TEXT,
    date_of_order DATE NOT NULL,
    parties_petitioner TEXT,
    parties_respondent TEXT,
    key_directions JSONB NOT NULL,
    action_type VARCHAR(30)
        CHECK (action_type IN ('compliance', 'appeal', 'information')),
    responsible_department TEXT,
    appeal_deadline DATE,
    urgency_flag VARCHAR(20)
        CHECK (urgency_flag IN ('urgent', 'watch', 'normal')),
    verified_by UUID REFERENCES public.users(id),
    verified_at TIMESTAMPTZ DEFAULT NOW(),
    reviewer_notes TEXT,
    draft_case_id UUID REFERENCES drafts.cases(id),
    pdf_storage_path TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_records_cases_department
    ON records.cases(responsible_department);
CREATE INDEX IF NOT EXISTS idx_records_cases_deadline
    ON records.cases(appeal_deadline);
CREATE INDEX IF NOT EXISTS idx_records_cases_urgency
    ON records.cases(urgency_flag);
```

### 2.3 Seed Demo Users

After creating tables, run the seed script locally (with your production DATABASE_URL):

```bash
cd backend
# Set the production DATABASE_URL in .env first
python -m app.seed
```

---

## 3. Backend Deployment

### Option A: Deploy to Render (Recommended — Free Tier)

1. Push your code to GitHub
2. Go to [render.com](https://render.com) → New Web Service
3. Connect your GitHub repo
4. Configure:
   - **Root directory**: `backend`
   - **Runtime**: Python 3
   - **Build command**: `pip install -r requirements.txt`
   - **Start command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables (see [Section 5](#5-environment-variables-reference))
6. Deploy

> **Note on Tesseract**: Render's free tier uses Docker. Add a `render.yaml` or Dockerfile with Tesseract:
> ```dockerfile
> FROM python:3.12-slim
> RUN apt-get update && apt-get install -y tesseract-ocr && rm -rf /var/lib/apt/lists/*
> COPY requirements.txt .
> RUN pip install -r requirements.txt
> COPY . .
> CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
> ```

### Option B: Deploy to Railway

1. Push code to GitHub
2. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub
3. Set root directory to `backend`
4. Add environment variables
5. Railway auto-detects Python and deploys

### Option C: Deploy to AWS EC2

```bash
# On EC2 instance (Ubuntu)
sudo apt update
sudo apt install -y python3-pip python3-venv tesseract-ocr

git clone <your-repo>
cd JudgeAICCMS-AI_for_Bharat/backend

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Create .env with production values
# Then run:
uvicorn app.main:app --host 0.0.0.0 --port 8000

# For production, use gunicorn:
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

---

## 4. Frontend Deployment

### Option A: Deploy to Vercel (Recommended — Free Tier)

1. Push code to GitHub
2. Go to [vercel.com](https://vercel.com) → Import Project
3. Set **root directory** to `frontend`
4. Add environment variable:
   ```
   NEXT_PUBLIC_API_URL=https://your-backend-url.com
   ```
5. Deploy — Vercel auto-detects Next.js

### Option B: Deploy to Netlify

1. Push code to GitHub
2. Go to [netlify.com](https://netlify.com) → New Site from Git
3. Configure:
   - **Base directory**: `frontend`
   - **Build command**: `npm run build`
   - **Publish directory**: `frontend/.next`
4. Add `NEXT_PUBLIC_API_URL` environment variable
5. Deploy

### Option C: Static Export (Any Host)

```bash
cd frontend
npm run build
# Upload the .next/ directory to any static host
```

---

## 5. Environment Variables Reference

### Backend (`backend/.env`)

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `DATABASE_URL` | ✅ | Async PostgreSQL connection | `postgresql+asyncpg://user:pass@host:5432/db` |
| `DATABASE_URL_SYNC` | ✅ | Sync PostgreSQL connection | `postgresql://user:pass@host:5432/db` |
| `JWT_SECRET_KEY` | ✅ | Secret for JWT signing | `your-random-secret-key` |
| `JWT_ALGORITHM` | ❌ | JWT algorithm (default: HS256) | `HS256` |
| `JWT_EXPIRY_HOURS` | ❌ | Token expiry (default: 8) | `8` |
| `AWS_REGION` | ✅ | AWS region for Bedrock | `ap-south-1` |
| `AWS_ACCESS_KEY_ID` | ✅ | AWS access key | `AKIA...` |
| `AWS_SECRET_ACCESS_KEY` | ✅ | AWS secret key | `jC0M...` |
| `BEDROCK_MODEL_ID` | ✅ | Bedrock model ID | `apac.amazon.nova-pro-v1:0` |
| `UPLOAD_DIR` | ❌ | Upload directory (default: ./uploads) | `./uploads` |
| `MAX_UPLOAD_SIZE_MB` | ❌ | Max file size (default: 50) | `50` |
| `CORS_ORIGINS` | ✅ | Allowed frontend origins | `https://your-frontend.vercel.app` |
| `TESSERACT_CMD` | ❌ | Path to Tesseract binary | `/usr/bin/tesseract` |

### Frontend (`frontend/.env.local`)

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `NEXT_PUBLIC_API_URL` | ✅ | Backend API URL | `https://your-backend.onrender.com` |

---

## 6. Post-Deployment Checklist

- [ ] Backend health check returns `200`: `GET /health`
- [ ] Frontend loads login page at root URL
- [ ] Demo credentials work (uploader1, reviewer1, viewer1)
- [ ] PDF upload succeeds and processing pipeline runs
- [ ] AI extraction returns structured data
- [ ] Verification split-screen loads correctly
- [ ] Dashboard shows verified cases after approval
- [ ] CORS is correctly configured (no browser errors)
- [ ] Tesseract OCR is available (`/health` shows no errors)
- [ ] JWT tokens expire after configured hours
- [ ] Upload directory has write permissions
- [ ] `CORS_ORIGINS` includes the production frontend URL

---

## Troubleshooting

| Issue | Solution |
|-------|---------|
| CORS errors in browser | Add production frontend URL to `CORS_ORIGINS` |
| Database connection fails | Check `DATABASE_URL` format and Supabase IP whitelist |
| Bedrock returns access denied | Verify AWS credentials and model access in `ap-south-1` |
| OCR not working | Install Tesseract: `apt-get install tesseract-ocr` |
| PDF upload fails | Check `UPLOAD_DIR` permissions and `MAX_UPLOAD_SIZE_MB` |
| JWT expired | Login again — tokens expire after `JWT_EXPIRY_HOURS` |
