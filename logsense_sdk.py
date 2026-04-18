"""
LogSense Python SDK
A drop-in module to enable real-time log classification for ANY Python application (Flask, Django, FastAPI, scripts).
"""

import logging
import requests
import json
import threading
from datetime import datetime
from functools import wraps
import traceback
import socket

# Default configuration
LOGSENSE_URL = "http://127.0.0.1:8000"
APP_NAME = "MyApp"

class LogSenseHandler(logging.Handler):
    """
    Custom logging handler that sends logs to LogSense classifier.
    Uses a background thread to avoid blocking the main application.
    """
    
    def __init__(self, logsense_url=None, app_name=None):
        super().__init__()
        self.logsense_url = logsense_url or LOGSENSE_URL
        self.app_name = app_name or APP_NAME
        self.endpoint = f"{self.logsense_url}/logs/realtime/ingest"
        
    def emit(self, record):
        """Send log record to LogSense asynchronously"""
        try:
            log_entry = self.format(record)
            
            # Prepare contextual payload
            payload = {
                "log_message": log_entry,
                "source": self.app_name,
                "timestamp": datetime.now().isoformat(),
                "level": record.levelname,
                "module": record.module,
                "host": socket.gethostname(),
                "line": record.lineno
            }
            
            # Fire and forget (threaded)
            threading.Thread(target=self._send_payload, args=(payload,), daemon=True).start()
            
        except Exception:
            self.handleError(record)

    def _send_payload(self, payload):
        try:
            # DEBUG: Print what we are sending
            # print(f"[LogSense] Sending log: {payload['log_message'][:50]}...") 
            
            response = requests.post(self.endpoint, json=payload, timeout=2)
            
            # DEBUG: Print response status
            if response.status_code != 200:
                print(f"[LogSense] Failed to send log. Status: {response.status_code}")
        except Exception as e:
            # Print error so user knows connectivity is the issue
            print(f"[LogSense] Connection Error: {e}")
            pass # Fail silently in background

class LogSense:
    """
    Main SDK Class for easy integration
    """
    
    def __init__(self, app_name="MyApp", logsense_url="http://127.0.0.1:8000"):
        self.app_name = app_name
        self.url = logsense_url
        self.logger = logging.getLogger(app_name)
        self.logger.setLevel(logging.INFO)
        
        # Prevent adding duplicate handlers
        if not any(isinstance(h, LogSenseHandler) for h in self.logger.handlers):
            handler = LogSenseHandler(logsense_url=self.url, app_name=self.app_name)
            formatter = logging.Formatter('%(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            
            # Add console handler for local visibility
            console = logging.StreamHandler()
            console.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
            self.logger.addHandler(console)
            
    def log(self, message, level="info"):
        """Manual logging method"""
        method = getattr(self.logger, level.lower(), self.logger.info)
        method(message)
        
    def track_route(self, func):
        """Decorator for Flask/FastAPI routes"""
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                # Capture standard request args if available (Flask)
                from flask import request
                user_info = f" | IP: {request.remote_addr}"
                path_info = f"{request.method} {request.path}"
            except ImportError:
                user_info = ""
                path_info = func.__name__

            self.log(f"Access: {path_info}{user_info}")
            
            try:
                return func(*args, **kwargs)
            except Exception as e:
                self.log(f"Error in {path_info}: {str(e)}", level="error")
                raise
        return wrapper

# Singleton instance for simple imports
_instance = None

def init(app_name="MyApp", logsense_url="http://127.0.0.1:8000"):
    """Initialize the global SDK instance"""
    global _instance
    print(f"[LogSense] Initializing for {app_name} at {logsense_url}...")
    
    _instance = LogSense(app_name, logsense_url)
    
    # Hook into Root Logger to capture EVERYTHING
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # Check if handler already exists
    if not any(isinstance(h, LogSenseHandler) for h in root_logger.handlers):
        # Create handler
        handler = LogSenseHandler(logsense_url=logsense_url, app_name=app_name)
        formatter = logging.Formatter('%(message)s')
        handler.setFormatter(formatter)
        
        # Add to root logger
        root_logger.addHandler(handler)
        print("[LogSense] Attached to Root Logger. Listening for logs...")
    
    return _instance

def log(message, level="info"):
    """Global log function"""
    if _instance:
        _instance.log(message, level)
    else:
        print(f"[LogSense Not Init] {message}")

def track_route(func):
    """Global decorator"""
    if _instance:
        return _instance.track_route(func)
    return func
