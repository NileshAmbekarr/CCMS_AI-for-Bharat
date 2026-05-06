# JudgeAI CCMS — Render + Vercel Deployment Guide

---

## Part 1: Backend on Render

### Prerequisites
- Code pushed to GitHub: `https://github.com/NileshAmbekarr/CCMS_AI-for-Bharat`
- Supabase project created with schema/tables set up (see DEPLOYMENT.md)
- AWS credentials with Bedrock access in `ap-south-1`

---

### Step 1 — Create a Render Account

Go to **[render.com](https://render.com)** → Sign Up with GitHub

---

### Step 2 — Create a New Web Service

1. Click **"New +"** → **"Web Service"**
2. Click **"Connect a repository"**
3. Find and select **`CCMS_AI-for-Bharat`**
4. Click **"Connect"**

---

### Step 3 — Configure the Service

Fill in these fields:

| Field | Value |
|-------|-------|
| **Name** | `judgeai-ccms-backend` |
| **Region** | Singapore (nearest to ap-south-1) |
| **Branch** | `main` |
| **Root Directory** | `backend` |
| **Runtime** | **Docker** ← Important! (not Python) |
| **Dockerfile Path** | `./Dockerfile` |
| **Instance Type** | Free |

> ⚠️ Select **Docker** runtime — this is what installs Tesseract OCR automatically.

---

### Step 4 — Add Environment Variables

Scroll down to **"Environment Variables"** → Add each one:

```
DATABASE_URL          = postgresql+asyncpg://<user>:<pass>@<host>:5432/postgres
DATABASE_URL_SYNC     = postgresql://<user>:<pass>@<host>:5432/postgres
JWT_SECRET_KEY        = judgeai-ccms-production-secret-2026
JWT_ALGORITHM         = HS256
JWT_EXPIRY_HOURS      = 8
AWS_REGION            = ap-south-1
AWS_ACCESS_KEY_ID     = <your-key>
AWS_SECRET_ACCESS_KEY = <your-secret>
BEDROCK_MODEL_ID      = apac.amazon.nova-pro-v1:0
UPLOAD_DIR            = ./uploads
MAX_UPLOAD_SIZE_MB    = 50
CORS_ORIGINS          = https://your-frontend.vercel.app
TESSERACT_CMD         = /usr/bin/tesseract
EXTRACTION_PROMPT_VERSION = v1.0.0
```

> 💡 Set `CORS_ORIGINS` to your Vercel URL **after** frontend is deployed (Step 8).
> For now put `*` temporarily, then update.

---

### Step 5 — Deploy

Click **"Create Web Service"**

Render will:
1. Pull your code from GitHub
2. Build the Docker image (installs Python + Tesseract)
3. Start the server

⏱️ First build takes **5–10 minutes**. Watch the logs.

---

### Step 6 — Verify Backend is Live

Once deployed, your backend URL will be:
```
https://judgeai-ccms-backend.onrender.com
```

Test it:
```
https://judgeai-ccms-backend.onrender.com/health
```

Should return:
```json
{"status": "healthy", "service": "JudgeAI CCMS", "database": "connected"}
```

Also check the API docs at:
```
https://judgeai-ccms-backend.onrender.com/docs
```

---

### Step 7 — Seed Demo Users

Run this **once** from your local machine with the production DATABASE_URL in your `.env`:

```powershell
cd backend
# Temporarily set DATABASE_URL to production Supabase URL in .env
.\venv\Scripts\python -m app.seed
# Revert .env back to local
```

---

---

## Part 2: Frontend on Vercel

### Step 8 — Create a Vercel Account

Go to **[vercel.com](https://vercel.com)** → Sign Up with GitHub

---

### Step 9 — Import Project

1. Click **"Add New..."** → **"Project"**
2. Under **"Import Git Repository"** find `CCMS_AI-for-Bharat`
3. Click **"Import"**

---

### Step 10 — Configure the Project

| Field | Value |
|-------|-------|
| **Project Name** | `judgeai-ccms` |
| **Framework Preset** | Next.js (auto-detected) |
| **Root Directory** | Click **"Edit"** → type `frontend` |
| **Build Command** | `npm run build` (default) |
| **Output Directory** | `.next` (default) |
| **Install Command** | `npm install` (default) |

> ⚠️ Setting **Root Directory to `frontend`** is critical — the repo root has both frontend and backend.

---

### Step 11 — Add Environment Variable

Under **"Environment Variables"**:

| Key | Value |
|-----|-------|
| `NEXT_PUBLIC_API_URL` | `https://judgeai-ccms-backend.onrender.com` |

---

### Step 12 — Deploy

Click **"Deploy"**

Vercel will build and deploy in **2–3 minutes**.

Your frontend URL will be:
```
https://judgeai-ccms.vercel.app
```

---

### Step 13 — Update CORS on Render

Now that you have the Vercel URL, go back to Render:

1. Open your service → **"Environment"** tab
2. Update `CORS_ORIGINS`:
   ```
   CORS_ORIGINS = https://judgeai-ccms.vercel.app
   ```
3. Click **"Save Changes"** → Render auto-redeploys

---

### Step 14 — Final Verification

Open `https://judgeai-ccms.vercel.app` in your browser:

- [ ] Login page loads with "Amazon Nova Pro" in branding
- [ ] Login with `reviewer1 / review123` works
- [ ] Upload page accessible as `uploader1`
- [ ] Dashboard shows (may be empty until cases are verified)
- [ ] No CORS errors in browser console

---

## Summary

| Service | URL |
|---------|-----|
| **Frontend** | `https://judgeai-ccms.vercel.app` |
| **Backend API** | `https://judgeai-ccms-backend.onrender.com` |
| **API Docs** | `https://judgeai-ccms-backend.onrender.com/docs` |
| **Health Check** | `https://judgeai-ccms-backend.onrender.com/health` |

---

## ⚠️ Important Notes

1. **Render Free Tier spins down** after 15 minutes of inactivity — first request after sleep takes ~30 seconds. This is fine for demos, not for production.

2. **File uploads on Render free tier are ephemeral** — uploaded PDFs will be lost on redeploy. For production, use Supabase Storage or AWS S3 for the `UPLOAD_DIR`.

3. **Vercel preview URLs** — every git push creates a preview URL automatically. Very useful for testing before going live.

4. **Re-deploy triggers** — both Render and Vercel auto-deploy on every push to `main`.
