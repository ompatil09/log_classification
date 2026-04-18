import pandas as pd
import uuid
import io
from .pipeline import classify_log_pipeline

# In-memory storage
processed_jobs = {}
realtime_logs = []

def process_upload(file_content_bytes, filename):
    try:
        # Load Data
        if filename.endswith('.csv'):
            df = pd.read_csv(io.BytesIO(file_content_bytes))
        elif filename.endswith(('.xls', '.xlsx')):
            df = pd.read_excel(io.BytesIO(file_content_bytes))
        else:
            raise ValueError("Unsupported file format. Please upload CSV or Excel.")

        if "log_message" not in df.columns:
            raise ValueError("File must contain 'log_message' column.")
            
        results = []
        
        for index, row in df.iterrows():
            log_msg = str(row.get("log_message", ""))
            classification = classify_log_pipeline(log_msg)
            
            # User requested 'log_category', pipeline returns 'target_label'
            # Rename for compliance
            classification["log_category"] = classification.pop("target_label", "Unclassified")
            
            # Merge
            row_dict = row.to_dict()
            row_dict.update(classification)
            results.append(row_dict)
            
        result_df = pd.DataFrame(results)
        job_id = str(uuid.uuid4())
        processed_jobs[job_id] = result_df
        
        return job_id, len(results)
        
    except Exception as e:
        raise e

def get_job_result(job_id):
    return processed_jobs.get(job_id)

def _map_to_level(category, provided_level=""):
    cat_lower = str(category).lower()
    provided = str(provided_level).lower()
    
    if "attack" in cat_lower or "escalation" in cat_lower or "anomaly" in cat_lower:
        return "ANOMALY"
    if "fail" in cat_lower or "abort" in cat_lower or "error" in cat_lower:
        return "ERROR"
    if "block" in cat_lower or "retire" in cat_lower or "warning" in cat_lower:
        return "WARNING"
        
    if provided in ["error", "warning", "anomaly", "info"]:
        return provided.upper()
        
    return "INFO"

def ingest_realtime_log(log_data):
    msg = log_data.get("log_message", "")
    classification = classify_log_pipeline(msg)
    
    # Rename for consistency
    raw_category = classification.pop("target_label", "Unclassified")
    classification["log_category"] = raw_category
    
    # Classify into specific requested levels
    classification["level"] = _map_to_level(raw_category, log_data.get("level", ""))
    
    entry = {
        **log_data,
        **classification,
        "timestamp": pd.Timestamp.now().isoformat()
    }
    
    realtime_logs.append(entry)
    
    # Keep buffer size manageable
    if len(realtime_logs) > 2000:
        realtime_logs.pop(0)
        
    return entry

def get_stats():
    """Calculates real-time stats from in-memory processing."""
    file_count = len(processed_jobs)
    
    # Calculate total logs from batch jobs + realtime
    batch_logs_count = sum(len(df) for df in processed_jobs.values())
    realtime_logs_count = len(realtime_logs)
    total_logs = batch_logs_count + realtime_logs_count
    
    # Calculate accuracy (average confidence)
    total_confidence = 0
    total_items = 0
    
    # From batch
    for df in processed_jobs.values():
        if "confidence_score" in df.columns:
            total_confidence += df["confidence_score"].sum()
            total_items += len(df)
            
    # From realtime
    for log in realtime_logs:
        total_confidence += log.get("confidence_score", 0)
        total_items += 1
        
    accuracy = (total_confidence / total_items) * 100 if total_items > 0 else 0
    
    return {
        "fileCount": file_count,
        "logCount": total_logs,
        "accuracy": round(accuracy, 1)
    }
