"""Quick upload test using requests-style approach"""
import httpx
import sys
import time

BASE_URL = "http://localhost:8000"
PDF_PATH = "pdfs/HC_WP_2024_12345_Environmental.pdf"

# Step 1: Login
print("Step 1: Logging in as uploader1...")
with httpx.Client(timeout=60) as client:
    r = client.post(f"{BASE_URL}/api/auth/login", json={
        "username": "uploader1",
        "password": "upload123",
    })
    if r.status_code != 200:
        print(f"Login failed: {r.status_code} {r.text}")
        sys.exit(1)
    
    token = r.json()["access_token"]
    print(f"  Token: {token[:40]}...")

    # Step 2: Upload PDF
    print(f"\nStep 2: Uploading {PDF_PATH}...")
    with open(PDF_PATH, "rb") as f:
        r2 = client.post(
            f"{BASE_URL}/api/intake/upload",
            headers={"Authorization": f"Bearer {token}"},
            files={"file": ("HC_WP_2024_12345_Environmental.pdf", f, "application/pdf")},
        )
    
    if r2.status_code != 200:
        print(f"  Upload failed: {r2.status_code} {r2.text}")
        sys.exit(1)
    
    upload_data = r2.json()
    job_id = upload_data["job_id"]
    print(f"  Upload OK! job_id={job_id}")

    # Step 3: Poll status
    print("\nStep 3: Polling processing status...")
    for i in range(30):  # poll for up to 60 seconds
        time.sleep(2)
        r3 = client.get(
            f"{BASE_URL}/api/intake/status/{job_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        status_data = r3.json()
        print(f"  [{i*2}s] Status: {status_data['status']}")
        
        if status_data["status"] in ("extracted", "extraction_failed"):
            print(f"\n  FINAL: {status_data}")
            break
    else:
        print("  Timed out waiting for extraction")

print("\nDone!")
