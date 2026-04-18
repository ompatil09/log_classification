# 🔌 LogSense: Universal Integration Guide

**One Script. Any Project. Real-Time AI Classification.**

This guide explains how to connect **ANY** website or application (Python, Node, Go, etc.) to your LogSense Dashboard.

---

## 🐍 Python Projects (Flask, Django, FastAPI)

We provide a **drop-in SDK** (`logsense_sdk.py`) that works with any Python app.

### 1. Add the SDK
Copy `logsense_sdk.py` to your project folder.

### 2. Initialize it
In your main app file (e.g., `app.py`, `main.py`, `manage.py`):

```python
import logsense_sdk

# Initialize with your project name
logsense_sdk.init(app_name="BookRec", logsense_url="http://localhost:8000")

# OPTIONAL: Track specific routes automatically
@app.route("/")
@logsense_sdk.track_route
def home():
    return "Hello World"
```

### 3. Log Events
Anywhere in your code:

```python
import logsense_sdk

# Simple logging
logsense_sdk.log("User purchased item #123")

# Log errors
logsense_sdk.log("Database connection failed", level="error")
```

---

## 🌐 JavaScript / Frontend Projects

For Static HTML, React, Vue, or simple websites, use this `fetch` snippet.

```javascript
const LOGSENSE_URL = "http://localhost:8000/logs/realtime/ingest";
const APP_NAME = "MyWebsite";

function sendLog(message, level = "info") {
    fetch(LOGSENSE_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            log_message: message,
            source: APP_NAME,
            level: level,
            timestamp: new Date().toISOString()
        })
    }).catch(console.error);
}

// Usage
sendLog("Page loaded");
sendLog("Button clicked", "warning");
```

---

## 🚀 How It Works
1. **Source Agnostic**: The backend accepts ANY JSON payload.
2. **Dynamic Fields**: `source`, `level`, `host` are all preserved.
3. **No Database Changes**: You don't need to change LogSense schemas.

### Example Payload
```json
{
  "log_message": "User login failed",
  "source": "BookRec",
  "level": "warning",
  "host": "server-01",
  "module": "auth_system"
}
```

---

## 📡 Remote / Production Setup

If your projects are on different servers (e.g., Render, Vercel, AWS):

1. **Expose LogSense**: Use `ngrok http 8000` to get a public URL.
2. **Update SDK**:
   ```python
   logsense_sdk.init(app_name="ProductionApp", logsense_url="https://your-ngrok-url.app")
   ```

3. **Secure It (Optional)**: Add a simple secret token check in `server.py` if needed for public internet.
