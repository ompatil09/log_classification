import requests
import time
import random

SERVER_URL = "http://127.0.0.1:8000/logs/realtime/ingest"

LOG_TEMPLATES = [
    ("LegacyCRM", "Case escalation for ticket ID {id} failed because the assigned support agent is no longer active."),
    ("LegacyCRM", "The 'ReportGenerator' module will be retired in version 4.0."),
    ("BillingSystem", "User 12345 logged in."),
    ("ModernHR", "GET /v2/54fadb412c4e40cdbaed9335e4c35a9e/servers/detail HTTP/1.1 RCODE  200 len: 1583 time: 0.1878400"),
    ("AnalyticsEngine", "Backup completed successfully."),
    ("SecurityBot", "Multiple login failures occurred on user {id} account"),
    ("Frontend", "User User{id} clicked on 'Buy Now'"),
    ("Database", "Connection timeout on port 5432"),
]

def generate_traffic():
    print(f"🚀  Starting Log Traffic Generator targeting {SERVER_URL}...")
    print("Press Ctrl+C to stop.\n")
    
    count = 0
    try:
        while True:
            source, template = random.choice(LOG_TEMPLATES)
            msg = template.format(id=random.randint(1000, 9999))
            
            payload = {
                "log_message": msg,
                "source": source
            }
            
            try:
                r = requests.post(SERVER_URL, json=payload)
                if r.status_code == 200:
                    res = r.json()
                    print(f"[{count}] Sent: {msg[:30]}... -> {res.get('log_category')} ({res.get('classification_method')})")
                else:
                    print(f"Error: {r.status_code}")
            except Exception as e:
                print(f"Connection Failed: {e}. Is server running?")
                time.sleep(2)
            
            count += 1
            time.sleep(random.uniform(0.5, 2.0))
            
    except KeyboardInterrupt:
        print("\n🛑 Stopped generator.")

if __name__ == "__main__":
    generate_traffic()
