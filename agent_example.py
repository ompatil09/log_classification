import time
import random
import logsense_sdk

# 1. Initialize LogSense SDK for your Book Recommendation System
logsense_sdk.init(app_name="BookRecommender", logsense_url="http://127.0.0.1:8000")

def simulate():
    print("Starting Book Recommendation Agent Simulation...")
    logsense_sdk.log("System initialized.", level="info")
    
    events = [
        ("User 1204 requested 'The Great Gatsby'", "info"),
        ("Database connection timeout when fetching user profile", "error"),
        ("Login failed for IP 192.168.1.55 (Invalid credentials)", "warning"),
        ("Recommendation engine generated 5 suggestions in 200ms", "info"),
        ("Unusual spike in traffic: 500 requests/sec from single IP", "anomaly"),
        ("Unexpected abort during payment processing for order #4001", "error"),
        ("Cache memory exceeded 85%, evicting old entries", "warning"),
        ("User 8089 successfully updated their reading list", "info"),
    ]
    
    while True:
        try:
            # Pick a random event
            msg, lvl = random.choice(events)
            
            # 2. Log it using the SDK! It goes to stdout AND LogSense simultaneously!
            logsense_sdk.log(msg, level=lvl)
            
            # Wait a bit before next log
            time.sleep(random.uniform(1.0, 3.5))
            
        except KeyboardInterrupt:
            logsense_sdk.log("System manually shut down.", level="warning")
            print("\nSimulation stopped.")
            break

if __name__ == "__main__":
    simulate()
