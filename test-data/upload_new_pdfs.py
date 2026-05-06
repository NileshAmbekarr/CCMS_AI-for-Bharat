"""
Upload the new test PDFs (long judgment + scanned PDF) to JudgeAI backend.
Tests the full pipeline: upload → text extraction → AI extraction.
"""

import httpx
import os
import sys

API_BASE = "http://localhost:8000"
PDF_DIR = os.path.join(os.path.dirname(__file__), "pdfs")


def login(username: str, password: str) -> str:
    """Login and return JWT token."""
    with httpx.Client(timeout=30) as client:
        res = client.post(f"{API_BASE}/api/auth/login", json={
            "username": username,
            "password": password,
        })
        res.raise_for_status()
        return res.json()["access_token"]


def upload_pdf(token: str, filepath: str):
    """Upload a single PDF."""
    filename = os.path.basename(filepath)
    print(f"\nUploading: {filename}")

    with httpx.Client(timeout=120) as client:
        with open(filepath, "rb") as f:
            res = client.post(
                f"{API_BASE}/api/intake/upload",
                files={"file": (filename, f, "application/pdf")},
                headers={"Authorization": f"Bearer {token}"},
            )

        if res.status_code == 200:
            data = res.json()
            print(f"  Status: OK")
            print(f"  Case ID: {data.get('case_id')}")
            print(f"  PDF Type: {data.get('pdf_type')}")
            print(f"  Pages: {data.get('total_pages')}")
            return data
        else:
            print(f"  FAILED: {res.status_code} — {res.text[:200]}")
            return None


def main():
    # New test PDFs
    new_pdfs = [
        os.path.join(PDF_DIR, "HC_WP_2025_4521_Land_Acquisition.pdf"),
        os.path.join(PDF_DIR, "HC_CA_2025_891_Corruption_Scanned.pdf"),
    ]

    # Check which exist
    existing = [p for p in new_pdfs if os.path.exists(p)]
    if not existing:
        print("No test PDFs found! Run generate_long_pdf.py first.")
        sys.exit(1)

    print(f"Found {len(existing)} PDFs to upload")

    # Login as uploader
    print("\nLogging in as uploader1...")
    try:
        token = login("uploader1", "upload123")
        print("  Login OK")
    except Exception as e:
        print(f"  Login failed: {e}")
        sys.exit(1)

    # Upload each PDF
    for pdf_path in existing:
        upload_pdf(token, pdf_path)

    print("\n--- Done! Check the Review Queue for new cases. ---")


if __name__ == "__main__":
    main()
