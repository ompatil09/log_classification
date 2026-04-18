import time
import os
import requests
import json
import argparse
from datetime import datetime

def watch_log_file(file_path, server_url, project_name):
    """
    Watches a log file (like tail -f) and sends new lines to the Central Log Server.
    """
    print(f"[*] Starting File Watcher on '{file_path}'")
    print(f"[*] Sending logs to '{server_url}' as project '{project_name}'")
    
    # Check if file exists, if not wait for it to be created
    while not os.path.exists(file_path):
        print(f"[-] File '{file_path}' not found. Waiting...")
        time.sleep(2)
        
    print(f"[+] Found '{file_path}'. Tailing...")
    
    # Open file and move to the end
    with open(file_path, 'r', encoding='utf-8') as f:
        # Move to the end of the file unless you want to process history
        f.seek(0, 2)
        
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.5)
                continue
                
            line = line.strip()
            if not line:
                continue
                
            # We found a new line!
            # Example parsing if we expect basic structure, or just send raw
            payload = {
                "log_message": line,
                "source": project_name,
                "timestamp": datetime.now().isoformat()
            }
            
            # If the log already contains words like "ERROR" or "WARN", 
            # you can optionally extract it here, but LogSense NLP will do it anyway!
            
            try:
                response = requests.post(
                    f"{server_url}/logs/realtime/ingest", 
                    json=payload,
                    timeout=2
                )
                if response.status_code == 200:
                    print(f"  [+] Sent: {line[:50]}...")
                else:
                    print(f"  [!] Backend rejected log. Status: {response.status_code}")
            except Exception as e:
                print(f"  [!] Connection failed: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Log File Watcher (tail -f) for LogSense")
    parser.add_argument("--file", required=True, help="Path to the log file to watch (e.g., app.log)")
    parser.add_argument("--project", default="BookRecommender", help="Name of the project sending logs")
    parser.add_argument("--url", default="http://127.0.0.1:8000", help="LogSense Central Server URL")
    
    args = parser.parse_args()
    
    try:
        watch_log_file(args.file, args.url, args.project)
    except KeyboardInterrupt:
        print("\n[*] Stopping File Watcher.")
