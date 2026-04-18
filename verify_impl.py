import requests
import time
import os

BASE_URL = "http://127.0.0.1:8000"

def test_api():
    print("Wait for server...")
    for i in range(30):
        try:
            r = requests.get(BASE_URL)
            if r.status_code == 200:
                print("Server is up!")
                break
        except:
            time.sleep(2)
    else:
        print("Server failed to start.")
        return

    try:
        # Test 1: Realtime Ingest
        print("Testing Realtime Ingest...")
        log_data = {"log_message": "User User123 logged in.", "source": "TestScript"}
        r = requests.post(f"{BASE_URL}/logs/realtime/ingest", json=log_data)
        print(f"Ingest Response: {r.status_code} - {r.text}")
        assert r.status_code == 200, "Realtime ingest failed"
        
        # Test 2: Realtime Peek
        print("Testing Realtime Peek...")
        r = requests.get(f"{BASE_URL}/logs/realtime/peek")
        print(f"Peek Response: {r.status_code} - {r.json()}")
        assert r.status_code == 200, "Realtime peek failed"
        data = r.json()
        assert len(data) > 0
        assert data[-1]["log_message"] == "User User123 logged in."
        
        # Test 3: File Upload
        print("Testing File Upload...")
        # Create dummy csv
        with open("dummy_test.csv", "w") as f:
            f.write("log_message\nBackup completed successfully.\nSystem error 500.")
            
        files = {'file': ('dummy_test.csv', open('dummy_test.csv', 'rb'), 'text/csv')}
        r = requests.post(f"{BASE_URL}/logs/upload", files=files)
        print(f"Upload Response: {r.status_code} - {r.text}")
        assert r.status_code == 200, "Upload failed"
        job_id = r.json().get("jobId")
        assert job_id
        
        # Test 4: Download
        print(f"Testing Download Job {job_id}...")
        r = requests.get(f"{BASE_URL}/logs/download/{job_id}")
        print(f"Download Status: {r.status_code}")
        assert r.status_code == 200, "Download failed"
        content = r.text
        print(f"Downloaded Content (partial):\n{content[:200]}")
        assert "System Notification" in content # Regex match
        assert "log_category" in content
        
        print("\n✅ ALL TESTS PASSED!")
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")

if __name__ == "__main__":
    test_api()
