import requests
import time
import os
import sys

BASE_URL = "http://localhost:8000/api/v1"

def create_dummy_pdf():
    filename = "test_doc.pdf"
    # Create a minimal PDF (just a text file with PDF extension for now, 
    # or actual PDF if we had a library, but text is enough to trigger ingestion)
    # To test Docling properly, we should ideally have a real PDF, 
    # but for connectivity test, a dummy file is fine. 
    # Let's write a simple text file and name it .txt to test generic flow first.
    # Or actually, let's create a .txt file.
    
    filename = "test_doc.docx"
    content = "This is a test document for the Nexatest pipeline.\nIt contains a few keywords like Python, FastAPI, and Docling.\nOrganization: OpenAI.\nDate: January 1st, 2025."
    with open(filename, "w") as f:
        f.write(content)
    return filename

def test_pipeline():
    print(f"Checking API at {BASE_URL}...")
    try:
        # Check health (optional, assuming root is health)
        requests.get("http://localhost:8000/")
    except requests.exceptions.ConnectionError:
        print("❌ API is not running. Please start it with: uvicorn app.main:app --reload")
        sys.exit(1)

    # 1. Upload
    filename = create_dummy_pdf()
    print(f"Uploading {filename}...")
    
    files = {'file': (filename, open(filename, 'rb'), 'text/plain')}
    response = requests.post(f"{BASE_URL}/upload", files=files)
    
    if response.status_code != 200:
        print(f"❌ Upload Failed: {response.text}")
        sys.exit(1)
        
    data = response.json()
    job_id = data["job_id"]
    print(f"✅ Upload Success! Job ID: {job_id}")
    
    # 2. Poll Status
    print("Polling for results...")
    status = "QUEUED"
    while status not in ["COMPLETED", "FAILED"]:
        time.sleep(2)
        resp = requests.get(f"{BASE_URL}/jobs/{job_id}")
        if resp.status_code != 200:
            print(f"❌ Status Check Failed: {resp.text}")
            break
            
        job_data = resp.json()
        status = job_data["status"]
        print(f"Status: {status}")
        
    if status == "COMPLETED":
        print("\n✅ Verification Successful!")
        print("-" * 30)
        print("-" * 30)
        result = job_data.get("result", {})
        enrichment = result.get("enrichment", {})
        content = result.get("content", {})
        
        print(f"📊 Parsing Method: {result.get('parsing_method')}")
        print(f"\n📝 Summary:\n{enrichment.get('summary', 'N/A')}")
        
        features = enrichment.get("features", {})
        print(f"\n🔑 Keywords: {[k['text'] for k in features.get('keywords', [])]}")
        print(f"\n🏢 Entities: {[e['text'] + '(' + e['label'] + ')' for e in features.get('entities', [])]}")
        
        text_preview = content.get("text", "")[:200].replace("\n", " ")
        print(f"\n📄 Text Content (First 200 chars):\n{text_preview}...")
        print("-" * 30)
    else:
        print(f"\n❌ Job Failed: {job_data.get('error')}")

    # Cleanup
    os.remove(filename)

if __name__ == "__main__":
    test_pipeline()
