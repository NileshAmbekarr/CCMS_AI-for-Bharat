"""Upload all 3 test PDFs"""
import httpx
import sys
import time

BASE_URL = "http://localhost:8000"
PDFS = [
    "pdfs/HC_WP_2025_6789_RTI_Compliance.pdf",
    "pdfs/HC_WA_2026_345_Service_Matter.pdf",
]

print("Logging in as uploader1...")
with httpx.Client(timeout=60) as client:
    r = client.post(f"{BASE_URL}/api/auth/login", json={
        "username": "uploader1",
        "password": "upload123",
    })
    token = r.json()["access_token"]
    print(f"  Token OK")

    for pdf_path in PDFS:
        filename = pdf_path.split("/")[-1]
        print(f"\nUploading {filename}...")
        with open(pdf_path, "rb") as f:
            r2 = client.post(
                f"{BASE_URL}/api/intake/upload",
                headers={"Authorization": f"Bearer {token}"},
                files={"file": (filename, f, "application/pdf")},
            )
        
        if r2.status_code != 200:
            print(f"  FAILED: {r2.status_code} {r2.text}")
            continue
        
        job_id = r2.json()["job_id"]
        print(f"  job_id={job_id}")
        
        # Poll until complete
        for i in range(30):
            time.sleep(2)
            r3 = client.get(
                f"{BASE_URL}/api/intake/status/{job_id}",
                headers={"Authorization": f"Bearer {token}"},
            )
            status = r3.json()["status"]
            if status in ("extracted", "extraction_failed"):
                print(f"  => {status}")
                break
        else:
            print(f"  => timed out")

print("\nAll uploads complete!")
